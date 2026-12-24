"""Copy 100, Last Reading: the deepest post MFLUX ever held. Ash grey, the orange of a sealed suit, lead blue and one red lamp."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('100')
c.world(sky=0x756D66, fog=0x8A8178, clouds=0x544E4A, cloud_height=250, fog_start=10, fog_end=180, sun_at=81, daylight=0.55, stars=0.0, sunlight=0xFFB070, light=0x251F1B,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='ash', chance=0.03)
c.biome('ash_plain', grass=0x8E8880, water=0x5A5048, sky=0x7A726A, fog=0x8E857C, particle='ash', chance=0.035, temp=0.2)
c.biome('trench_country', grass=0x7E766C, water=0x4E463E, sky=0x706862, fog=0x857C73, particle='ash', chance=0.03, temp=0.2)
c.biome('vent_field', grass=0x6E6258, water=0x4A4038, sky=0x6C554A, fog=0x8C6E5C, particle='large_smoke', chance=0.012, temp=0.5)
c.biome('terrace_pit', grass=0x6A645E, water=0x443E38, sky=0x5E5852, fog=0x6E6760, fog_end=120, particle='ash', chance=0.045, temp=0.2)

c.ground('ash_drift', 'sand', 0x9E988F, accent=0xBDB7AE)
c.ground('poured_grey', 'plate', 0x70747A, accent=0x4C5056, second=0x8E9298)
c.ground('slag_crust', 'crackle', 0x302A2C, accent=0xD2601C, second=0x4A4040)
c.ore('bunkerlead', 0x7E92B4, 'clump', 'block', 'plate', host='poured_grey')
c.ore('geigerite', 0xB4E24A, 'flake', 'flakes', 'bead', host='slag_crust')
c.ore('sealwax', 0xC8282A, 'drop', 'lump', 'drop', host='ash_drift')
c.ore('final_copper', 0xE0803C, 'vein', 'crust', 'ingot')
c.icon('night_key', 0xC8A24C, ['', '', '..2222', '.211113', '2113.2113', '211...213', '2113.2113', '.211113', '..22113', '....2113', '.....2113', '.....2113.3', '......2113', '......21133', '.......2113', '.......333'])
c.food('tinned_peaches', 'jar', 0xF2A83C, a=0xFFC860, b=0xE88A28, c=0x8A8C94)
c.food('thermos_tea', 'flask', 0xB8BCC4, a=0x9A5A2C, b=0xD7DBE2, c=0x4C5058)

lead = c.mat('c100_lead', 'metal', 0x6E7A8A)
orange = c.mat('c100_orange', 'enamel', 0xE8841C)
yellow = c.mat('c100_yellow', 'enamel', 0xF2C41E)
tape = c.mat('c100_tape', 'satin', 0x17191D)
wax = c.mat('c100_wax', 'clay', 0xB42424)
white = c.mat('c100_white', 'enamel', 0xE6E4DC)
wood = c.mat('c100_wood', 'wood', 0x4A3A2C)
slate = c.mat('c100_slate', 'rock', 0x3A3E44)
lens = c.mat('c100_lens', 'crystal', 0x8CCBE0)
lamp = c.mat('c100_lamp', 'energy', 0xFF6A1C)


@model('closing_order', grip=(8, 1), motion='greatsword')
def closing_order(m):
    """The order itself, as a plate of lead as tall as a forearm: orange hazard bands across it, three strokes of the tally and a red wax seal where a signature goes."""
    haft(m, -6, 4, 1.8, tape, orange, [(-5, -3), (0, 2)], cap=lead)
    m.box(3, 4, 6.6, 13, 5.4, 9.4, orange)
    m.box(5, 5.4, 7.0, 11, 26, 9.0, lead)
    m.box(5.8, 26, 7.2, 10.2, 28, 8.8, lead)
    m.box(6.8, 28, 7.4, 9.2, 30, 8.6, lead)
    m.box(7.5, 30, 7.6, 8.5, 31.4, 8.4, lead)
    for y in (9, 15, 21):
        m.box(4.8, y, 6.8, 11.2, y + 2.2, 9.2, orange)
        m.box(4.8, y + 2.2, 6.8, 11.2, y + 2.8, 9.2, tape)
    for x in (6.2, 7.6, 9.0):
        m.box(x, 12, 6.8, x + 0.7, 14.8, 7.0, tape)
    m.cone(8, 6.4, 7.4, 1.9, 1.9, wax, steps=1, facets=10)
    m.box(7.6, 18, 6.8, 8.4, 20, 7.0, lamp, glow=True)


@model('alarm_pike', grip=(8, 6), motion='polearm')
def alarm_pike(m):
    """A pole with a siren on top of it: two flared horns on a crossbar and a lead point between them. It winds up on its own when it is swung hard."""
    m.box(7, -12, 7, 9, 17, 9, wood)
    for y in (-8, 0, 8):
        m.box(6.6, y, 6.6, 9.4, y + 1.2, 9.4, orange)
    m.box(6.6, 2.6, 6.6, 9.4, 4.2, 9.4, tape)
    m.box(3.5, 17, 7.2, 12.5, 18.4, 8.8, lead)
    for side in (4.4, 11.6):
        m.cone(side, 18.4, 19.4, 1.0, 1.0, lead, steps=1, facets=8)
        m.cone(side, 19.4, 25, 1.2, 3.0, orange, steps=5, facets=10)
        m.cone(side, 24.4, 25.2, 3.0, 3.0, tape, steps=1, facets=10)
        m.box(side - 0.5, 21, 7.5, side + 0.5, 22.6, 8.5, lamp, glow=True)
    m.box(6.8, 18.4, 6.8, 9.2, 20.4, 9.2, lead)
    m.crystal(8, 20.4, 31.5, 1.5, lead, tip=0.55)
    m.box(7.6, 21, 7.6, 8.4, 27, 8.4, lamp, glow=True)
    m.box(6, -12, 6.6, 10, -10.6, 9.4, lead)


bow('flare_bow', 'steel', tape, orange, accent=lead, glow=lamp, length=34, style='recurve', string='white_wool')


@model('hatch_maul', grip=(8, 0), motion='hammer')
def hatch_maul(m):
    """A hatch wheel on a pole: the round handle of a blast door, four spokes and a hub, set on a collar of lead so it can be swung."""
    haft(m, -8, 12, 1.8, wood, orange, [(-7, -4), (4, 7)], cap=lead)
    m.box(5.5, 12, 5.5, 10.5, 15, 10.5, lead)
    m.ring(8, 23, 7.2, 1.7, 3.4, lead, segs=18, plane='xy')
    m.ring(8, 23, 5.4, 0.6, 2.2, orange, segs=14, plane='xy')
    m.box(6.2, 21.2, 6.2, 9.8, 24.8, 9.8, orange)
    for k in range(4):
        a = math.radians(45 + k * 90)
        m.beam((8, 23, 8), (8 + 6.4 * math.cos(a), 23 + 6.4 * math.sin(a), 8), 1.1, 1.8, lead)
    m.beam((8, 15, 8), (8, 21, 8), 1.6, 2.2, lead)
    m.box(7.5, 22.4, 9.2, 8.5, 23.6, 9.8, lamp, glow=True)


@model('wall_tally', grip=(8, 2), motion='staff')
def wall_tally(m):
    """A slate on a pole with the count chalked on it in fives, and a lamp on top that is always lit."""
    haft(m, -10, 12, 1.5, wood, orange, [(-9, -7), (4, 6)])
    m.box(2.5, 12, 6.6, 13.5, 26, 9.4, wood)
    m.box(3.3, 12.8, 6.2, 12.7, 25.2, 9.4, slate)
    for y in (15.2, 19.4, 23.0):
        for g in range(2):
            x = 4.2 + g * 4.4
            for i in range(4):
                m.box(x + i * 0.8, y - 1.3, 6.0, x + i * 0.8 + 0.4, y + 1.3, 6.3, white)
            m.beam((x - 0.3, y - 1.0, 6.0), (x + 3.3, y + 1.0, 6.0), 0.4, 0.3, white)
    m.box(7, 26, 7, 9, 27.4, 9, lead)
    m.cone(8, 27.4, 30.2, 1.4, 1.6, yellow, steps=2, facets=8)
    m.box(7.2, 27.8, 7.2, 8.8, 29.8, 8.8, lamp, glow=True)


pickaxe('plumb_pick', 'steel', wood, orange, accent=lead, length=22, style='straight')
toolaxe('fence_axe', 'steel', wood, orange, accent=lead, length=21, style='hatchet')
shovel('ash_scoop', lead, wood, orange, length=24, style='scoop')
hoe('drain_hoe', 'steel', wood, orange, length=24, style='hoe')
fishing_rod('dip_rod', 'wood_bamboo', tape, orange, accent=lamp, length=36, style='reel')


@model('spare_dial', kind='block')
def spare_dial(m):
    m.cone(8, 1, 3, 5.6, 5.4, lead, steps=2, facets=14)
    m.cone(8, 3, 3.9, 4.7, 4.7, orange, steps=1, facets=14)
    m.cone(8, 3.9, 4.6, 3.7, 3.7, white, steps=1, facets=14)
    m.box(7.5, 4.6, 5.2, 8.5, 5.2, 8.2, tape)
    m.box(9.6, 4.6, 8.2, 11.2, 5.0, 9.0, wax)
    m.box(7.3, 4.6, 7.3, 8.7, 5.6, 8.7, lead)
    m.box(3.2, 3, 7.2, 4.8, 4.6, 8.8, tape)
    m.box(11.2, 3, 7.2, 12.8, 4.6, 8.8, tape)


@model('dead_switch', kind='block')
def dead_switch(m):
    m.box(3, 1, 3, 13, 2.4, 13, lead)
    m.box(4.4, 2.4, 4.4, 11.6, 3.2, 11.6, slate)
    m.box(7, 3.2, 7, 9, 5, 9, tape)
    m.beam((8, 4, 8), (8, 11, 11), 1.5, 1.5, orange)
    m.box(7, 10.6, 10.4, 9, 12.2, 12.4, wax)
    m.box(4.2, 3.2, 10, 5.4, 3.8, 11.2, lamp, glow=True)


@model('hand_siren', kind='block')
def hand_siren(m):
    m.box(2.4, 1, 6.4, 13.6, 2.2, 9.6, wood)
    m.cone(5, 2.2, 4, 3.0, 3.4, lead, steps=1, facets=10)
    m.cone(5, 4, 11, 1.6, 4.6, orange, steps=5, facets=10)
    m.box(10.4, 2.2, 7, 13.4, 5, 9, lead)
    m.box(13, 3, 7.4, 15.4, 3.8, 8.6, yellow)
    m.box(4.4, 6, 7.4, 5.6, 8.4, 8.6, lamp, glow=True)


icons('sealsuit', pieces=('leggings', 'boots'), main=orange, trim=lead, dark=tape, accent=yellow, lit=lamp, legs='full', boots='tall')


@model('sealsuit_helmet', kind='worn', gui=ICON_VIEW)
def sealsuit_helmet(m):
    m.box(0.8, 2.4, 0.8, 15.2, 13.6, 15.2, orange)
    m.box(0.5, 11.6, 0.5, 15.5, 13.0, 15.5, lead)
    m.box(2.2, 5.2, 0.4, 13.8, 11.0, 0.9, tape)
    m.box(2.8, 5.8, 0.2, 13.2, 10.4, 0.6, lens)
    m.box(3.6, 9.6, 0.1, 6.0, 10.2, 0.4, white)
    m.box(1.6, 6.2, 0.4, 2.4, 9.6, 0.8, lead)
    m.box(13.6, 6.2, 0.4, 14.4, 9.6, 0.8, lead)
    for x in (4.6, 11.4):
        m.cone(x, 2.4, 6.4, 1.8, 1.5, lead, steps=3, facets=8)
        m.box(x - 1.4, 3.6, 0.2, x + 1.4, 4.2, 1.0, yellow)
    m.cone(8, 13.6, 17, 2.6, 1.6, lead, steps=2, facets=8)
    m.box(7.4, 16.4, 7.4, 8.6, 17.4, 8.6, lamp, glow=True)


@model('sealsuit_chestplate', kind='worn', gui=ICON_VIEW)
def sealsuit_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, orange)
    m.box(3.8, 2.4, 5.2, 12.2, 3.9, 10.8, yellow)
    m.box(3.8, 3.9, 5.2, 12.2, 5.0, 10.8, tape)
    m.beam((4.4, 12.6, 5.0), (11.6, 4, 5.0), 1.0, 0.8, lead)
    m.beam((11.6, 12.6, 5.0), (4.4, 4, 5.0), 1.0, 0.8, lead)
    m.box(6.2, 7.4, 4.6, 9.8, 9.6, 5.0, slate)
    m.box(6.8, 8.0, 4.4, 7.4, 9.0, 4.8, white)
    m.box(8.2, 8.0, 4.4, 8.8, 9.0, 4.8, white)
    m.box(7.5, 5.6, 4.4, 8.5, 6.4, 4.8, lamp, glow=True)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, orange)
        m.box(x0 - 0.2, 9.2, 4.6, x1 + 0.2, 10.4, 11.4, yellow)
    for x in (5.2, 10.8):
        m.cone(x, 3, 15, 1.7, 1.7, lead, steps=4, facets=8)
        m.cone(x, 14.4, 16.4, 1.7, 0.8, white, steps=1, facets=8)


@armor('sealsuit')
def sealsuit(s):
    """A sealed suit in hazard orange: a hood with a gold-green visor and a canister on each cheek, a lead harness crossed over the chest and two tall tanks hung down the back like folded wings."""
    s.ramp('suit', ['FFB04C', 'E8841C', 'B05A10', '6A3008'], 'SsuU')
    s.ramp('lead', ['C0C8D2', '8290A0', '525C6A', '2A3038'], 'LlmM')
    s.ramp('glass', ['E8FAFF', '8CD0E6', '3C88A8', '124058'], 'VvwW')
    s.ramp('tank', ['D4D8D0', 'A0A69C', '666C64', '363A36'], 'TtkK')
    s.dot('Y', 0xF2C41E)
    s.dot('B', 0x16181C)
    s.dot('R', 0xE0301C)
    s.dot('Q', 0xFFF2C8)

    h = s.head
    h.shade('suit')
    h.map('f', ['LLLLLLLL', 'SsssssuU', 'LVVwwwWL', 'LvQvwwWL', 'LvvvwwWL', 'LwwwWWWL', 'lmLLLLml', 'mMRBBRMm'])
    h.map('r', ['LLLLLLLL', 'SsssssuU', 'SsssssuU', 'LsssssuL', 'SsssssuU', 'SsssssuU', 'lmLsuUml', 'mMMssuMM'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['LLLLLLLL', 'SsssssuU', 'SsLLLLuU', 'SsLmmLuU', 'SsLmmLuU', 'SsLLLLuU', 'lmLsuULm', 'mMMMMMMm'])
    h.map('t', ['LLLLLLLL', 'LSssssuL', 'LSsLLsuL', 'LSsLRsuL', 'LSsLLsuL', 'LSssssuL', 'LsssssuL', 'LLLLLLLL'])
    s.hat.map('f', ['........'] * 5 + ['TT....TT', 'tK....Kt', 'KK....KK'])
    s.hat.map('r', ['........', '........', '........', '........', '.TTTT...', '.tkkK...', '.tkkK...', '.KKKK...'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('t', ['........', '...LL...', '..LMML..', '..LMRL..', '..LMML..', '...LL...', '........', '........'])

    b = s.body
    b.shade('suit')
    b.map('f', ['YBYBYBYB', 'SsssssuU', 'SLsssuLU', 'SsLsuLuU', 'SssLLusU', 'SsLMMLsU', 'SLsuuuLU', 'SsssssuU', 'SsssssuU', 'BYBYBYBY', 'SsssssuU', 'LlmmmmlM'])
    b.rect('f', 3, 4, 5, 7, 'M')
    b.dots('f', 'Q', (3, 5), (4, 5))
    b.dots('f', 'R', (4, 8))
    b.map('b', ['YBYBYBYB', 'SsssssuU', 'SsLllLuU', 'SsLTtLuU', 'SsLTtLuU', 'SsLTtLuU', 'SsLllLuU', 'SsmMMmuU', 'SsLllLuU', 'BYBYBYBY', 'SsssssuU', 'LlmmmmlM'])
    for face in 'rl':
        b.map(face, ['YBYB', 'SssU', 'SssU', 'LssU', 'SssU', 'SssU', 'SssU', 'LssU', 'SssU', 'BYBY', 'SssU', 'lmmM'])
    b.map('t', ['LLLLLLLL', 'LSsssssL', 'LSsssssL', 'LLLLLLLL'])
    a = s.arm
    a.shade('suit')
    for face in 'frbl':
        a.map(face, ['LlmM', 'SssU', 'SssU', 'SssU', 'SssU', 'SssU', 'SssU', 'BYBY', 'YBYB', 'LllM', 'lmmM', 'MMMM'])
    a.map('t', ['LLLL', 'LssL', 'LssL', 'LLLL'])
    w = s.waist
    w.shade('suit')
    for face in 'fb':
        w.map(face, ['LlmmmmlM', 'SssRRssU', 'SssssssU', 'SsssssuU', 'BYBYBYBY', 'YBYBYBYB'], y=6)
    w.map('r', ['LllM', 'SssU', 'SssU', 'SssU', 'BYBY', 'YBYB'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('suit')
    for face in 'frbl':
        g.map(face, ['SssU'] * 5 + ['LllM', 'LllM'] + ['SssU'] * 3 + ['BYBY', 'YBYB'])
    f = s.foot
    f.shade('lead')
    for face in 'frbl':
        f.map(face, ['LllM', 'LllM', 'YBYB', 'lmmM', 'mMMM', 'MMMM'], y=6)
    f.map('f', ['LllM', 'LllM', 'YBYB', 'lvvM', 'mMMM', 'MMMM'], y=6)
    f.map('u', ['MMMM', 'MmmM', 'MmmM', 'MMMM'])

    # The tanks: two tall cylinders hung from the shoulders, a valve at the top of each and a hazard band round the middle.
    shape = ['...##.....', '..####....'] + ['.######...'] * 16 + ['..####....', '...##.....']
    copykit.armor_tool.WING_SHAPES['tanks'] = shape
    wings(s, 'tank', 'tanks', lining='lead', edge='lead')
    k = s.wing
    for y in range(20):
        for x in range(10):
            if shape[y][x] != '#':
                continue
            if y in (7, 9):
                k.put('b', x, y, 'Y' if (x + y) % 2 == 0 else 'B')
            elif y == 8:
                k.put('b', x, y, 'B' if x % 2 == 0 else 'Y')
            elif y in (2, 3) and x in (3, 4):
                k.put('b', x, y, 'R')
            elif y == 17:
                k.put('b', x, y, 'M')
            elif x == 1:
                k.put('b', x, y, 'T')
            elif x == 6:
                k.put('b', x, y, 'k')


# Who is still out there.

@humanoid('lastreading_watchman')
def watchman(s):
    """A night watchman in a sealed suit gone the grey of the ash, still walking his round with a hand lamp on his shoulder and his eyes on the ground."""
    s.ramp('suit', ['D8A460', 'B07A38', '7A5224', '462E14'], 'SsuU')
    s.ramp('ash', ['E4E0D8', 'B8B4AC', '868078'], 'AaZ')
    s.ramp('glass', ['CCEEF4', '6CA8BC', '2C6078'], 'VvW')
    s.cover('suit')
    s.body.rect('f', 0, 0, 8, 2, 'A').rect('f', 0, 6, 8, 7, 'a').vline('f', 3, 2, 12, 'u').vline('f', 4, 2, 12, 'u')
    s.arm.shade('suit', tone=1)
    s.arm.rect('f', 0, 0, 4, 3, 'A')
    s.leg.shade('suit', tone=2)
    s.leg.rect('f', 0, 9, 4, 12, 'Z')
    s.head.shade('suit')
    s.head.rect('f', 1, 2, 7, 6, 'V')
    s.head.rect('f', 1, 4, 7, 6, 'v')
    s.head.rect('f', 1, 5, 7, 6, 'W')
    s.head.rect('f', 0, 0, 8, 1, 'A')
    k = s.kit
    k.at(0, 0.5, 0, 9.6, 9.6, 9.6, '7A5224')
    k.at(0, 0.6, 4.9, 6.6, 3.8, 0.8, '2C6078')
    k.at(0, 0.7, 5.2, 5.4, 2.6, 0.5, '6CA8BC')
    for x in (-3.6, 3.6):
        k.at(x, -2.2, 4.6, 1.8, 2.4, 2.4, '525C6A')
    k.at(0, 5.3, 0, 3, 1.4, 3, '525C6A')
    k.at(6.0, -1.4, 1.2, 2.8, 2.0, 2.0, 'F2C41E')
    k.at(6.0, -1.4, 2.5, 1.2, 1.2, 0.8, 'FFE8A0')
    k.at(0, -1.6, -5.8, 3.4, 8.0, 2.4, '868078')


@humanoid('lastreading_counter')
def counter(s):
    """The one who stayed at the wall. A thin orange suit, a hood with no visor at all and a board hung from the neck with the count on it."""
    s.ramp('suit', ['F0B05A', 'D88428', 'A05A14', '5E3208'], 'SsuU')
    s.ramp('slate', ['6A6E74', '4A4E54', '2A2E34'], 'LlM')
    s.ramp('chalk', ['FFFFFF', 'D8D8D0', 'A8A8A0'], 'CcZ')
    s.cover('suit')
    for part in (s.body, s.arm, s.leg):
        part.shade('suit')
    s.body.rect('f', 1, 2, 7, 9, 'L').rect('f', 1, 2, 7, 3, 'l')
    for x in (2, 4, 6):
        s.body.vline('f', x, 4, 8, 'C')
    s.body.line('f', 1, 8, 6, 4, 'c')
    s.leg.shade('suit', tone=1)
    s.head.shade('suit')
    s.head.rect('f', 1, 3, 7, 6, 'M')
    s.head.rect('f', 2, 4, 3, 5, 'C').rect('f', 5, 4, 6, 5, 'C')
    k = s.kit
    k.at(0, 0.4, 0, 9.4, 9.2, 9.4, 'A05A14')
    k.at(0, 0.4, 4.9, 6.4, 3.6, 0.7, '2A2E34')
    k.at(0, 1.4, 4.8, 8.4, 0.6, 0.8, 'F2C41E')
    k.at(0, -4.6, 3.6, 9, 9, 1.4, '4A4E54')
    k.at(0, -4.6, 4.4, 8, 8, 0.4, '6A6E74')
    k.at(-3.4, -4.6, 4.7, 0.5, 5.5, 0.4, 'FFFFFF')
    k.at(-1.6, -4.6, 4.7, 0.5, 5.5, 0.4, 'FFFFFF')
    k.at(0.2, -4.6, 4.7, 0.5, 5.5, 0.4, 'FFFFFF')
    k.at(2.0, -4.6, 4.7, 0.5, 5.5, 0.4, 'D8D8D0')


@humanoid('lastreading_washer')
def washer(s):
    """The one that was sent to hose the crew down. A heavy rubber apron, a bell of a hood and a spray gun in one hand that has not been let go."""
    s.ramp('rubber', ['B4A44C', '8A7C2C', '5A501A', '2E2808'], 'RrqQ')
    s.ramp('lead', ['C0C8D2', '8290A0', '525C6A', '2A3038'], 'LlmM')
    s.ramp('glass', ['CCEEF4', '6CA8BC', '2C6078'], 'VvW')
    s.cover('rubber')
    for part in (s.body, s.arm, s.leg):
        part.shade('rubber')
    s.body.rect('f', 0, 0, 8, 1, 'L').rect('f', 1, 3, 7, 12, 'q').rect('f', 1, 3, 7, 4, 'r').hline('f', 11, 1, 7, 'Q')
    s.arm.rect('f', 0, 8, 4, 12, 'L')
    s.leg.shade('rubber', tone=2)
    s.head.shade('rubber')
    s.head.rect('f', 1, 2, 7, 5, 'V').rect('f', 1, 4, 7, 5, 'W')
    k = s.kit
    k.at(0, 0.8, 0, 11.4, 11.4, 11.4, '5A501A')
    k.at(0, 0.6, 5.9, 8.4, 4.2, 0.8, '2C6078')
    k.at(0, 0.8, 6.3, 7.0, 3.0, 0.5, '6CA8BC')
    k.at(0, 6.4, 0, 6.4, 1.6, 6.4, '525C6A')
    k.at(0, -3.4, 6.0, 7, 2.4, 1.2, '2A3038')
    k.at(-6.4, -3.0, 2.4, 1.4, 1.4, 7.0, '525C6A')
    k.at(-6.4, -3.0, 6.4, 2.4, 2.4, 2.0, 'F2C41E')
    k.at(0, 0.4, -6.4, 6, 9.0, 2.6, '525C6A')

# The places are drawn in places_lastreading.py. Everything there was made by people who may not stand still.
import places_lastreading  # noqa: E402

places_lastreading.draw(c)
