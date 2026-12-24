"""Copy 40, Bonewood: a forest grown from something too big to see whole. Old ivory, grey bark, pale moss and the amber of marrow, under a
low sun that does not move and a sky the colour of the inside of a rib."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('40')
c.world(sky=0xB9B7A4, fog=0xD2CEB8, clouds=0xEDE9D6, cloud_height=280, fog_start=14, fog_end=210, sun_at=72, daylight=0.66, stars=0.0, sunlight=0xE6D8A8, light=0x2C2B22,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='white_ash', chance=0.003)
c.biome('ribwood', grass=0x8E9C78, foliage=0xA9B296, water=0x8A8E6C, sky=0xBDBBA6, fog=0xD0CDB6, fog_end=190, particle='spore_blossom_air', chance=0.003, temp=0.6)
c.biome('spine_ridge', grass=0xA0A284, foliage=0xB4B496, water=0x8E8264, sky=0xC2BDA6, fog=0xD6D0B8, fog_end=260, particle='white_ash', chance=0.004, temp=0.5)
c.biome('marrow_fen', grass=0xA6A260, foliage=0xB6AE6A, water=0xD9A030, sky=0xCDBE96, fog=0xDACB9E, fog_end=150, particle='spore_blossom_air', chance=0.006, temp=0.8)
c.biome('knuckle_joint', grass=0xB8CCC4, foliage=0xC6D8D0, water=0x9CCAD0, sky=0xC4CCC4, fog=0xDCE4DC, fog_end=240, particle='cloud', chance=0.003, temp=0.4)

c.ground('old_bone', 'strata', 0xD4CAB0, accent=0xA89C80, second=0xEFE8D4)
c.ground('bone_bark', 'bark', 0x8A7C62, accent=0x5A5040, second=0xA7AE86)
c.ground('cancellous', 'crackle', 0xD8A84C, accent=0x9C6A28, second=0xF4D888)
c.ground('cartilage', 'ice', 0xBCD4D6, accent=0x86A6AC, second=0xE4F0F0)
c.ore('ossite', 0xFFFFFF, 'clump', 'crust', 'plate', host='bone_bark')
c.ore('ivorine', 0xF4D878, 'bar', 'twins', 'rod', host='cartilage')
c.ore('cartilage_opal', 0xA8EDE0, 'eye', 'shards', 'gem', host='cancellous')
c.icon('keystone_rib', 0xE4DABE, ['', '.....222222', '...2211111122', '..2111g222233', '.211122..3334', '.21122....344', '.2112g.....34', '.2123', '.2123g', '.2123', '.2123g', '..2234', '..2234', '..2334', '...334', '....44'],
       g=0x8E9C76)
c.food('marrow_jelly', 'jar', 0xD9A030, a=0xF4D07A, b=0xA06A20, c=0xEFE6CC)
c.food('lichen_cracker', 'tablet', 0xB4B294, a=0xCDCDB0, b=0x6E7C58, c=0x8A8A6E)

bone = c.mat('c40_bone', 'clay', 0xDDD3B8)
horn = c.mat('c40_horn', 'rock', 0xA8987A)
bark = c.mat('c40_bark', 'wood', 0x7A6C54)
mossm = c.mat('c40_moss', 'cloth', 0x8E9A78)
amber = c.mat('c40_amber', 'crystal', 0xDA9E2E)
cartm = c.mat('c40_cart', 'ice', 0xBCD6D6)
cord = c.mat('c40_cord', 'leather', 0x8A7A5C)


def along(points, y):
    """x of a curve through (x, y) points at a height."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if y0 <= y <= y1:
            return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return points[-1][0]


@model('heartwood_saber', grip=(8, 1), motion='greatsword')
def heartwood_saber(m):
    """A blade cut along a rib, so it curves the way a rib does, with the rings of the wood standing across it like the rungs of a ladder."""
    haft(m, -6, 4, 1.8, bark, cord, [(-5, -3), (0, 2)], cap=horn)
    m.box(5.2, 4, 7, 10.8, 5.4, 9, horn)
    for side in (-1, 1):
        m.beam((8 + side * 2.6, 4.7, 8), (8 + side * 4.6, 8.6, 8), 1.0, 1.6, horn)
        m.beam((8 + side * 4.6, 8.6, 8), (8 + side * 4.2, 10.6, 8), 0.7, 1.2, horn)
    pts = [(8, 5.4), (8.2, 11), (9.0, 18), (10.2, 25), (11.8, 30)]
    m.ribbon(pts, 3.6, 0.5, 1.4, bone, edge=amber, edge_width=0.45)
    for i in range(8):
        y = 8 + i * 3.0
        x = along(pts, y)
        w = 1.8 - i * 0.18
        m.box(x - w, y, 7.2, x + w, y + 0.7, 8.8, bark)
    m.box(7.6, 5.6, 7.6, 8.4, 11, 8.4, amber, glow=True)


@model('notch_axe', grip=(8, 0), motion='axe')
def notch_axe(m):
    """A haft of bark and a head that is one long rib bent into a crescent, with three notches already cut out of the back of it."""
    haft(m, -8, 20, 1.9, bark, cord, [(-7, -4), (5, 8)], cap=horn, bands=(15, 18), band=horn)
    m.arc(11.5, 20, 7.5, 150, 215, 3.0, 1.6, bone, taper=0.6)
    m.box(6.6, 16, 6.8, 9.4, 23.4, 9.2, bone)
    m.box(9.2, 17, 7.1, 10.4, 22.4, 8.9, horn)
    for y in (17.6, 19.6, 21.6):
        m.box(5.2, y, 7, 6.8, y + 0.9, 9, bark)
    m.beam((5.4, 18.6, 8), (2.4, 20.6, 8), 1.1, 1.4, amber)
    m.box(6.8, 19.4, 7.8, 8.6, 20.2, 8.2, amber, glow=True)


@model('marrow_needle', grip=(8, 1), motion='dagger')
def marrow_needle(m):
    """A hollow spike of bone with a little amber still in it, a loop of tendon for a grip and a cap you press with your thumb."""
    haft(m, -3, 5, 1.6, horn, cord, [(-2, 0), (2.4, 4.2)], cap=bone)
    m.box(6.2, 4.6, 7.2, 9.8, 5.8, 8.8, horn)
    m.cone(8, 5.8, 22, 1.5, 0.3, bone, steps=6, facets=8)
    m.box(7.6, 6.4, 7.6, 8.4, 15, 8.4, amber, glow=True)
    m.rbox(8, 2.2, 8, 0.7, 2.4, 0.7, amber, axis='z', angle=0)
    m.chain([(5.4, 0), (4.6, -1.6), (6, -3), (8, -2.6)], cord, link=1.6, thick=0.5)


bow('tine_bow', horn, bark, cord, accent=bone, glow=amber, length=38, style='recurve', string='white_wool')


@model('sapling_rod', grip=(8, 2), motion='staff')
def sapling_rod(m):
    """A staff with a pale shoot growing out of a clay cap at the top. It has put out two leaves that are really tines."""
    haft(m, -10, 16, 1.5, bark, cord, [(-9, -7), (5, 7)], cap=horn)
    m.cone(8, 14, 20, 3.2, 2.0, horn, steps=4, facets=8)
    m.path([(8, 19), (7.4, 23), (8.4, 27), (8, 31)], 1.2, 0.5, bone)
    m.beam((7.6, 23, 8), (3.8, 27, 8), 0.9, 0.9, bone)
    m.beam((8.2, 27, 8), (12.2, 31, 8), 0.9, 0.9, bone)
    m.crystal(8, 17.2, 20, 1.3, amber, tip=0.3, glow=True)
    m.box(3.2, 26.4, 7.6, 4.4, 27.8, 8.4, mossm)
    m.box(11.6, 30.4, 7.6, 12.8, 31.8, 8.4, mossm)


pickaxe('knocking_pick', bone, 'wood_birch', horn, accent=amber, length=22, style='curved')
toolaxe('ringsplitter', bone, 'wood_birch', horn, accent=amber, length=22, style='felling')
shovel('marrow_scoop', amber, 'wood_birch', horn, length=24, style='scoop')
hoe('lichen_scraper', bone, 'wood_birch', horn, length=24, style='hoe')
fishing_rod('sinew_rod', 'wood_birch', bone, horn, accent=amber, length=36, style='plain')

charm('knucklebone', bone, cord, accent=horn, style='tooth')
charm('sapwood_locket', amber, cord, accent=bark, style='disc')


@model('ring_plug', kind='block')
def ring_plug(m):
    m.cone(8, 1, 14, 2.8, 2.8, bone, steps=8, facets=10)
    for y in (3, 5.4, 7.8, 10.2, 12.6):
        m.cone(8, y, y + 0.8, 3.1, 3.1, bark, steps=1, facets=10)
    m.box(7.2, 14, 7.2, 8.8, 14.8, 8.8, horn)
    m.box(7.4, 1, 7.4, 8.6, 14, 8.6, amber, glow=True)
    m.box(4, 0, 5, 12, 1, 11, cord)


def antler(m, side, base, top=16.5, tint=None):
    """A branch of horn rising from a base point, forking twice, with a little moss where it forks."""
    tint = tint or horn
    bx, by = base
    m.beam((bx, by, 8), (bx + side * 2.4, by + 4.4, 8), 1.7, 1.7, tint)
    m.beam((bx + side * 2.4, by + 4.4, 8), (bx + side * 4.6, by + 8.4, 8), 1.3, 1.3, tint)
    m.beam((bx + side * 4.6, by + 8.4, 8), (bx + side * 4.0, by + 12, 8), 0.9, 0.9, tint)
    m.beam((bx + side * 2.4, by + 4.4, 8), (bx - side * 0.2, by + 8.2, 8), 1.0, 1.0, tint)
    m.beam((bx + side * 3.6, by + 6.6, 8), (bx + side * 7.2, by + 7.4, 8), 0.9, 0.9, tint)
    m.beam((bx + side * 4.6, by + 8.4, 8), (bx + side * 6.6, by + 11.4, 8), 0.8, 0.8, tint)
    m.box(bx + side * 2.0 - 0.8, by + 3.8, 7.2, bx + side * 2.0 + 0.8, by + 5, 8.8, mossm)


@model('boughcage_helmet', kind='worn', gui=ICON_VIEW)
def boughcage_helmet(m):
    m.box(1.0, 2.6, 1.0, 15.0, 11.6, 15.0, bone)
    m.box(0.6, 8.4, 0.5, 15.4, 9.8, 15.4, bark)
    m.box(1.4, 11.4, 1.4, 14.6, 12.2, 14.6, horn)
    # The face of a skull that has had a long time to forget the rest of itself: two sockets, a slit between them and a row of teeth.
    for x in (3.0, 9.6):
        m.box(x, 5.0, 0.2, x + 3.4, 8.4, 1.2, cord)
        m.box(x + 0.6, 5.6, 0.0, x + 2.8, 7.6, 0.4, amber, glow=True)
    m.box(7.2, 3.8, 0.4, 8.8, 7.4, 1.2, horn)
    for x in range(3, 13, 2):
        m.box(x, 2.6, 0.4, x + 1.2, 4.0, 1.2, bone)
    m.box(1.0, 2.6, 1.0, 2.0, 7, 15, horn)
    m.box(14.0, 2.6, 1.0, 15.0, 7, 15, horn)
    antler(m, -1, (3.4, 11.8))
    antler(m, 1, (12.6, 11.8))
    m.box(6.4, 11.8, 5, 9.6, 13.4, 11, mossm)


@model('boughcage_chestplate', kind='worn', gui=ICON_VIEW)
def boughcage_chestplate(m):
    m.box(4.2, 2.6, 5.6, 11.8, 13, 10.4, cord)
    m.box(3.8, 2.4, 5.4, 12.2, 3.8, 10.6, bark)
    # The ribs are on the outside. Each is a hoop of bone that stands off the body and meets its pair at the sternum in front and the spine behind.
    for i in range(6):
        y = 4.0 + i * 1.5
        reach = 3.2 + 0.5 * math.sin((i + 0.6) / 6 * math.pi) * 3.4
        for side in (-1, 1):
            m.beam((8 + side * 0.9, y, 4.4), (8 + side * (reach + 1.4), y + 0.3, 5.0), 1.0, 1.1, bone)
            m.beam((8 + side * (reach + 1.4), y + 0.3, 5.0), (8 + side * (reach + 1.2), y + 0.3, 8.0), 1.0, 1.1, bone)
            m.beam((8 + side * (reach + 1.2), y + 0.3, 8.0), (8 + side * 1.0, y, 11.4), 1.0, 1.1, bone)
    m.box(7.2, 3.4, 3.6, 8.8, 13.2, 4.6, horn)
    m.box(7.2, 3.4, 11.4, 8.8, 13.2, 12.4, horn)
    m.box(7.3, 7.4, 3.2, 8.7, 9.0, 4.0, amber, glow=True)
    # Horn grows up out of both shoulders and forks over the head.
    for side, x0, x1 in ((-1, 0.2, 4.0), (1, 12.0, 15.8)):
        m.box(x0, 9.4, 4.8, x1, 10.8, 11.2, bark)
        m.box(x0 + 0.4, 10.8, 5.4, x1 - 0.4, 11.6, 10.6, mossm)
        antler(m, side, ((x0 + x1) / 2, 11.4))


@model('boughcage_leggings', kind='worn', gui=ICON_VIEW)
def boughcage_leggings(m):
    m.box(3.2, 11, 5.4, 12.8, 14, 10.6, bark)
    m.box(7, 11.6, 5, 9, 13.8, 5.5, horn)
    for cx in (5.4, 10.6):
        m.box(cx - 2.3, 0.6, 5.4, cx + 2.3, 10.8, 10.6, cord)
        # A kneecap with a ridge across it and two bones laid down the shin.
        m.box(cx - 2.3, 3.6, 4.2, cx + 2.3, 8.4, 5.6, bone)
        m.box(cx - 1.4, 4.4, 3.8, cx + 1.4, 7.4, 4.4, horn)
        m.box(cx - 2.6, 6.2, 4.2, cx + 2.6, 6.9, 5.2, horn)
        m.box(cx - 1.6, 0.8, 4.6, cx - 0.6, 4.2, 5.4, bone)
        m.box(cx + 0.6, 0.8, 4.6, cx + 1.6, 4.2, 5.4, bone)
        m.box(cx - 0.3, 9, 4.4, cx + 0.3, 11, 5.2, amber, glow=True)
        m.box(cx - 2.4, 8.6, 5.2, cx + 2.4, 9.6, 10.8, mossm)


@model('boughcage_boots', kind='worn', gui=ICON_VIEW)
def boughcage_boots(m):
    for cx in (4.6, 11.4):
        m.box(cx - 2.6, 0.6, 3.2, cx + 2.6, 1.8, 12.3, bone)
        m.box(cx - 2.2, 1.8, 5.4, cx + 2.2, 8.2, 11.2, bark)
        # Three toes spread like a hoof's, each a point of horn.
        for dx in (-1.8, 0, 1.8):
            m.beam((cx + dx * 0.6, 1.2, 4.4), (cx + dx * 1.2, 1.2, 0.4), 1.5, 1.2, horn)
        m.box(cx - 2.4, 8.2, 5.0, cx + 2.4, 9.4, 11.6, horn)
        m.box(cx - 0.4, 2.4, 2.8, cx + 0.4, 3.4, 3.2, amber, glow=True)


# Horn branches worn down the back: a trunk along the hinge and boughs that fork out to the side and down.
def _antler_shape():
    grid = [['.'] * 10 for _ in range(20)]

    def mark(x, y):
        if 0 <= x < 10 and 0 <= y < 20:
            grid[y][x] = '#'

    def line(a, b, thick=1):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 2
        for i in range(n + 1):
            x = a[0] + (b[0] - a[0]) * i / max(1, n)
            y = a[1] + (b[1] - a[1]) * i / max(1, n)
            for t in range(thick):
                mark(round(x), round(y) + t)

    for y in range(20):
        mark(0, y)
        mark(1, y) if y < 17 else None
    line((1, 1), (9, 4), 2)
    line((1, 7), (9, 10), 2)
    line((1, 13), (8, 17), 2)
    for a, b in (((4, 2), (6, 0)), ((7, 3), (9, 0)), ((4, 8), (5, 5)), ((8, 9), (9, 6)), ((4, 14), (5, 11)), ((7, 16), (9, 13)), ((2, 18), (4, 19))):
        line(a, b)
    return [''.join(row) for row in grid]


copykit.armor_tool.WING_SHAPES['antler'] = _antler_shape()


@armor('boughcage')
def boughcage(s):
    """A bone helm with sockets that glow a little and horn growing out of the temples. A ribcage on the outside of the chest, hoops standing
    off the body over a dark lining, with a second set of horn branching down the back like a cloak of bare boughs."""
    s.ramp('bone', ['F4EEDC', 'DDD2B6', 'B3A586', '7A6E54'], 'RrsS')
    s.ramp('bark', ['A09478', '7E7258', '5C523E', '3A3226'], 'BbcC')
    s.ramp('moss', ['B5BC9A', '8E9A76', '667253', '434D38'], 'MmnN')
    s.ramp('amber', ['F4D488', 'D9A030', 'A06A18'], 'AaY')
    s.dot('L', 0xFFE8A8)
    s.dot('K', 0x1E1A12)

    h = s.head
    h.shade('bone')
    h.map('f', ['BbBBBBbc', 'RRRRRRRs', 'RrRRRRrs', 'RKKRRKKs', 'RKLRRLKs', 'RRRKKRRs', 'RrRRRRrs', 'RsRsRsRs'])
    h.map('r', ['BbBBBBbc', 'RRRRRRRs', 'RrRRRRrs', 'RRRrRRrs', 'RRRRrRrs', 'RRsRRRss', 'RsRRRsss', 'sSsSSsSs'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['BbBBBBbc', 'RRRRRRRs', 'RrRRRRrs', 'RRRrRRrs', 'RRrRRRss', 'RRRRrRss', 'RsRRRsss', 'sSsSSsSs'])
    h.map('t', ['bBbBBbBc', 'BbBbbBbc', 'RRRRRRrs', 'RRrRRRRs', 'RRRRRrRs', 'RrRRRRRs', 'RRRRRRrs', 'sSsSSsSs'])
    for face in 'frbl':
        s.hat.map(face, ['..Mm..Mn', '.......m', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '..Mm....', '.MmMn...', '..mM.Mm.', '.....mMn', '..Mn..m.', '.mMm....', '........'])

    b = s.body
    b.shade('bark')
    b.map('f', ['BbBBBBbc'] + ['cCcCCcCC'] * 10 + ['BbBBBBbc'])
    # Hoops: each rib arcs out from the sternum, drops at the side and ends in a point. They are laid on the dark lining so the gaps are black.
    for k in range(5):
        y = 1 + k * 2
        b.hline('f', y, 0, 7, 'R')
        b.hline('f', y + 1, 0, 7, 's')
        b.put('f', 0, y + 1, 'c')
        b.put('f', 7, y + 1, 'c')
    b.vline('f', 3, 0, 11, 'R')
    b.vline('f', 4, 0, 11, 'r')
    b.rect('f', 3, 5, 4, 6, 'A')
    b.put('f', 3, 5, 'L')
    b.map('b', ['RrRRRRrS'] + ['CcCcCcCc', 'CRrRRrRC', 'CcCRRcCc', 'CRrRRrRC', 'CcCRRcCc', 'CRrRRrRC', 'CcCRRcCc', 'CRrRRrRC', 'CcCRRcCc', 'CRrRRrRC'] + ['RrRRRRrS'])
    for face in 'rl':
        b.map(face, ['RrrS'] + ['BbbC', 'RrsS', 'BbbC', 'RrsS', 'BbbC', 'RrsS', 'BbbC', 'RrsS', 'BbbC', 'RrsS'] + ['RrrS'])
    b.map('t', ['RrRRRRrS', 'BBBBBBBb', 'BbBBBBBb', 'cCcCCcCC'])
    a = s.arm
    a.shade('bark')
    for face in 'frbl':
        a.map(face, ['MmnN', 'BbbC', 'RrsS', 'BbbC', 'BbbC', 'RrsS', 'BbbC', 'BbbC', 'RrsS', 'BbbC', 'RrrS', 'cCcC'])
    a.map('t', ['MmnN', 'MmnN', 'RRrS', 'cCCc'])
    w = s.waist
    w.shade('bark')
    for face in 'fb':
        w.map(face, ['RrRRRRrS', 'BbBRRBbC', 'BbBBBBbC', 'RRRRRRRr', 'BbBBBBcc', 'cCcCCcCc'], y=6)
    w.map('r', ['RrrS', 'BbbC', 'BbbC', 'RrsS', 'BbbC', 'cCCc'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('bark')
    for face in 'frbl':
        g.map(face, ['RrrS', 'BbbC', 'BbbC', 'BbbC', 'BbbC', 'RrrS', 'RRrS', 'RrrS', 'BbbC', 'BbbC', 'BbbC', 'cCCc'])
    g.hline('f', 5, 0, 3, 'S')
    f = s.foot
    f.shade('bark')
    for face in 'frbl':
        f.map(face, ['RrrS', 'BbbC', 'RrsS', 'BbbC', 'BbbC', 'sSSs'], y=6)
    f.map('f', ['RrrS', 'BAAC', 'RrsS', 'BbbC', 'BbbC', 'sSSs'], y=6)
    f.map('u', ['sSSs', 'sbbs', 'sbbs', 'sSSs'])

    wings(s, 'bark', 'antler', lining='moss', edge='bone')
    k = s.wing
    for y in range(0, 20):
        k.put('b', 0, y, 'R')
        k.put('b', 1, y, 'r') if y < 17 else None


# Who is still out there.

@humanoid('bonewood_surveyor')
def surveyor(s):
    """A Division surveyor in a long grey coat with bone coming up through the seams, a flat cap with two stumps of antler through it and a
    strip of white tape wound round one arm."""
    s.ramp('coat', ['A8A890', '86866E', '626252', '3E3E34'], 'CcdD')
    s.ramp('bone', ['F4EEDC', 'DDD2B6', 'B3A586'], 'RrS')
    s.ramp('skin', ['D8CDB4', 'B8AC92', '8C8068'], 'Hhj')
    s.ramp('moss', ['A8B48E', '7E8C66', '566245'], 'MmN')
    s.cover('coat')
    for x in (1, 3, 5):
        s.body.vline('f', x, 1, 10, 'R')
        s.body.vline('f', x + 1, 2, 9, 'r')
    s.body.rect('f', 0, 0, 7, 1, 'M')
    s.body.rect('f', 0, 11, 7, 11, 'D')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['MmMm', 'CcdD', 'RrRr', 'RrRr', 'CcdD', 'RrRr', 'CcdD', 'CcdD', 'CcdD', 'CcdD', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, 5.2, 0, 9.6, 1.6, 9.6, '626252')
    k.at(0, 4.4, 5.2, 9.6, 0.8, 2.6, '3E3E34')
    for sign in (-1, 1):
        k.at(sign * 2.4, 7.6, 0, 1.6, 3.4, 1.6, 'F4EEDC')
        k.at(sign * 3.2, 9.6, 0, 1.0, 2.4, 1.0, 'DDD2B6', rot=('z', sign * -24))
    k.at(0, 3.8, -5.2, 3.4, 1.2, 1.0, 'A8B48E')


@humanoid('bonewood_gleaner')
def gleaner(s):
    """A thin archer grown over from the back: moss down the spine, a tall rack of antler on the head and a beard of grey lichen."""
    s.ramp('bone', ['F4EEDC', 'DDD2B6', 'B3A586', '7A6E54'], 'RrsS')
    s.ramp('moss', ['B5BC9A', '8E9A76', '667253', '434D38'], 'MmnN')
    s.cover('bone')
    for part in (s.body, s.arm, s.leg):
        part.shade('bone')
    for y in (1, 3, 5, 7, 9):
        s.body.hline('f', y, 1, 7, 'S').hline('f', y + 1, 1, 7, 'R')
    s.body.vline('f', 4, 0, 11, 'r')
    s.body.rect('b', 1, 0, 6, 11, 'M')
    s.body.rect('b', 2, 2, 5, 8, 'm')
    s.arm.shade('bone', tone=1)
    s.leg.shade('bone', tone=2)
    s.head.shade('bone')
    s.head.rect('f', 1, 3, 3, 4, 'S').rect('f', 5, 3, 7, 4, 'S').rect('f', 2, 6, 6, 7, 'M')
    k = s.kit
    for sign in (-1, 1):
        k.at(sign * 2.0, 6.2, 0, 1.4, 4.4, 1.4, 'DDD2B6')
        k.at(sign * 3.6, 9.4, 0, 1.1, 4.0, 1.1, 'DDD2B6', rot=('z', sign * -22))
        k.at(sign * 5.0, 12.2, 0, 0.9, 3.0, 0.9, 'F4EEDC', rot=('z', sign * -36))
        k.at(sign * 2.8, 11.0, 0, 0.8, 2.6, 0.8, 'F4EEDC', rot=('z', sign * 18))
    k.at(0, -4.2, -3.6, 5.2, 3.4, 1.6, '8E9A76')
    k.at(0, -6.4, -3.4, 3.2, 2.0, 1.4, '667253')


@humanoid('bonewood_searcher')
def searcher(s):
    """The one that kept looking: a bone mask for a face, a rack of horn as wide as its shoulders and a coat that has all but turned to bark."""
    s.ramp('bark', ['A09478', '7E7258', '5C523E', '3A3226'], 'BbcC')
    s.ramp('bone', ['F4EEDC', 'DDD2B6', 'B3A586'], 'RrS')
    s.ramp('moss', ['A8B48E', '7E8C66', '566245'], 'MmN')
    s.cover('bark')
    s.body.rect('f', 0, 0, 7, 3, 'R')
    for y in (1, 2):
        s.body.hline('f', y, 0, 7, 'r')
    s.body.rect('f', 2, 5, 5, 10, 'M')
    s.body.vline('f', 3, 4, 11, 'R')
    s.arm.shade('bark', tone=1)
    s.leg.shade('bark', tone=2)
    s.head.shade('bone')
    s.head.rect('f', 1, 3, 3, 4, 'C').rect('f', 5, 3, 7, 4, 'C').hline('f', 6, 2, 6, 'S').hline('f', 7, 1, 6, 'r')
    k = s.kit
    for sign in (-1, 1):
        k.at(sign * 3.0, 5.6, 0, 1.6, 4.0, 1.6, 'DDD2B6')
        k.at(sign * 5.2, 8.6, 0, 1.4, 4.6, 1.4, 'DDD2B6', rot=('z', sign * -30))
        k.at(sign * 8.4, 11.6, 0, 1.2, 4.2, 1.2, 'F4EEDC', rot=('z', sign * -46))
        k.at(sign * 11.0, 13.4, 0, 1.0, 3.2, 1.0, 'F4EEDC', rot=('z', sign * -60))
        k.at(sign * 6.6, 11.6, 0, 1.0, 3.0, 1.0, 'F4EEDC', rot=('z', sign * 12))
    k.at(0, 4.8, 0, 9.4, 1.4, 9.4, '566245')


# Places. Everybody who came here to measure it, press it or fix it moved into it sooner or later.
import places_bonewood  # noqa: E402

places_bonewood.draw(c)
