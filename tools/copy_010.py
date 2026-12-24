"""Copy 10, Village Again: one village copied until it broke. Cream daub, slate roofs, door brass and a hearth that never goes out."""

from copykit import *  # noqa: F401,F403

c = Copy('10')
c.world(sky=0xA8C0D4, fog=0xE4D8C4, clouds=0xE4DCD4, cloud_height=230, sunlight=0xFFF0D8, particle='ash', chance=0.0015, mood='minecraft:ambient.cave')

c.ground('wattle_daub', 'weave', 0xDCCCA4, accent=0x8A6A40, second=0xF0E4C8)
c.ground('lanestone', 'brick', 0x8E8A82, accent=0x5C5852, second=0xA8A49A)
c.ground('eave_tile', 'scales', 0x4C5464, accent=0x6E7888, second=0x2E3440)
c.ore('hearthclay', 0xD0703E, 'clump', 'lump', 'cube')
c.ore('doorbrass', 0xE6BE4C, 'ring', 'curl', 'disc')
c.ore('roofslate', 0x56667A, 'bar', 'block', 'plate')
c.ore('bellmetal', 0xC89048, 'eye', 'crust', 'ingot')
c.icon('cracked_clapper', 0xC89048, ['', '.......kk', '.......kk', '.......kk', '.......kk', '.......kk', '......kkkk', '.....22222', '....2112223', '...21112.233', '...211.12334', '...2112.2334', '...22.223344', '....23.3344', '.....33344'], k=0x5A4A3A)
c.food('same_stew', 'bowl', 0x9A6A3A, a=0xD87A3A, b=0xE8C860, c=0x5A8A34)
c.food('doorstep_loaf', 'loaf', 0xD8A860, a=0xF4D8A0, b=0x9A6A34)

clay = c.mat('c10_hearthclay', 'clay', 0xC86A40)
brass = c.mat('c10_doorbrass', 'metal', 0xE0B848)
slate = c.mat('c10_roofslate', 'rock', 0x4C5868)
bell = c.mat('c10_bellmetal', 'metal', 0xC08448)
daub = c.mat('c10_daub', 'clay', 0xE0D0A8)
smock = c.mat('c10_smock', 'cloth', 0x5A6A4A)


@model('answering_clapper', grip=(8, 0), motion='hammer')
def answering_clapper(m):
    """A church bell on a handle, with its clapper swinging free underneath."""
    haft(m, -8, 14, 1.8, 'wood_dark_oak', 'wrap_cord', [(-7, -5), (2, 3), (11, 12)])
    m.cone(8, 14, 25, 6.4, 2.6, bell, steps=6)
    m.cone(8, 14, 15, 7.2, 7.0, brass, steps=1)
    m.box(6.4, 25, 6.4, 9.6, 27.4, 9.6, bell)
    m.ring(8, 28.6, 1.6, 0.8, 0.9, brass)
    m.box(3.6, 18, 7.5, 12.4, 19, 8.5, slate)
    m.box(4.2, 11.4, 6.2, 6.6, 13.8, 8.6, clay, glow=True)
    m.box(7.6, 10.6, 7.6, 8.4, 14, 8.4, 'dark_iron')


@model('next_of_kin', grip=(8, 3), motion='dagger')
def next_of_kin(m):
    """A front door key long enough to be a knife. The bit is the edge."""
    m.ring(8, 3, 3, 1.2, 1.1, brass, segs=12)
    m.box(7.3, 5.4, 7.4, 8.7, 18, 8.6, brass)
    m.box(8.7, 13, 7.5, 11.4, 14.4, 8.5, brass)
    m.box(8.7, 15.4, 7.5, 10.6, 16.8, 8.5, brass)
    m.spike(8, 18, 8, 22, 1.8, brass, depth=1.0)
    m.box(6.2, 6.4, 7.2, 9.8, 7.2, 8.8, 'dark_iron')
    m.box(7.4, 2.4, 7.3, 8.6, 3.6, 8.7, 'cloth_red', glow=False)
    m.box(7.5, 9, 7.3, 8.5, 12, 8.7, clay, glow=True)


@model('front_to_back', grip=(8, 1), motion='greatsword')
def front_to_back(m):
    """The guard is a door frame, open, and the blade goes straight through it."""
    haft(m, -5, 3, 2.0, 'wood_spruce', smock, [(-4, -3), (0, 1)])
    m.box(3.6, 3, 7, 4.8, 10, 9, 'wood_spruce')
    m.box(11.2, 3, 7, 12.4, 10, 9, 'wood_spruce')
    m.box(3.6, 10, 7, 12.4, 11.2, 9, 'wood_spruce')
    m.box(10, 3.4, 8.8, 11.2, 9.6, 9.4, 'wood_dark_oak')
    m.box(10.2, 6, 9.4, 10.8, 6.8, 9.8, brass)
    m.blade(11.2, 28, 3.2, 1.2, 1.1, slate, steps=6, edge=brass)
    m.box(6.8, 4, 7.4, 9.2, 11.2, 8.6, slate)
    m.box(7.5, 12, 7.3, 8.5, 22, 8.7, daub)
    m.box(7.3, -6.6, 7.3, 8.7, -5, 8.7, clay, glow=True)


bow('same_again', 'wood_spruce', smock, brass, accent=slate, glow=clay, length=36, style='long', string='white_wool')


@model('lamp_pole', grip=(8, 4), motion='polearm')
def lamp_pole(m):
    """A lamp post pulled up off a corner, lamp and all."""
    haft(m, -14, 18, 1.7, 'dark_iron', smock, [(-13, -12), (2, 4)], cap='dark_iron')
    m.box(5.8, -16, 5.8, 10.2, -13.6, 10.2, 'dark_iron')
    m.box(7.6, 18, 7.6, 8.4, 22, 8.4, 'dark_iron')
    m.box(8.4, 21.2, 7.6, 12.4, 22, 8.4, 'dark_iron')
    m.box(9.4, 13.4, 5.6, 15, 14.4, 10.4, brass)
    m.box(9.8, 14.4, 6, 14.6, 20.4, 10, 'dark_iron')
    m.box(10.2, 14.8, 5.8, 14.2, 20, 10.2, 'glowstone', glow=True)
    m.box(10.2, 14.4, 7.6, 14.2, 20.4, 8.4, 'dark_iron')
    m.cone(12.2, 20.4, 23, 3.4, 0.8, slate, steps=3)
    m.box(7, 21.2, 7, 9, 22.4, 9, brass)
    m.spike(8, 22, 8, 31, 2.2, 'dark_iron', depth=1.0)


pickaxe('hearth_pick', clay, 'wood_spruce', brass, accent=slate, length=22, style='mattock')
toolaxe('lintel_axe', slate, 'wood_spruce', brass, accent=clay, length=21, style='hatchet')
shovel('path_spade', slate, 'wood_spruce', clay, length=24, style='square')
hoe('allotment_hoe', brass, 'wood_oak', smock, length=24, style='scythe')
fishing_rod('well_rod', 'wood_oak', smock, brass, glow=clay, length=34, style='plain')


@model('door_knocker', kind='block')
def door_knocker(m):
    m.box(4, 1, 4, 12, 2, 12, 'wood_dark_oak')
    m.box(6, 2, 9, 10, 3, 12, brass)
    m.box(7, 3, 9.6, 9, 4.4, 11.6, brass)
    m.ring(8, 6.4, 2.8, 1.0, 1.0, brass, plane='xz')
    m.box(7.4, 2, 5.6, 8.6, 3.2, 6.8, clay, glow=True)


@model('party_wall', kind='block')
def party_wall(m):
    m.box(2, 1, 5, 8, 6, 11, clay)
    m.box(8, 1, 5, 14, 6, 11, 'c10_daub')
    m.box(7.6, 6, 4.6, 8.4, 6.4, 11.4, 'stone')
    m.box(2, 3.3, 4.8, 14, 3.7, 11.2, 'stone')
    m.box(3, 6, 7, 5, 7, 9, brass, glow=True)


@model('borrowed_name', kind='block')
def borrowed_name(m):
    m.box(3, 1, 4, 12, 1.8, 10, daub)
    m.box(12, 1, 5, 14, 1.8, 9, daub)
    m.box(4, 1.8, 5.6, 10, 2.1, 6.2, 'coal')
    m.box(4, 1.8, 7.2, 8, 2.1, 7.8, 'coal')
    m.box(4, 1.8, 8.6, 9, 2.1, 9.2, 'coal')
    m.ring(13, 7, 0.8, 0.5, 0.6, brass, plane='xz')
    m.bar(13.6, 7, 15, 13, 0.4, 0.4, 'cloth_white')


icons('tiled_coat', main=slate, trim=brass, dark='coal', accent=clay, lit=brass, helm='hood', face='tee', top='ridge', arms='pads', front='buttons', legs='full', boots='boots')


@armor('tiled_coat')
def tiled_coat(s):
    """A long coat of slate roof tiles overlapping like a roof does, a hood with a gable over the brow, brass buttons as big as door
    knobs and a bell hung between the shoulders on the tails of the coat."""
    s.ramp('slate', ['8A98AC', '5E6C80', '3E4858', '222834'], 'TtsS')
    s.ramp('brass', ['FFE490', 'E0B040', '9A6A20'], 'GgO')
    s.ramp('daub', ['F4E8C8', 'D8C8A0', 'A89670'], 'DdC')
    s.ramp('hearth', ['F08A50', 'C05A30', '7A2E18'], 'HhK')
    s.ramp('lane', ['A8A296', '7C766C', '4E4A44'], 'LlN')
    s.dot('E', 0xFFF0B0)
    h = s.head
    h.shade('slate')
    h.tile(['TtsT', 'tsSt'], 0, 8)
    h.map('f', ['SsTttTsS', 'sTtssTts', 'Ts....sT', 't......t', 's......s', 'S......S', 'SgG..GgS', 'SSs..sSS'])
    h.map('b', ['tTtTtTtT', 'sTtssTts', 'tsTttTst', 'sTtssTts', 'tsTttTst', 'sTtssTts', 'SsSssSsS', '.SSSSSS.'])
    h.outline('slate', faces='rflb')
    # The gable: a ridge standing up over the brow, front to back.
    s.hat.map('f', ['...TT...', '..TttT..', '.TtsstT.', 'TtsSSstT'] + ['........'] * 4)
    s.hat.map('b', ['...TT...', '..TttT..', '.TtsstT.', 'TtsSSstT'] + ['........'] * 4)
    s.hat.map('t', ['...Gg...'] * 8)
    s.hat.map('r', ['TTTTTTTT', 'tttttttt', 'ssssssss'] + ['........'] * 5)
    s.hat.copy('r', 'l', flip=True)
    b = s.body
    b.shade('slate')
    b.tile(['TtsS', 'sSTt'], 0, 12)
    b.map('f', ['STtGgtTS', 'tsSdDSst', 'TtsGgstT', 'sStddtSs', 'TtsGgstT', 'sStddtSs', 'TtsGgstT', 'OOOOOOOO', 'TtsGgstT', 'sStddtSs', 'TtSttStT', 'SsSssSsS'])
    b.map('b', ['STtttTtS', 'tsOggOst', 'TOgGGgOT', 'sOgGEgOs', 'tOgGGgOt', 'OgGGGGgO', 'OOOOOOOO', 'TtsKKstT', 'sStKKtSs', 'TtsttstT', 'sStttsSs', 'SsSssSsS'])
    b.notch('f', 'b', [0, 1, 0, 0, 0, 0, 1, 0])
    a = s.arm
    for face in 'frbl':
        a.map(face, ['TTtT', 'tsts', 'SsSs', 'TtTt', 'tsts', 'SsSs', 'TtTt', 'tsts', 'SSSS', 'dDdD', 'gGgG', 'dddC'])
    a.map('t', ['TTTT', 'TttT', 'tsst', 'sSSs'])
    w = s.waist
    w.shade('lane', rows=(6, 12), faces='rflb')
    w.map('f', ['OgGgGgGO', 'lLlLlLlL', 'LlNlLlNl', 'lLlLlLlL', 'NlLlNlLl', 'llNllNll'], y=6)
    g = s.leg
    g.shade('lane')
    for face in 'frbl':
        g.map(face, ['LLlL', 'lLll', 'lllN', 'LlHh', 'lLhK', 'llll', 'NlLl', 'lllN', 'LlLl', 'llNl', 'NNlN', 'NNNN'])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['LlLl', 'lNlN', 'GgGO', 'LlLl', 'lllN', 'NNNN'], y=6)
    f.map('f', ['LlLl', 'lNlN', 'GgGO', 'gGGg', 'OggO', 'NNNN'], y=6)
    f.shade('lane', faces='u')
    wings(s, 'slate', 'cape', lining='daub', edge='brass')
    k = s.wing
    for y in range(0, 20, 2):
        k.map('b', ('TtsSTtsSTt' if (y // 2) % 2 == 0 else 'sSTtsSTtsS', 'SssSSssSSs'), y=y)
    k.map('b', ['___OO_____', '__OGgO____', '_OGgggO___', '_OgggOO___', 'OggggggO__', 'OOOOOOOO__', '___KK_____'], y=6)
    k.notch('b', 'b', [0, 1, 2, 1, 0, 1, 2, 1, 0, 1])


@humanoid('again_ennis')
def again_ennis(s):
    """Ennis. A smock, a name tag pinned on in case anybody forgets and the same face as the last one."""
    s.ramp('smock', ['8C9A70', '6A7A50', '4A5838', '2E3822'], 'SstT')
    s.ramp('skin', ['D8B898', 'B89270', '86664C'], 'Hhk')
    s.cover('smock')
    s.ramp('tag', ['FFFBEA', 'E8DCC0'], 'Ww')
    s.body.rect('f', 1, 1, 6, 4, 'W').hline('f', 2, 2, 5, 'k').hline('f', 3, 2, 4, 'w').rect('f', 0, 9, 8, 10, 'T')
    s.leg.shade('smock', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'k').rect('f', 5, 3, 7, 4, 'k').rect('f', 2, 6, 6, 7, 'k')
    k = s.kit
    k.at(0, 8.6, 0, 8.8, 1.2, 8.8, '6A5030')
    k.at(0, 9.4, 0, 6, 0.8, 6, '8A6A40')


@humanoid('again_upstairs')
def again_upstairs(s):
    """The Ennis who lives in the roof. Slate dust all over and a tile on its head like a hat."""
    s.ramp('dust', ['A8B0BC', '7C8494', '545C6A', '30363F'], 'DdeE')
    s.ramp('skin', ['C8B49C', 'A08A70', '6E5C48'], 'Hhk')
    s.cover('dust')
    s.body.rect('f', 0, 0, 8, 3, 'e').vline('f', 4, 3, 12, 'E')
    s.head.shade('skin')
    s.head.rect('f', 1, 2, 3, 4, 'E').rect('f', 5, 2, 7, 4, 'E').rect('f', 2, 6, 6, 7, 'k')
    s.leg.shade('dust', tone=2)
    k = s.kit
    k.at(0.6, 8.8, 0, 10.4, 0.8, 7, '4C5464', rot=('z', 12))
    k.at(0.6, 9.6, 0, 10.4, 0.6, 2.4, '6E7888', rot=('z', 12))


@humanoid('again_census')
def again_census(s):
    """The census taker, in a tall hat with a brass band, counting the same people again."""
    s.ramp('coat', ['5A4A6A', '3E3250', '2A2238', '181422'], 'CcdD')
    s.ramp('brass', ['FFE490', 'E0B040', '9A6A20'], 'GgO')
    s.ramp('skin', ['D8C0A8', 'B89A80', '866A54'], 'Hhk')
    s.cover('coat')
    s.body.rect('f', 3, 0, 5, 12, 'D').dots('f', 'G', (2, 3), (5, 3), (2, 6), (5, 6)).rect('f', 0, 1, 2, 3, 'H')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').rect('f', 1, 2, 3, 3, 'G').rect('f', 2, 6, 6, 7, 'k')
    s.leg.shade('coat', tone=2)
    k = s.kit
    k.at(0, 8.4, 0, 11, 0.6, 11, '181422')
    k.at(0, 11.4, 0, 7, 5.6, 7, '2A2238')
    k.at(0, 9.6, 0, 7.4, 1.2, 7.4, 'E0B040')
    k.at(3, 4, 4.6, 3, 4, 0.8, 'F4E8C8')


import places_again  # noqa: E402

places_again.draw(c)
