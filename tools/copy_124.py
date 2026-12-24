"""Copy 124, The Bottom: Sigma-7 as the copies remember it. One site copied so often that its gatehouse stands a hundred times at a hundred sizes, its corridor
is a canyon and its cables are rivers. Cold grey light with no sun in it, white ceramic and graphite with one lit teal line on everything that was ever meant to run."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('124')
c.world(sky=0xAAB8C0, fog=0xC6D1D6, clouds=0xDCE4E7, cloud_height=300, fog_start=40, fog_end=360, sun_at=56, daylight=0.6, stars=0.0, sunlight=0xE4F2F0, light=0x1E2428,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='electric_spark', chance=0.0006)
c.biome('gate_ranks', grass=0x8D9AA0, water=0x4A6670, sky=0xAEBCC4, fog=0xCAD5DA, particle='white_ash', chance=0.002, temp=0.5)
c.biome('corridor_canyon', grass=0x7C8890, water=0x3E5660, sky=0xA2B0B8, fog=0xB8C5CB, fog_end=300, particle='electric_spark', chance=0.001, temp=0.5)
c.biome('cable_run', grass=0x6E7A82, water=0x44606A, sky=0xA6B4BC, fog=0xBDC9CF, particle='electric_spark', chance=0.003, temp=0.5)
c.biome('gantry_hills', grass=0x9AA6AC, water=0x4E6C76, sky=0xB4C2CA, fog=0xCFDADF, fog_end=420, particle='cloud', chance=0.001, temp=0.4)
c.biome('the_spill', grass=0xA8A090, water=0x5A6E70, sky=0xB0B6B6, fog=0xC8CCC6, particle='ash', chance=0.003, temp=0.6)

c.ground('sigma_slab', 'grid', 0x8C949A, accent=0x6C747A, second=0xA6AEB2)
c.ground('formwork', 'lines', 0xB4B0A4, accent=0x8E8A7E, second=0xC9C6BA)
c.ground('gantry_plate', 'plate', 0x6E7882, accent=0x4A525A, second=0x8E99A4)
c.ground('cable_sheath', 'weave', 0x30363C, accent=0x1C2024, second=0x4A525A)
c.ore('sigmite', 0x8FB4D8, 'vein', 'block', 'ingot', host='sigma_slab')
c.ore('firstmetal', 0xD4AE5A, 'wire', 'curl', 'coil', host='gantry_plate')
c.ore('zero_glass', 0xC4F3F4, 'shard', 'shards', 'gem', host='formwork')
c.ore('origin', 0xFFF6D6, 'star', 'twins', 'star', host='cable_sheath')
c.icon('first_spool', 0xB8BEC4, ['', '', '.....kkkkkkk', '....k1111112k', '...k122222233k', '...kkkkkkkkkkk', '....k3wwwww3k', '....k3wwwww3k', '....k3wwwww4k', '....k3wwwww4k',
                                 '...kkkkkkkkkkk', '...k133333344k', '....k2444445k', '.....kkkkkkk', '.........kkkkkkk'], k=0x20262A, w=0x4A545C)
c.food('shift_roll', 'wrap', 0xD8B888, a=0xF0DDB8, b=0xA8885A, c=0x6E5A3C)
c.food('canteen_tea', 'flask', 0xB8C0C4, a=0xE8EEF0, b=0x8A949A, c=0xC8863A)

white = c.mat('c124_white', 'enamel', 0xECF0F1)
graphite = c.mat('c124_graphite', 'metal', 0x3A4148)
steel = c.mat('c124_steel', 'metal', 0x9AB6D0)
brass = c.mat('c124_brass', 'metal', 0xC8A450)
glassm = c.mat('c124_glass', 'crystal', 0xC4F3F4)
light = c.mat('c124_light', 'energy', 0x9EFFEE)
amber = c.mat('c124_amber', 'energy', 0xFFB03A)
cable = c.mat('c124_cable', 'leather', 0x2A2F34)
concrete = c.mat('c124_concrete', 'rock', 0x9AA0A4)
paper = c.mat('c124_paper', 'cloth', 0xDAD6C6)


@model('cold_start', grip=(8, 1), motion='greatsword')
def cold_start(m):
    """A rail for a blade with the three stage lamps of a start-up on the guard and a clamp every few hands where the blade was bolted to the sword it is copied from."""
    haft(m, -6, 4, 1.7, cable, graphite, [(-5, -3), (0, 2)], cap=graphite)
    m.box(4.2, 4, 7, 11.8, 6, 9, graphite)
    for x in (5.0, 7.4, 9.8):
        m.box(x, 4.6, 6.6, x + 1.2, 5.4, 7.0, amber, glow=True)
    m.ribbon([(8, 6), (8, 14), (8, 22), (8.2, 31)], 3.6, 0.6, 1.3, steel, edge=white, edge_width=0.5)
    m.box(7.5, 7, 7.5, 8.5, 28, 8.5, light, glow=True)
    for y in (11, 16, 21):
        m.box(6.2, y, 7.3, 9.8, y + 0.9, 8.7, graphite)


@model('gatepost_lance', grip=(8, 6), motion='polearm')
def gatepost_lance(m):
    """A shaft ringed in hazard stripes and, at the tip, a gate: two posts and a lintel with the point standing in the doorway."""
    m.box(7, -10, 7, 9, 22, 9, graphite)
    for i, y in enumerate(range(-8, 22, 4)):
        m.box(6.5, y, 6.5, 9.5, y + 1.8, 9.5, amber if i % 2 == 0 else cable)
    m.box(3.4, 22, 6.8, 5.8, 29, 9.2, white)
    m.box(10.2, 22, 6.8, 12.6, 29, 9.2, white)
    m.box(3.0, 29, 6.4, 13.0, 31, 9.6, white)
    m.box(3.4, 22, 6.4, 5.8, 23.6, 9.6, graphite)
    m.box(10.2, 22, 6.4, 12.6, 23.6, 9.6, graphite)
    m.crystal(8, 22, 30, 1.2, steel, tip=0.4)
    m.box(7.6, 26, 7.6, 8.4, 28, 8.4, light, glow=True)


bow('long_cable_bow', graphite, cable, steel, accent=amber, glow=light, length=38, style='long', string='white_wool')


@model('scale_maul', grip=(8, 0), motion='hammer')
def scale_maul(m):
    """One drum drawn three times at three sizes on a post, the small one at the bottom and the big one at the top, each hooped in brass."""
    haft(m, -8, 12, 1.8, cable, graphite, [(-7, -5), (5, 7)], cap=graphite)
    m.cone(8, 12, 14.4, 2.2, 2.2, steel, steps=1, facets=12)
    m.cone(8, 14.4, 17.6, 3.4, 3.4, white, steps=1, facets=12)
    m.cone(8, 17.6, 21.6, 4.8, 4.8, steel, steps=1, facets=12)
    m.cone(8, 21.6, 26.8, 6.2, 6.2, white, steps=1, facets=12)
    for y, r in ((14.0, 2.5), (17.2, 3.7), (21.2, 5.1), (26.4, 6.5)):
        m.cone(8, y, y + 0.9, r, r, brass, steps=1, facets=12)
    m.box(7.2, 26.8, 7.2, 8.8, 28.4, 8.8, light, glow=True)


@model('interlock_rod', grip=(8, 2), motion='staff')
def interlock_rod(m):
    """A padlock on a pole. The shackle is open a hand's width and the keyhole is lit."""
    haft(m, -10, 18, 1.4, cable, graphite, [(-9, -7), (4, 6)], cap=graphite)
    m.box(4.8, 18, 6.6, 11.2, 25, 9.4, brass)
    m.box(4.4, 24.4, 6.2, 11.6, 25.6, 9.8, white)
    m.box(7.4, 20.2, 6.2, 8.6, 22.4, 6.6, light, glow=True)
    m.box(7.6, 19.4, 6.2, 8.4, 20.2, 6.6, light, glow=True)
    m.box(5.4, 25.6, 7.2, 6.8, 31, 8.8, steel)
    m.box(9.2, 25.6, 7.2, 10.6, 28.4, 8.8, steel)
    m.box(5.4, 30, 7.2, 10.0, 31.4, 8.8, steel)


pickaxe('pilot_pick', steel, cable, graphite, accent=amber, length=22, style='straight')
toolaxe('gantry_axe', steel, cable, graphite, accent=white, length=22, style='broad')
shovel('pour_spade', concrete, cable, graphite, length=24, style='square')
hoe('verge_hoe', steel, cable, graphite, length=24, style='scythe')
fishing_rod('umbilical_rod', cable, graphite, brass, accent=light, length=36, style='reel')

charm('site_badge', white, graphite, accent=amber, style='tag')
vial('spare_fuse', glassm, brass, accent=graphite, glow=light, style='tall')


@model('lamp_test', kind='block')
def lamp_test(m):
    m.box(2.6, 1, 5, 13.4, 3.4, 11, graphite)
    m.box(2.2, 3.4, 4.6, 13.8, 4.2, 11.4, white)
    for i, x in enumerate((3.4, 5.8, 8.2, 10.6)):
        m.box(x, 4.2, 6.2, x + 1.6, 5.6, 9.8, amber if i != 2 else light, glow=True)
    m.box(3, 1.4, 4.6, 5, 2.4, 5.0, light, glow=True)
    m.box(11, 1.4, 4.6, 13, 2.4, 5.0, light, glow=True)


@model('as_specified_helmet', kind='worn', gui=ICON_VIEW)
def as_specified_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 12.8, 15.2, white)
    m.box(1.4, 12.8, 2.0, 14.6, 13.8, 14.0, white)
    m.box(7.0, 13.8, 1.2, 9.0, 15.2, 14.8, graphite)
    m.box(7.2, 15.2, 8.0, 8.8, 17.6, 14.8, graphite)
    m.box(7.6, 14.2, 2.0, 8.4, 15.0, 7.0, light, glow=True)
    # The visor is one dark band with a lit slit across it.
    m.box(1.8, 6.0, 0.4, 14.2, 9.6, 1.0, graphite)
    m.box(2.6, 7.4, 0.2, 13.4, 8.4, 0.6, light, glow=True)
    # The jaw: a plate with four vents.
    m.box(3.2, 3.2, 0.4, 12.8, 5.8, 1.0, graphite)
    for x in (4.4, 6.6, 8.8, 11.0):
        m.box(x, 3.6, 0.2, x + 1.2, 5.4, 0.6, white)
    for x in (0.2, 14.8):
        m.box(x, 4.0, 4.6, x + 1.0, 9.6, 11.4, graphite)
        m.box(x + (-0.2 if x < 1 else 0.6), 6.0, 7.0, x + (0.4 if x < 1 else 1.2), 7.4, 9.0, amber, glow=True)
    m.box(5.8, 4.6, 15.2, 10.2, 11.6, 16.8, graphite)
    m.box(7.2, 6.0, 16.8, 8.8, 10.4, 17.4, light, glow=True)


@model('as_specified_chestplate', kind='worn', gui=ICON_VIEW)
def as_specified_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, white)
    m.box(3.6, 2.4, 5.0, 12.4, 4.0, 11.0, graphite)
    m.box(4.4, 6.4, 4.4, 11.6, 12.8, 5.6, white)
    m.box(4.8, 10.2, 4.1, 7.0, 12.2, 4.5, graphite)
    m.box(9.0, 10.2, 4.1, 11.2, 12.2, 4.5, graphite)
    m.box(6.8, 7.0, 4.0, 9.2, 10.0, 4.5, graphite)
    m.box(7.3, 7.6, 3.6, 8.7, 9.4, 4.1, light, glow=True)
    m.box(4.6, 4.2, 4.6, 11.4, 5.2, 5.4, white)
    for x0, x1 in ((0.2, 4.2), (11.8, 15.8)):
        m.box(x0, 9.4, 4.4, x1, 13.4, 11.6, white)
        m.box(x0 - 0.2, 13.4, 5.0, x1 + 0.2, 14.6, 11.0, graphite)
        m.box(x0 + 0.4, 10.6, 4.0, x1 - 0.4, 11.4, 4.5, amber, glow=True)
        m.box(x0 + 0.4, 9.4, 4.4, x1 - 0.4, 9.9, 11.6, graphite)
    m.box(6.2, 4.6, 10.6, 9.8, 12.0, 12.2, graphite)
    m.box(7.2, 5.6, 12.2, 8.8, 11.0, 12.8, light, glow=True)


@model('as_specified_leggings', kind='worn', gui=ICON_VIEW)
def as_specified_leggings(m):
    m.box(3.2, 11, 5.4, 12.8, 14, 10.6, graphite)
    m.box(7, 11.4, 5, 9, 13.4, 5.4, light, glow=True)
    for cx in (5.4, 10.6):
        m.box(cx - 2.5, 4.4, 5.0, cx + 2.5, 11.0, 11.0, white)
        m.box(cx - 2.7, 7.0, 4.6, cx + 2.7, 8.4, 11.4, graphite)
        m.box(cx - 2.3, 1.2, 5.2, cx + 2.3, 4.4, 10.8, white)
        m.box(cx - 0.4, 8.6, 4.6, cx + 0.4, 10.8, 5.0, light, glow=True)
        m.box(cx - 2.2, 4.0, 4.8, cx + 2.2, 4.8, 11.2, graphite)


@model('as_specified_boots', kind='worn', gui=ICON_VIEW)
def as_specified_boots(m):
    for cx in (4.6, 11.4):
        m.box(cx - 2.6, 0.6, 2.0, cx + 2.6, 2.2, 12.3, graphite)
        m.box(cx - 2.3, 2.2, 3.0, cx + 2.3, 6.0, 11.4, white)
        m.box(cx - 2.2, 6.0, 5.4, cx + 2.2, 13.4, 11.0, white)
        m.box(cx - 2.4, 9.4, 5.2, cx + 2.4, 10.4, 11.2, graphite)
        m.box(cx - 0.4, 2.4, 2.8, cx + 0.4, 5.2, 3.2, light, glow=True)


@armor('as_specified')
def as_specified(s):
    """A full closed helm in white with a dark visor and one lit slit, a crest like a fin along the crown, a white cuirass with a teal cell in it and an amber stripe on each
    shoulder, and behind it all one great hoop hung off the back like a tunnel ring."""
    s.ramp('white', ['FFFFFF', 'E9EEEF', 'C4CDD1', '8E9BA3'], 'WwxX')
    s.ramp('graphite', ['59626B', '3D454D', '282D33', '15181C'], 'GgjJ')
    s.ramp('teal', ['EDFFFC', '8DF3E3', '35B8A6'], 'Ttu')
    s.ramp('amber', ['FFD27A', 'F09A22', 'A85F0C'], 'Aab')

    h = s.head
    h.shade('white')
    h.map('f', ['wWWWWWWw', 'WWWWWWWx', 'WWWWWWWx', 'GgggggGG', 'GTttttTG', 'WWGgGGWW', 'WxGWWGxW', 'xXxGGxXx'])
    h.map('r', ['wWWWWWWx', 'WWWWWWWx', 'WWWWWWxx', 'GgjWWWxx', 'GGgWWWxx', 'WAaWWWxx', 'WWWWWWxx', 'xXxXXxXx'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['wWWWWWWx', 'WWWWWWWx', 'WWGGGGWx', 'WWGTtGWx', 'WWGTtGWx', 'WWGGGGWx', 'WWWWWWWx', 'xXxXXxXx'])
    h.map('t', ['wwwwwwww', 'WWWGGWWW', 'WWWGGWWW', 'WWWGGWWW', 'WWWGGWWW', 'WWWGGWWW', 'WWWGGWWW', 'xxxGGxxx'])
    for face in 'frbl':
        s.hat.map(face, ['........', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '...GG...', '...GG...', '...GG...', '...GG...', '...GG...', '...GG...', '........'])
    s.hat.map('r', ['........', '...gg...', '..GGGG..', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['........', '...GG...', '..GGGG..', '........', '........', '........', '........', '........'])

    b = s.body
    b.shade('white')
    b.map('f', ['wWWWWWWx', 'WGGWWGGx', 'WGgWWgGx', 'WWWTtWWx', 'WWTTttWx', 'WWWTtWWx', 'GGGGGGGG', 'WWWWWWWx', 'WWWWWWWx', 'GgGTtGgG', 'WWWWWWWx', 'xXxXXxXx'])
    b.map('b', ['wWWWWWWx', 'WWWWWWWx', 'WWGGGGWx', 'WWGTtGWx', 'WWGTtGWx', 'WWGGGGWx', 'GGGGGGGG', 'WWWWWWWx', 'WWWWWWWx', 'GgGGGGgG', 'WWWWWWWx', 'xXxXXxXx'])
    for face in 'rl':
        b.map(face, ['wWWx', 'WWWx', 'WGGx', 'WWWx', 'WWWx', 'WWWx', 'GGGG', 'WWWx', 'WWWx', 'GgGG', 'WWWx', 'xXXx'])
    b.map('t', ['wWWWWWWx', 'WWWWWWWx', 'WWWWWWWx', 'xXxXXxXx'])
    a = s.arm
    a.shade('white')
    for face in 'frbl':
        a.map(face, ['GggG', 'AaaA', 'WWWx', 'WWWx', 'TttT', 'WWWx', 'WWWx', 'GggG', 'WWWx', 'WWWx', 'GggG', 'xXXx'])
    a.map('t', ['GggG', 'GWWG', 'GWWG', 'xXXx'])
    w = s.waist
    w.shade('white')
    for face in 'fb':
        w.map(face, ['GGGGGGGG', 'WWWTtWWx', 'WWWWWWWx', 'GGGGGGGG', 'WWWWWWxx', 'xXxXXxXx'], y=6)
    w.map('r', ['GGGG', 'WWWx', 'WWWx', 'GGGG', 'WWWx', 'xXXx'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('white')
    for face in 'frbl':
        g.map(face, ['GggG', 'WWWx', 'WTtx', 'WWWx', 'GGGG', 'WWWx', 'WTtx', 'WWWx', 'GggG', 'WWWx', 'WWWx', 'xXXx'])
    f = s.foot
    f.shade('white')
    for face in 'frbl':
        f.map(face, ['GggG', 'WWWx', 'GGGG', 'WWWx', 'WWWx', 'xXXx'], y=6)
    f.map('f', ['GggG', 'WTtx', 'GGGG', 'WWWx', 'WWWx', 'xXXx'], y=6)
    f.map('u', ['jJJj', 'jggj', 'jggj', 'jJJj'])

    # The hoop. Each half is a ring of white with graphite clamps and a lit seam on its outer edge.
    rows = []
    for y in range(20):
        dy = y - 9.5
        outer = int(round(math.sqrt(max(0.0, 100 - dy * dy))))
        inner = max(0, outer - 3)
        rows.append(''.join('#' if inner <= x < outer else '.' for x in range(10)))
    copykit.armor_tool.WING_SHAPES['ring'] = rows
    wings(s, 'white', 'ring', lining='graphite', edge='graphite')
    k = s.wing
    for y, row in enumerate(rows):
        run = [x for x, ch in enumerate(row) if ch == '#']
        if not run:
            continue
        k.put('b', run[-1], y, 'A' if y in (2, 17) else 'T')
        k.put('b', run[0], y, 'x')
        if y % 5 == 2:
            for x in run[1:-1]:
                k.put('b', x, y, 'G')


# Who is still out there.

@humanoid('bottom_porter')
def porter(s):
    """A gate porter in a long grey coat with a white cap and a board on a strap, standing a little too straight."""
    s.ramp('coat', ['9AA4AA', '7A858C', '566067', '363E44'], 'CcdD')
    s.ramp('white', ['FFFFFF', 'E4EAEC', 'AEB8BC'], 'SsZ')
    s.ramp('skin', ['E0C8B8', 'BCA090', '927A6C'], 'Hhj')
    s.ramp('hazard', ['FFD84A', 'D9A21A'], 'Yy')
    s.cover('coat')
    s.body.rect('f', 0, 5, 8, 6, 'Y')
    for x in (0, 2, 4, 6):
        s.body.rect('f', x, 7, x + 1, 7, 'D')
    s.body.rect('f', 3, 0, 4, 11, 'd')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 2, 4, 'D').rect('f', 5, 3, 6, 4, 'D').hline('f', 6, 2, 5, 'j')
    k = s.kit
    k.at(0, 4.6, 0, 9.6, 2.4, 9.6, 'E4EAEC')
    k.at(0, 4.0, 5.0, 9.6, 0.8, 2.6, '9AA4AA')
    k.at(0, 3.6, 0, 9.8, 0.8, 9.8, 'D9A21A')
    k.at(-4.2, 1.0, 4.6, 2.8, 3.6, 0.8, 'E4EAEC')
    k.at(-4.2, 2.4, 4.9, 2.0, 0.5, 0.4, '363E44')


@humanoid('bottom_cable_hand')
def cable_hand(s):
    """A rigger with a hard hat and a coil of black cable over one shoulder as thick as his arm, orange at the ends."""
    s.ramp('suit', ['6E7A82', '525C63', '38424A', '242B31'], 'FfgG')
    s.ramp('orange', ['FFB04A', 'E0821E', 'A8560C'], 'OoP')
    s.ramp('cable', ['4A545C', '2A3036', '15191C'], 'LlM')
    s.ramp('skin', ['E4CBB8', 'BFA38F', '94796A'], 'Hhj')
    s.cover('suit')
    s.body.rect('f', 0, 9, 8, 9, 'O')
    s.body.vline('f', 1, 0, 11, 'g')
    s.body.vline('f', 6, 0, 11, 'g')
    s.arm.shade('suit', tone=1)
    s.arm.rect('f', 0, 10, 3, 11, 'H')
    s.leg.shade('suit', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 2, 4, 'G').rect('f', 5, 3, 6, 4, 'G').hline('f', 6, 2, 5, 'j')
    k = s.kit
    k.at(0, 4.4, 0, 9.4, 2.8, 9.4, 'FFB04A')
    k.at(0, 3.6, 0, 9.8, 0.8, 9.8, 'E0821E')
    k.at(0, 6.0, 0, 1.4, 1.0, 5.0, 'A8560C')
    for i in range(5):
        k.at(-5.4, 0.6 - i * 1.6, 0.4, 2.2, 1.6, 6.4 - (i % 2) * 0.6, '2A3036' if i % 2 == 0 else '4A545C')
    k.at(-5.4, 3.0, 0.4, 2.4, 1.0, 3.0, 'E0821E')


@humanoid('bottom_inspector')
def inspector(s):
    """The one who walks the line: a tall white coat to the ankle, a closed visor and a lamp on a pole held out in front, so everything you stand in is lit."""
    s.ramp('coat', ['F4F7F8', 'D4DCDF', 'A4AFB4', '6C787E'], 'WwxX')
    s.ramp('dark', ['3C444A', '24292E', '121518'], 'GgJ')
    s.ramp('teal', ['EDFFFC', '8DF3E3', '35B8A6'], 'Ttu')
    s.cover('coat')
    s.body.rect('f', 0, 0, 8, 0, 'G')
    s.body.vline('f', 3, 1, 11, 'g')
    s.body.rect('f', 5, 3, 6, 4, 'T')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.rect(face, 0, 10, 3, 10, 'G')
    s.leg.shade('coat', tone=2)
    s.head.shade('coat')
    s.head.rect('f', 0, 3, 7, 5, 'G').hline('f', 4, 1, 6, 'T')
    k = s.kit
    k.at(0, 5.0, 0, 9.0, 2.0, 9.0, 'F4F7F8')
    k.at(0, 1.0, 5.4, 8.6, 5.0, 1.2, '24292E')
    k.at(5.6, -1.0, 7.0, 0.8, 10.0, 0.8, '3C444A')
    k.at(5.6, 4.6, 7.0, 3.4, 3.0, 3.4, '8DF3E3')
    k.at(5.6, 4.6, 7.0, 2.0, 1.8, 2.0, 'EDFFFC')


# The ones that are drawn anew. places_bottom.py has them.

import places_bottom  # noqa: E402

places_bottom.draw(c)
