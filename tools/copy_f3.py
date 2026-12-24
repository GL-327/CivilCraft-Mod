"""Copy F3, The Drip: one drop, falling from E3. Clear water curved up at the edges, a skin of it to stand on, ore and lost things hanging in it and a flat dark
surface far overhead that is nearer every time you look."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f3')
c.world(sky=0x07121F, fog=0x2F7A9C, clouds=None, fog_end=210, sun_at=100, daylight=0.7, stars=0.0, sunlight=0xBFE6FF, light=0x2A5878, ambient=0.18,
        music='minecraft:music.game', particle='dripping_water', chance=0.004)
c.biome('skin_flats', grass=0x78C8E8, water=0x6FC8F0, sky=0x07121F, fog=0x2F7A9C, particle='dripping_water', chance=0.005, temp=0.5)
c.biome('splash_crowns', grass=0xDDF2FF, water=0x9AD8F4, sky=0x0A1A2C, fog=0x6AA8C8, particle='white_ash', chance=0.003, temp=0.2)
c.biome('bead_domes', grass=0x5CB4DC, water=0x4FA8D8, sky=0x061018, fog=0x2A6E94, particle='bubble_pop', chance=0.004, temp=0.6)
c.biome('meniscus', grass=0x4A94BC, water=0x3F78B8, sky=0x050C16, fog=0x1E4E70, fog_end=150, particle='falling_dripstone_water', chance=0.003, temp=0.4)

c.ground('drip_skin', 'swirl', 0x78C8E8, accent=0xB8EEFF, second=0x4A98C8)
c.ground('drip_lens', 'crackle', 0x24506C, accent=0x7CC0DC, second=0x143040)
c.ground('drip_splash', 'shards', 0xEAF8FF, accent=0xB8DCF0, second=0xFFFFFF)
c.ground('drip_bead', 'bubbles', 0x5CB4DC, accent=0xA8E4FF, second=0x3C86B4)
c.ore('drip_beadsilver', 0xDCE8F0, 'bead', 'beads', 'bead', host='drip_lens')
c.ore('drip_skinstone', 0x6FD0D8, 'vein', 'curl', 'leaf', host='drip_lens')
c.ore('drip_splashcrown', 0xFFFFFF, 'clump', 'shards', 'star', host='drip_lens')
c.ore('drip_fallwater', 0x3A62E0, 'flake', 'flakes', 'drop', host='drip_lens')
c.icon('drip_meniscus', 0x6CC4E8, ['', '..2............2', '..22..........22', '..32..........23', '...32........23', '...332......233', '....3322222233', '.....33333333',
                                   '......444444', '.......4444', '', '', '', ''], w=0xFFFFFF)
c.food('drip_dew_sweet', 'sweet', 0x9ED8F4, a=0xE4FAFF, b=0x4FA8D8, c=0x2A6E94)
c.food('drip_fall_cordial', 'flask', 0x3A62E0, a=0x9AB8FF, b=0x1E3AA0, c=0x7CC0E8)

glass = c.mat('cf03_glass', 'crystal', 0x82C8EE)
deep = c.mat('cf03_deep', 'crystal', 0x3F78B8)
frame = c.mat('cf03_frame', 'metal', 0x44607A)
foam = c.mat('cf03_foam', 'enamel', 0xF4FBFF)
skinm = c.mat('cf03_skin', 'satin', 0xD8A890)
dusk = c.mat('cf03_dusk', 'satin', 0x1C2C3C)
brass = c.mat('cf03_brass', 'metal', 0xC8A050)
lit = c.mat('cf03_lit', 'energy', 0x9AE4FF)


@model('drip_terminal', grip=(8, 1))
def terminal(m):
    """A blade that is a drop turned the other way up: broad and round at the guard, running to a point, with a ring of splash for a crossguard."""
    haft(m, -6, 4, 1.7, 'wood_dark_oak', dusk, [(-5, -1)], cap=brass)
    m.ring(8, 5, 4.4, 0.9, 1.4, foam, segs=12, plane='xz')
    m.box(5.6, 4.4, 6.6, 10.4, 5.6, 9.4, frame)
    for i in range(9):
        w = max(0.5, 3.4 * (1 - (i / 9) ** 1.5) + 0.5)
        m.box(8 - w, 5.6 + i * 2.7, 7.3, 8 + w, 8.4 + i * 2.7, 8.7, glass)
    m.box(7.5, 6, 7.1, 8.5, 28, 8.9, lit, glow=True)
    m.crystal(8, 28.5, 31.4, 0.9, foam, tip=0.5, facets=6)
    for sx in (-1, 1):
        m.spike(8 + sx * 4.2, 5.6, 8 + sx * 6.4, 9.4, 1.0, foam, steps=3)


@model('drip_skipstone', grip=(8, 1), motion='dagger')
def skipstone(m):
    """A flat round stone on a short handle, with three smaller drops left in the air along the line it would skip."""
    haft(m, -5, 3, 1.6, 'wood_dark_oak', dusk, [(-4, 0)], cap=frame)
    m.box(5, 3, 7, 11, 4.4, 9, frame)
    m.rbox(8, 11, 8, 10, 10, 1.4, deep, 'z', 0)
    m.rbox(8, 11, 8, 10, 10, 1.4, deep, 'z', 45)
    m.rbox(8, 11, 8, 6.4, 6.4, 1.8, glass, 'z', 22)
    m.ring(8, 11, 4.6, 0.7, 1.9, foam, segs=10)
    for x, y, r in ((13.5, 20, 1.5), (15, 24.2, 1.1), (16.4, 27.4, 0.8)):
        m.gem(x, y, r * 2, r * 1.4, lit, glow=True)


@model('drip_plumb', grip=(8, 0), motion='polearm')
def plumb(m):
    """A spear that is a plumb bob on a pole: a heavy brass point that is wider in the middle, a collar of foam and a cord looped down the shaft."""
    m.rod(8, -9, 18, 1.6, 'wood_dark_oak')
    for a, b in ((-8, -4), (6, 10)):
        m.rod(8, a, b, 2.2, dusk)
    m.path([(7, 12), (9.2, 9), (6.8, 6), (9.2, 3), (6.8, 0), (9, -3)], 0.5, 0.6, foam)
    m.cone(8, 17, 21, 1.6, 4.2, brass, steps=3)
    m.cone(8, 21, 31, 4.2, 0.3, brass, steps=6)
    m.ring(8, 21, 4.8, 0.8, 1.2, foam, segs=12, plane='xz')
    m.box(7.5, 22, 7.5, 8.5, 30, 8.5, lit, glow=True)


@model('drip_dead_weight', grip=(8, 0), motion='hammer')
def dead_weight(m):
    """A drop the size of a head that has stopped falling: round at the bottom, pointed at the top, hung on a yoke from a short haft and ringed with splash."""
    haft(m, -9, 15, 1.9, 'wood_dark_oak', dusk, [(-8, -3)], cap=brass, bands=(6,), band=frame)
    m.arc(8, 15, 4.2, 0, 180, 1.0, 1.6, frame)
    m.cone(8, 15, 19, 2.0, 6.0, deep, steps=3, facets=8)
    m.cone(8, 19, 31, 6.0, 0.4, deep, steps=7, facets=8)
    m.box(7.2, 17, 6.6, 8.8, 29, 9.4, lit, glow=True)
    for sx in (-1, 1):
        m.spike(8 + sx * 5.6, 19, 8 + sx * 8.8, 23.5, 1.2, foam, steps=3)
        m.spike(8 + sx * 3.4, 25, 8 + sx * 5.6, 29, 0.9, foam, steps=3)


@model('drip_underside', grip=(8, 0), motion='staff')
def underside(m):
    """A staff whose head is a ring with a drop in it and the same drop upside down below it, and a flat line across the middle where the two meet."""
    haft(m, -10, 18, 1.5, 'wood_dark_oak', dusk, [(-9, -4)], cap=brass, bands=(12,), band=frame)
    m.ring(8, 25, 5.8, 1.2, 1.6, glass, segs=14)
    m.slab(2.6, 24.5, 13.4, 25.5, 1.2, foam)
    m.gem(8, 28.2, 3.6, 2, lit, glow=True)
    m.gem(8, 21.8, 3.6, 2, deep)
    m.crystal(8, 29.6, 31.4, 0.5, foam, tip=0.5, facets=6)
    m.crystal(8, 18, 19.6, 0.4, foam, tip=0.5, facets=6)


pickaxe('drip_pick', 'steel', 'wood_dark_oak', glass, accent=foam, length=22, style='curved')
toolaxe('drip_hatchet', 'steel', 'wood_dark_oak', deep, accent=foam, length=21, style='hatchet')
shovel('drip_scoop', glass, 'wood_dark_oak', frame, length=26, style='scoop')
hoe('drip_wiper', 'steel', 'wood_dark_oak', dusk, accent=glass, length=24, style='scythe')
fishing_rod('drip_line', 'wood_bamboo', foam, frame, accent=deep, length=36, style='reel')


@model('drip_air_bead', kind='block')
def air_bead(m):
    m.cone(8, 2, 9, 2.0, 5.0, glass, steps=3, facets=8)
    m.cone(8, 9, 14, 5.0, 0.6, glass, steps=4, facets=8)
    m.box(6.6, 5, 6.6, 9.4, 8, 9.4, lit, glow=True)
    m.box(7.4, 11.5, 6.8, 8.6, 12.5, 7.2, foam)


@model('drip_dew_loupe', kind='block')
def dew_loupe(m):
    m.ring(8, 9, 4.6, 1.2, 1.4, brass, segs=12)
    m.box(7.6, 0, 7.4, 8.4, 4.2, 8.6, brass)
    m.cone(8, 6, 9, 3.4, 3.4, glass, steps=1, facets=8)
    m.box(7, 8, 7.2, 9.4, 10.4, 8.8, foam)


@model('drip_pocket_skin', kind='block')
def pocket_skin(m):
    m.cone(8, 1, 3.4, 4.8, 6.4, glass, steps=2, facets=14)
    m.cone(8, 3.4, 5.4, 6.4, 5.6, deep, steps=1, facets=14)
    m.box(5, 5, 6.8, 11, 6.2, 9.2, foam)
    m.box(7, 6, 7, 9, 9, 9, lit, glow=True)


@model('drip_bell_helmet', kind='worn', gui=ICON_VIEW)
def bell_helmet(m):
    """A dome of clear panes on a ring of frame with the wearer's face swimming large inside it, rivets round the neck and a crown of splash on the top."""
    m.box(0.4, 2.4, 0.4, 15.6, 4.8, 15.6, frame)
    for i in range(8):
        a = math.radians(i * 45)
        m.box(7.6 + math.cos(a) * 7.4, 3.0, 7.6 + math.sin(a) * 7.4, 8.4 + math.cos(a) * 7.4, 4.4, 8.4 + math.sin(a) * 7.4, brass)
    m.cone(8, 4.8, 14, 7.6, 4.4, glass, steps=5, facets=8)
    m.cone(8, 14, 16.4, 4.4, 1.6, glass, steps=2, facets=8)
    m.box(3.6, 5.6, 1.2, 12.4, 12.2, 3.6, skinm)
    m.box(4.6, 9, 0.9, 6.4, 10.6, 1.3, dusk)
    m.box(9.6, 9, 0.9, 11.4, 10.6, 1.3, dusk)
    m.box(6, 6.4, 0.9, 10, 7.4, 1.3, dusk)
    m.box(5.8, 15.5, 5.8, 10.2, 16.2, 10.2, foam)
    for dx, dz, h, lean in ((-3.2, 0, 21, -3), (3.2, 0, 21, 3), (0, -3.2, 20, 0), (0, 3.2, 20, 0), (0, 0, 23, 0)):
        m.crystal(8 + dx, 16, h, 0.9, foam, tip=0.5, lean=lean, facets=6)


@model('drip_bell_chestplate', kind='worn', gui=ICON_VIEW)
def bell_chestplate(m):
    """A tube of curved panes bound in frame, a collar of rivets and a crown of frozen splash standing up on each shoulder."""
    m.box(4, 2.6, 5.2, 12, 13, 10.8, glass)
    for y in (4.4, 8, 11.6):
        m.box(3.7, y, 4.9, 12.3, y + 0.9, 11.1, frame)
    m.box(7.6, 2.6, 4.8, 8.4, 13, 5.2, frame)
    m.box(4.4, 12.6, 5, 11.6, 14.4, 11, frame)
    m.box(5.6, 5, 5, 10.4, 7.6, 5.4, lit, glow=True)
    for x0, x1, lean in ((0.4, 4.4, -12), (11.6, 15.6, 12)):
        m.box(x0, 10.6, 4.8, x1, 12.2, 11.2, glass)
        m.box(x0 - 0.2, 12.2, 4.6, x1 + 0.2, 12.8, 11.4, foam)
        for k in range(3):
            xc = (x0 + x1) / 2 + (k - 1) * 1.4
            m.crystal(xc, 12.8, 17.5 + (k == 1) * 2.5, 0.8, foam, tip=0.5, lean=lean * (k - 1) / 2 if k != 1 else 0, facets=6)


icons('drip_bell', pieces=('leggings', 'boots'), main=glass, trim=frame, dark=dusk, accent=foam, lit=lit, legs='full', boots='boots')


@armor('drip_bell')
def bell(s):
    """A dome of clear panes with a huge warped face swimming inside it, a tube of panes bound in frame, and on each shoulder a crown of frozen splash."""
    s.ramp('pane', ['E4FAFF', 'B4E4F6', '7CC0E0', '4C8AB8'], 'PpqQ')
    s.ramp('frame', ['9CB8C8', '6C8CA0', '44607A', '2A4058'], 'FfgG')
    s.ramp('foam', ['FFFFFF', 'E4F4FF', 'BEDCF0'], 'WwX')
    s.ramp('skin', ['E8B89C', 'C8947C', '98685A'], 'SsK')
    s.ramp('dark', ['2A3C50', '0E1824'], 'Dd')
    s.dot('L', 0xFFFFFF)

    h = s.head
    h.shade('pane')
    h.map('f', ['FffffffF', 'fPPPPPpf', 'fPSSSSPf', 'fSDSSDSf', 'fSSssSSf', 'fPSKKSPf', 'fPPPPPpf', 'GgGggGgG'])
    h.map('r', ['FffffffF', 'fPPPPPpf', 'fPPSSPpf', 'fPSSSPPf', 'fPPSSPPf', 'fPPPSPpf', 'fPPPPPpf', 'GgGggGgG'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['FffffffF', 'fPPPPPpf', 'fPpPPpPf', 'fPPPPPPf', 'fPPpPPPf', 'fPPPPPpf', 'fPPPPPpf', 'GgGggGgG'])
    h.map('t', ['FffffffF', 'fPWwPPpf', 'fPWPPpqf', 'fPpPPqqf', 'fPpPqqqf', 'fPpqqqqf', 'fPPPPqpf', 'FffffffF'])
    s.hat.map('f', ['W.WW.W.W', '.W.W.W..', '........', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['.W.W.W..', '..W..W..', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['W.W.WW.W', '.W.W..W.', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['.W.W.W..', 'W.WWW.W.', '.WW.WWW.', 'W.WWW.W.', '.WWWWW..', 'W.W.W.W.', '.W.W.W..', '........'])

    b = s.body
    b.shade('pane')
    b.map('f', ['FffffffF', 'fPpPPpPf', 'fPWwPPpf', 'fPPPPqPf', 'fPPpPPPf', 'FfFfFfFf', 'fPPPPPpf', 'fPqPPPPf', 'fPPPpPqf', 'FfFfFfFf', 'fPPPPPPf', 'GgGggGgG'])
    b.map('b', ['FffffffF', 'fPpPPpPf', 'fPPPPPpf', 'fPPqPPPf', 'fPPPPpPf', 'FfFfFfFf', 'fPpPPPpf', 'fPPPqPPf', 'fPPpPPPf', 'FfFfFfFf', 'fPPPPPPf', 'GgGggGgG'])
    for face in 'rl':
        b.map(face, ['FffG', 'fPpG', 'fPqG', 'fpPG', 'FfFG', 'fPpG', 'fPPG', 'fPqG', 'FfFG', 'fPpG', 'fPPG', 'GgGg'])
    b.map('t', ['FffffffF', 'fPPPPPpf', 'fPPPPPpf', 'FffffffF'])
    a = s.arm
    a.shade('pane')
    for face in 'frbl':
        a.map(face, ['WwXW', 'wWXw', 'WwwX', 'FffG', 'fPpG', 'fPPG', 'FfFG', 'fPqG', 'fPpG', 'FffG', 'fPpG', 'GgGg'])
    a.map('t', ['WwwX', 'WWwX', 'WwwX', 'XwwX'])
    w = s.waist
    w.shade('pane')
    for face in 'fb':
        w.map(face, ['FfFfFfFf', 'fPPPPPPf', 'fPqPPpPf', 'fPPPPPPf', 'FfFfFfFf', 'GgGggGgG'], y=6)
    for face in 'rl':
        w.map(face, ['FfFf', 'fPPf', 'fPpf', 'fPPf', 'FfFf', 'GgGg'], y=6)
    g = s.leg
    g.shade('pane')
    for face in 'frbl':
        g.map(face, ['fPpG', 'FffG', 'fPpG', 'fPPG', 'fPqG', 'FfFG', 'fPpG', 'fPPG', 'fPqG', 'FfFG', 'fPpG', 'GgGg'])
    f = s.foot
    f.shade('pane')
    for face in 'frbl':
        f.map(face, ['FffG', 'fPpG', 'fPPG', 'FfFG', 'gGgG', 'DdDd'], y=6)
    f.map('f', ['FffG', 'fPpG', 'fPPG', 'FfWG', 'gGgG', 'DdDd'], y=6)
    f.map('u', ['DdDd', 'dDdD', 'DdDd', 'dDdD'])


# Who is still out there.

@humanoid('drip_droplet')
def droplet(s):
    """A bead of water that learned to walk: round and clear with one bright dot of light on its shoulder, a pinch of a point on the top of its head and nothing for a face."""
    s.ramp('wet', ['F4FFFF', 'B8E8FA', '7CC4E8', '3F8CC0'], 'WwvV')
    s.ramp('rim', ['FFFFFF', 'D8F0FF'], 'Rr')
    s.cover('wet')
    for part in (s.body, s.arm, s.leg):
        part.shade('wet')
    s.body.rect('f', 5, 2, 6, 4, 'R').rect('f', 1, 6, 7, 7, 'v').vline('f', 6, 7, 11, 'V')
    s.head.shade('wet')
    s.head.rect('f', 2, 2, 3, 3, 'R').hline('f', 6, 2, 6, 'V')
    k = s.kit
    k.at(0, 4.4, 0, 6.4, 1.6, 6.4, 'B8E8FA')
    k.at(0, 5.8, 0, 4.0, 1.4, 4.0, 'B8E8FA')
    k.at(0, 6.8, 0, 1.6, 1.6, 1.6, 'FFFFFF')
    k.at(0, -0.4, 0, 9.4, 1.2, 9.4, '7CC4E8')


@humanoid('drip_glint')
def glint(s):
    """A lens with legs: a round pane of glass for a head with a point of white gold burning in the middle of it, on a body of thin clear sheets."""
    s.ramp('pane', ['E4FAFF', 'B4E4F6', '7CC0E0', '4C8AB8'], 'PpqQ')
    s.ramp('gold', ['FFFBE0', 'FFE9A0', 'D8B050'], 'GgO')
    s.cover('pane')
    s.body.shade('pane', tone=1)
    s.body.rect('f', 2, 2, 6, 3, 'p').rect('f', 2, 8, 6, 9, 'p').vline('f', 4, 0, 12, 'q')
    s.arm.shade('pane', tone=1)
    s.leg.shade('pane', tone=2)
    s.head.shade('pane')
    s.head.rect('f', 3, 3, 5, 5, 'G').rect('f', 2, 2, 6, 6, 'g').rect('f', 3, 3, 5, 5, 'G')
    k = s.kit
    k.at(0, 0, 4.4, 11, 11, 1.4, 'B4E4F6')
    k.at(0, 0, 5.2, 7, 7, 0.8, 'FFE9A0')
    k.at(0, 0, 5.8, 3, 3, 0.8, 'FFFFFF')
    k.at(0, 0, 3.4, 12.4, 12.4, 0.8, '7CC0E0')


@humanoid('drip_undertow')
def undertow(s):
    """The one that pulls from under: a long cloak of dark water that darkens toward the hem and ends in a frill of foam, a deep hood and two pale eyes."""
    s.ramp('sea', ['5C9CC0', '2F6C98', '1A4468', '0E2640'], 'AaBb')
    s.ramp('foam', ['FFFFFF', 'D8F0FF', 'A8D0EC'], 'WwX')
    s.cover('sea')
    s.body.shade('sea')
    s.body.rect('f', 0, 9, 8, 10, 'w').rect('f', 0, 11, 8, 11, 'W').vline('f', 3, 0, 8, 'B').vline('f', 5, 0, 8, 'b')
    s.arm.shade('sea', tone=1)
    s.arm.rect('f', 0, 10, 4, 11, 'W')
    s.leg.shade('sea', tone=2)
    s.leg.rect('f', 0, 10, 4, 11, 'w')
    s.head.shade('sea', tone=3)
    s.head.rect('f', 1, 3, 3, 5, 'B').rect('f', 5, 3, 7, 5, 'B').rect('f', 1, 4, 2, 4, 'W').rect('f', 5, 4, 6, 4, 'W')
    k = s.kit
    k.at(0, 4.4, 0, 9.4, 3.0, 9.4, '1A4468')
    k.at(0, 6.4, -0.6, 7.0, 1.6, 8.0, '2F6C98')
    k.at(0, -9.5, 0, 11.4, 0.8, 7.0, 'D8F0FF')
    k.at(0, -11.0, 0, 12.6, 0.8, 7.6, 'FFFFFF')
    k.at(-5.6, -3.2, 0, 1.2, 7.4, 6.0, '1A4468')
    k.at(5.6, -3.2, 0, 1.2, 7.4, 6.0, '1A4468')


# Where they were: on the skin of one drop, with everything they had put out for it to fall into.

import places_drip  # noqa: E402

places_drip.draw(c)
