"""Copy 5, The Steps: quarry sand and kerb grey with survey red and white, under a hard flat noon over ground that comes in levels."""

from copykit import *  # noqa: F401,F403

c = Copy('5')
c.world(sky=0xA6C4E0, fog=0xE2DCC8, clouds=0xF6F2E6, cloud_height=300, sunlight=0xFFF2DC, light=0x0E0C08, particle='white_ash', chance=0.0015)
c.biome('steps_terraces', grass=0x8AB450, foliage=0x6E9A3E, water=0x4A8AD0)
c.biome('steps_squares', grass=0x6EC048, foliage=0x4EA838, water=0x2E8AE8, sky=0x9CC8F0)
c.biome('steps_quarry', grass=0xB0A070, foliage=0x9A9060, water=0x6A9AA0, fog=0xE8DCC0, particle='white_ash', chance=0.006)

c.ground('riserstone', 'strata', 0xC8BC9A, accent=0x9A8C6A, second=0xE6DEC6)
c.ground('kerbstone', 'tile', 0xD6D2C8, accent=0x8A8478)
c.ground('flatcloud', 'paper', 0xF6F6F2)
c.ore('stepstone', 0xB8A27A, 'cube', 'block', 'plate', host='riserstone')
c.ore('plumbite', 0x6A7080, 'bar', 'lump', 'ingot')
c.ore('cubic_tin', 0xD0D4D8, 'bead', 'twins', 'cube')
c.ore('level_salt', 0xF2EEE2, 'flake', 'flakes', 'disc')
c.icon('plumb_weight', 0xE0B040, ['', '.......kk', '.......kk', '.......kk', '.......kk', '.....rrrrrr', '.....221123', '....21111233', '....21112233', '.....211233',
                                  '.....212234', '......2234', '......2344', '.......34', '.......4'], k=0x5A5048, r=0x6A7080)
c.food('square_meal', 'tablet', 0xC89A5A, a=0x8A4A2A, b=0xE8D8A0)
c.food('salt_lick', 'sweet', 0xF0ECE0, a=0xD8D0C0, b=0xB8B0A0)

stepstone = c.mat('c5_stepstone', 'rock', 0xC8B48A)
plumbite = c.mat('c5_plumbite', 'metal', 0x6A7080)
tin = c.mat('c5_tin', 'metal', 0xD0D4D8)
salt = c.mat('c5_salt', 'crystal', 0xF4F0E6)
hazard = c.mat('c5_hazard', 'enamel', 0xE8C030)
canvas = c.mat('c5_canvas', 'cloth', 0x9A8A6A)
ochre = c.mat('c5_ochre', 'clay', 0xB8602E)


# Gear. Cut to size by people who had stopped trusting anything that was not square.

@model('even_edge', grip=(8, 1), motion='greatsword')
def even_edge(m):
    haft(m, -5, 4, 2.2, canvas, plumbite, [(-4, -3), (1, 2)], cap=tin)
    m.box(3.4, 4, 6.4, 12.6, 5.4, 9.6, plumbite)
    m.box(4.6, 5.4, 6.8, 11.4, 6.6, 9.2, stepstone)
    # The blade comes down in steps, each one with a kerb along its foot.
    for y0, y1, w in ((6.6, 12.4, 2.7), (12.4, 17.8, 2.15), (17.8, 22.6, 1.6), (22.6, 26.6, 1.05), (26.6, 30, 0.55)):
        m.box(8 - w, y0, 7.45, 8 + w, y1, 8.55, tin)
        m.box(8 - w - 0.25, y0, 7.3, 8 + w + 0.25, y0 + 0.7, 8.7, ochre)
    m.box(7.55, 7.2, 7.3, 8.45, 11.6, 8.7, salt, glow=True)


@model('tamping_maul', grip=(8, 0), motion='hammer')
def tamping_maul(m):
    haft(m, -8, 16, 1.9, 'wood_spruce', canvas, [(-7, -5), (6, 7)], cap=plumbite)
    # A head stacked like a spoil heap: three squares each smaller than the last, with a striking face on the bottom.
    m.box(2.6, 16, 2.6, 13.4, 21, 13.4, plumbite)
    m.box(4, 21, 4, 12, 24, 12, stepstone)
    m.box(5.4, 24, 5.4, 10.6, 26.2, 10.6, plumbite)
    m.box(6.8, 26.2, 6.8, 9.2, 27.6, 9.2, tin)
    m.box(2.2, 15.2, 2.2, 13.8, 16.2, 13.8, ochre)
    m.box(7.3, 27.6, 7.3, 8.7, 28.6, 8.7, salt, glow=True)


@model('benching_axe', grip=(8, 0), motion='axe')
def benching_axe(m):
    haft(m, -8, 22, 1.8, 'wood_spruce', ochre, [(-7, -5), (4, 5)], cap=tin)
    m.box(6.4, 15, 6.6, 9.6, 23, 9.4, plumbite)
    # The bit is cut in benches: three square steps out to the edge.
    m.box(9.6, 14.5, 7.3, 12.4, 23.5, 8.7, tin)
    m.box(12.4, 13, 7.4, 15, 25, 8.6, tin)
    m.box(15, 11.5, 7.5, 17.6, 26.5, 8.5, tin)
    m.box(17.6, 11.5, 7.55, 18.4, 26.5, 8.45, salt)
    m.box(4, 18, 7.4, 6.4, 21, 8.6, stepstone)
    m.box(7.3, 19.2, 9.4, 8.7, 20.6, 9.9, hazard)


@model('feeler_gauge', grip=(8, 1), motion='dagger')
def feeler_gauge(m):
    haft(m, -4, 4, 2.2, plumbite, canvas, [(-3, -2)])
    m.box(6, 4, 6.8, 10, 5.4, 9.2, tin)
    # A fan of thin blades, each a hair thicker than the one before.
    for i, a in enumerate((-18, -9, 0, 9, 18)):
        m.rbox(8 - a * 0.12, 11.5, 8, 1.0 + i * 0.12, 12, 0.35 + i * 0.05, tin if i % 2 else salt, axis='z', angle=a)
    m.ring(8, 4.6, 1.2, 0.6, 0.6, hazard)


bow('grid_bow', tin, canvas, plumbite, accent=ochre, glow=salt, length=34, style='long', string='white_wool')

pickaxe('bench_pick', plumbite, 'wood_spruce', stepstone, accent=tin, length=22, style='straight')
toolaxe('square_hatchet', tin, 'wood_spruce', canvas, accent=ochre, length=20, style='broad')
shovel('level_spade', plumbite, 'wood_spruce', tin, length=25, style='square')
hoe('row_hoe', tin, 'wood_spruce', plumbite, length=24, style='hoe')
fishing_rod('square_rod', 'wood_spruce', canvas, tin, glow=salt, length=34, style='plain')


@model('spirit_level', kind='block')
def spirit_level(m):
    m.box(1, 1, 6, 15, 3.4, 10, 'wood_spruce')
    m.box(0.6, 3.4, 5.6, 15.4, 4, 10.4, tin)
    m.box(5.4, 3.4, 6.8, 10.6, 4.6, 9.2, 'glass_green')
    m.box(7.5, 4.0, 7.5, 8.5, 4.7, 8.5, salt, glow=True)
    m.box(1.4, 1.6, 7, 2.4, 3.6, 9, hazard)


@model('hanging_bob', kind='block')
def hanging_bob(m):
    m.ring(8, 13.6, 1.4, 0.5, 0.5, tin)
    m.box(7.7, 8.6, 7.7, 8.3, 12.4, 8.3, canvas)
    m.cone(8, 8.6, 2, 3.2, 0.4, 'gold', steps=5)
    m.box(7.4, 1, 7.4, 8.6, 2.2, 8.6, plumbite)


@model('carried_step', kind='block')
def carried_step(m):
    m.box(2, 1, 3, 14, 5, 13, 'wood_oak')
    m.box(2, 5, 3, 14, 9, 8, 'wood_oak')
    m.box(1.6, 4.6, 2.6, 14.4, 5.2, 13.4, ochre)
    m.box(4, 9, 5, 5.4, 11, 6.2, plumbite)
    m.box(10.6, 9, 5, 12, 11, 6.2, plumbite)
    m.box(4, 10.4, 5, 12, 11.4, 6.2, plumbite)


icons('terrace', main=stepstone, trim=ochre, dark='coal', accent='gold', lit=salt, helm='helm', face='slit', top='ridge', arms='pads', front='plate', legs='full', boots='boots')


@armor('terrace')
def terrace(s):
    """A walking spoil heap: sand coloured plates stacked in tiers, each a size smaller than the one under it, banded in quarry red,
    with a gold capstone on the helm and a hem cut in steps."""
    s.ramp('sand', ['F2E4B8', 'D8C08A', 'B09A64', '7A6A44'], 'SsdD')
    s.ramp('red', ['E89A60', 'B8602E', '80401C'], 'RrO')
    s.ramp('gold', ['FFE68A', 'E0B040', '9A7020'], 'GgQ')
    s.dot('E', 0xFFFFF0)
    h = s.head
    h.shade('sand')
    h.map('f', ['DdsGGsdD', 'dsSSSSsd', 'RrRrRrRr', 'sSDEEDSs', 'SsDDDDsS', 'RrRrRrRr', 'SsSSSSsS', 'DdDdDdDd'])
    h.map('r', ['DdssssdD', 'dsSSSSsd', 'RrRrRrRr', 'SsssssSd', 'SssddssD', 'RrRrRrRr', 'SsSSSSsD', 'DdDdDdDd'])
    h.copy('r', 'l', flip=True)
    h.copy('r', 'b')
    h.map('t', ['DDDDDDDD', 'DddddddD', 'DdSSSSdD', 'DdSGGSdD', 'DdSGgSdD', 'DdSSSSdD', 'DddddddD', 'DDDDDDDD'])
    # The tiers stand out from the helm as lips, each narrower than the one under.
    s.hat.map('f', ['..GgGg..', '.RrRrRr.', '........', '........', '........', 'SsSSSSsS', '........', '........'])
    s.hat.map('r', ['..GgGg..', '.RrRrRr.', '........', '........', '........', 'SsSSSSsS', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.copy('r', 'b')
    b = s.body
    b.shade('sand')
    b.map('f', ['RrRrRrRr', 'SsssssSD', 'SsdGGdsD', 'SdGggGdD', 'dGgQQgGD', 'RrRrRrRr', 'SsssssSD', 'SsSssSsD', 'RrRrRrRr', 'SsssssSD', 'SsSssSsD', 'DdDdDdDd'])
    b.map('b', ['RrRrRrRr', 'SsssssSD', 'SsSSSSsD', 'SsSddSsD', 'SsSddSsD', 'RrRrRrRr', 'SsssssSD', 'SsdddssD', 'RrRrRrRr', 'SsssssSD', 'SsSssSsD', 'DdDdDdDd'])
    b.notch('f', 'b', [2, 1, 0, 0, 0, 0, 1, 2])
    b.notch('b', 'b', [2, 1, 0, 0, 0, 0, 1, 2])
    b.outline('sand', faces='fb', borders='b')
    a = s.arm
    for face in 'frb':
        a.map(face, ['GgGQ', 'RrRO', 'SssD', 'SsdD', 'RrRO', 'SsdD', 'sddD', 'RrRO', 'SsdD', 'sddD', 'SsdD', 'DDDD'])
    a.map('l', ['gGgQ', 'rRrO', 'sddD', 'sddD', 'rRrO', 'sddD', 'dddD', 'rRrO', 'sddD', 'dddD', 'sddD', 'DDDD'])
    a.map('t', ['GGGg', 'GggQ', 'GggQ', 'gQQQ'])
    a.notch('f', 'b', [0, 1, 1, 0])
    w = s.waist
    w.shade('sand', rows=(6, 12), faces='rflb')
    for face in 'fb':
        w.map(face, ['RrRrRrRr', 'SsssssSD', 'SsSssSsD', 'RrRrRrRr', 'SsssssSD', 'DdDdDdDd'], y=6)
        w.notch(face, 'b', [0, 0, 1, 2, 2, 1, 0, 0])
    w.map('r', ['RrRO', 'SssD', 'SsdD', 'RrRO', 'SsdD', 'DdDd'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    for face in 'frbl':
        g.map(face, ['SssD', 'SsdD', 'RrRO', 'SssD', 'SsdD', 'RrRO', 'SssD', 'SsdD', 'RrRO', 'SssD', 'SsdD', 'DdDd'])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['RrRO', 'SssD', 'SsdD', 'GgGQ', 'RrRO', 'DdDD'], y=6)
    f.shade('sand', faces='u')


# The crew, or what the copy kept of them.

@humanoid('steps_leveller')
def leveller(s):
    """A quarry hand in canvas overalls with a spirit level strapped across the eyes, so everything is checked before it is seen."""
    s.ramp('canvas', ['C8B88A', '9A8A64', '6E6244', '4A402C'], 'CcdD')
    s.ramp('skin', ['C8A888', '9A7A60', '6A5240'], 'Hhk')
    s.dot('Y', 0xE8C030)
    s.cover('canvas')
    s.body.rect('f', 1, 0, 3, 7, 'd').rect('f', 5, 0, 7, 7, 'd').rect('f', 1, 4, 7, 8, 'C').dots('f', 'Y', (2, 1), (5, 1))
    s.leg.shade('canvas', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 2, 6, 6, 7, 'k')
    k = s.kit
    k.at(0, 4.6, 4.6, 10, 1.8, 1.4, '8A6A40')
    k.at(0, 4.6, 5.3, 3, 0.9, 0.4, '9AE070', glow=True)
    k.at(0, 4.6, 5.4, 0.7, 0.6, 0.3, 'F4FFF0', glow=True)
    k.at(0, 8.6, 0, 9.2, 1.6, 9.2, 'E8C030')
    k.at(0, 9.8, 0.4, 7, 1, 7, 'E8C030')


@humanoid('steps_plumbline')
def plumbline(s):
    """Long and grey and hung straight, with a lead plumb where the head should be and the line going up out of it to nothing."""
    s.ramp('lead', ['A0A6B4', '7A8090', '545A68', '343844'], 'LlnN')
    s.ramp('line', ['E8E0C8', 'B8B098'], 'Ww')
    s.cover('lead')
    s.body.vline('f', 3, 0, 12, 'W').vline('f', 4, 0, 12, 'w').vline('b', 3, 0, 12, 'W').vline('b', 4, 0, 12, 'w')
    s.head.shade('lead')
    k = s.kit
    k.cone(0, 9.2, 0.4, 0, 4.8, 0.6, '7A8090', steps=5)
    k.at(0, 9.6, 0, 3, 0.8, 3, '545A68')
    k.at(0, 12.4, 0, 0.5, 5, 0.5, 'E8E0C8')
    k.at(0, 4.4, 4.8, 3.6, 0.7, 0.3, 'F4F0E6', glow=True)


@humanoid('steps_grader')
def grader(s):
    """The Grader: a big man in a hazard vest with a grading blade bolted across his face."""
    s.ramp('vest', ['F8D850', 'E0B030', 'A07818', '604808'], 'VvdD')
    s.ramp('work', ['7A7060', '544A3E', '382F26'], 'Wwk')
    s.cover('work')
    s.body.shade('vest', rows=(0, 9))
    s.body.rect('f', 0, 3, 8, 4, 'k').rect('f', 0, 6, 8, 7, 'k').rect('b', 0, 3, 8, 4, 'k').rect('b', 0, 6, 8, 7, 'k')
    s.head.shade('work')
    k = s.kit
    k.at(0, 3.4, 5.2, 11, 4.4, 0.9, 'E0B030')
    for x in (-4, -1.4, 1.4, 4):
        k.at(x, 3.4, 5.7, 1.2, 4.4, 0.3, '1A1A1A')
    k.at(0, 1.0, 5.6, 11.6, 0.6, 1.4, 'A0A6B4')
    k.at(0, 8.8, 0, 9.4, 1.4, 9.4, 'E0B030')


# What the crew built while it looked for one slope.
import places_steps  # noqa: E402

places_steps.draw(c)
