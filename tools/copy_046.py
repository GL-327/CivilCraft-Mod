"""Copy 46, The Faller: one cliff with no top and no bottom. Slate grey rock in sheets, hemp tan rope everywhere, tent orange on whatever a person wears and a thin pale haze that never lifts."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('46')
c.world(sky=0xB8C8D6, fog=0xCFDAE3, clouds=0xF4F8FB, cloud_height=300, fog_start=24, fog_end=170, sun_at=48, daylight=0.78, stars=0.0, sunlight=0xFFE8C8, light=0x2A323C,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='white_ash', chance=0.003)
c.biome('ledge_gardens', grass=0x86A66A, foliage=0x6E9460, water=0x6A8CB0, sky=0xB4C8D6, fog=0xCCDAD8, particle='falling_spore_blossom', chance=0.002, temp=0.6)
c.biome('hawser_reach', grass=0xB8A878, foliage=0x9C9468, water=0x7A88A0, sky=0xC8CCD4, fog=0xDAD6CC, particle='ash', chance=0.003, temp=0.7)
c.biome('slate_face', grass=0x7C8890, foliage=0x6C7C80, water=0x5A6C88, sky=0xA4B4C6, fog=0xBCC8D4, fog_end=140, particle='cloud', chance=0.004, temp=0.4)
c.biome('cloud_decks', grass=0xDCE6EC, foliage=0xC8D8E0, water=0x8CA8C8, sky=0xD8E4EE, fog=0xE8F0F6, fog_end=120, particle='snowflake', chance=0.004, temp=0.2)

c.ground('cliffrock', 'strata', 0x5A6270, accent=0x3C424E, second=0x7C8694)
c.ground('ledge_flag', 'tile', 0x8C9094, accent=0x686C72, second=0xAAAEB2)
c.ground('hawser_weave', 'weave', 0xC8A468, accent=0x8E6E3C, second=0xE2C88C)
c.ground('cloud_chalk', 'crackle', 0xEEF2F6, accent=0xC4D0DC)
c.ore('ledgestone', 0xD8C6A0, 'bar', 'block', 'plate', host='cliffrock')
c.ore('gravitite', 0x6A5C86, 'cube', 'lump', 'ingot', host='cliffrock')
c.ore('ropecoal', 0x3A2E24, 'wire', 'curl', 'coil', host='ledge_flag')
c.ore('windlass_iron', 0xC8643C, 'ring', 'crust', 'disc', host='cliffrock')


def _coil():
    """A ring of rope seen from the front with the loose end trailing off the bottom right and fraying."""
    rows = []
    for y in range(16):
        row = ''
        for x in range(16):
            d = math.hypot(x - 7.0, y - 7.0)
            if 3.0 < d < 6.6:
                row += '3' if d < 3.7 or d > 5.9 else ('1' if x + y < 13 else '2')
            else:
                row += '.'
        rows.append(row)
    for x, y, ch in ((11, 11, '2'), (12, 12, '2'), (12, 13, '1'), (13, 13, '1'), (13, 14, 'w'), (14, 14, 'w'), (14, 13, 'w'), (12, 14, 'w'), (13, 15, 'w')):
        rows[y] = rows[y][:x] + ch + rows[y][x + 1:]
    return rows


c.icon('loose_end', 0xC8A468, _coil(), w=0xF2E6C4)
c.food('ledge_biscuit', 'tablet', 0xD8C298, a=0xF0E2BC, b=0xB89C68, c=0x7C6440)
c.food('billy_tea', 'kettle', 0x2E3236, a=0x555B62, b=0x8C5A38, c=0xB9BEC4)

rope = c.mat('c46_rope', 'cloth', 0xC8A060)
tar = c.mat('c46_tar', 'leather', 0x2E2820)
slate = c.mat('c46_slate', 'enamel', 0x5E6878)
steel = c.mat('c46_steel', 'metal', 0xB4BCC4)
orange = c.mat('c46_orange', 'satin', 0xE0702A)
cord = c.mat('c46_cord', 'cloth', 0xB83A2E)
chalk = c.mat('c46_chalk', 'clay', 0xEEF0F2)
lamp = c.mat('c46_lamp', 'energy', 0xFFE3A0)
glassm = c.mat('c46_glass', 'crystal', 0xCFE8F4)
sack = c.mat('c46_sack', 'cloth', 0x8C8068)


@model('fall_line', grip=(8, 1), motion='greatsword')
def fall_line(m):
    """A straight blade marked off in tens like a plumb rule, with a lead bob on a cord hanging from the guard and swinging below the grip."""
    haft(m, -6, 4, 1.8, tar, rope, [(-5, -3), (0, 2)], cap=steel)
    m.box(4.2, 4, 7, 11.8, 5.2, 9, steel)
    m.blade(5.2, 31, 3.4, 0.9, 1.3, slate, steps=6, edge=steel)
    for i in range(7):
        m.box(7.0, 8 + i * 3.4, 6.6, 9.0, 8.6 + i * 3.4, 6.9, chalk)
    m.box(7.6, 8, 7.6, 8.4, 28, 8.4, lamp, glow=True)
    m.beam((11.6, 4.4, 8), (11.6, -2, 8), 0.5, 0.5, cord)
    m.cone(11.6, -6.4, -1.8, 0.3, 1.5, steel, steps=4, facets=8)


@model('datum_pole', grip=(8, 4), motion='staff')
def datum_pole(m):
    """A survey pole in bands of orange and white with a spike at the foot, and at the head a glass level with a bubble that glows."""
    m.box(7.2, -10, 7.2, 8.8, 26, 8.8, chalk)
    for y in range(-8, 26, 4):
        m.box(7.1, y, 7.1, 8.9, y + 2, 8.9, orange)
    m.cone(8, -16, -10, 0.2, 1.1, steel, steps=3, facets=8)
    m.box(5.4, 26, 6.6, 10.6, 28, 9.4, steel)
    m.box(4.6, 28, 7.0, 11.4, 30.6, 9.0, glassm)
    m.box(6.4, 28.6, 7.4, 8.4, 30, 8.6, lamp, glow=True)
    m.box(4.2, 28, 6.8, 5, 30.6, 9.2, steel)
    m.box(11, 28, 6.8, 11.8, 30.6, 9.2, steel)
    m.beam((8, 24, 8), (4, 18, 8), 0.8, 0.8, steel)
    m.beam((8, 24, 8), (12, 18, 8), 0.8, 0.8, steel)


@model('counterweight', grip=(8, 0), motion='hammer')
def counterweight(m):
    """A haft with a yoke on it and a sack of rock tied shut at the neck and corded round the belly, hanging like it was lowered and never raised."""
    haft(m, -8, 12, 1.8, 'wood_spruce', rope, [(-7, -5), (6, 8)], cap=steel)
    m.box(4, 12, 5, 12, 13.2, 11, steel)
    m.cone(8, 13.2, 24, 4.6, 5.8, sack, steps=6, facets=10)
    m.cone(8, 23, 27, 5.6, 1.5, sack, steps=3, facets=10)
    for y in (15.5, 19, 22.5):
        m.cone(8, y, y + 0.9, 5.9, 5.9, cord, steps=1, facets=10)
    m.cone(8, 26.4, 27.8, 2.0, 1.6, rope, steps=1, facets=8)
    m.box(7.2, 27.8, 7.2, 8.8, 30, 8.8, steel)
    m.box(10.6, 15, 5.6, 12.2, 17, 7, slate)
    m.box(3.8, 18, 9.6, 5.4, 20, 11, slate)


@model('piton', grip=(8, 1), motion='dagger')
def piton(m):
    """An iron spike with a ring in the head of it for a rope, a leather grip and a blade ridged like the thread of a screw."""
    haft(m, -4, 4, 1.6, tar, cord, [(-3, -1), (1, 3)], cap=steel)
    m.ring(8, -6.4, 2.0, 0.8, 1.2, steel, segs=10)
    m.box(5.6, 4, 7, 10.4, 5, 9, steel)
    m.blade(5, 18, 2.4, 0.3, 1.4, steel, steps=4, edge=chalk)
    for y in (7.5, 10, 12.5, 15):
        m.box(6.8, y, 6.6, 9.2, y + 0.5, 9.4, slate)


bow('grapple_bow', 'wood_spruce', tar, steel, accent=rope, glow=lamp, length=36, style='long', string='white_wool')

pickaxe('arrest_pick', steel, 'wood_spruce', rope, accent=orange, length=22, style='straight')
toolaxe('hawser_axe', steel, 'wood_spruce', rope, accent=cord, length=20, style='hatchet')
shovel('ledge_spade', steel, 'wood_spruce', rope, length=24, style='square')
hoe('terrace_hoe', steel, 'wood_spruce', rope, length=24, style='hoe')
fishing_rod('belay_line', 'wood_spruce', rope, steel, accent=orange, length=36, style='reel')

charm('spare_rope', rope, cord, accent=steel, style='knot')
charm('carabiner', steel, orange, accent=steel, style='disc')


@model('winch_handle', kind='block')
def winch_handle(m):
    """The crank from a windlass: a shaft with a square end, a bent arm and a wooden grip worn pale where thumbs go."""
    m.box(1.4, 4.6, 6.4, 3, 8.2, 9.6, steel)
    m.box(3, 5.6, 7, 13.6, 7.2, 9, steel)
    m.box(12.2, 7.2, 7, 14, 13.4, 9, steel)
    m.box(11.4, 13.4, 6.6, 15.2, 16.2, 9.4, 'wood_spruce')
    m.box(11.8, 14, 6.4, 14.8, 14.8, 9.6, rope)
    m.box(5, 4.6, 7.4, 6.4, 5.6, 8.6, lamp, glow=True)


@model('belayer_helmet', kind='worn', gui=ICON_VIEW)
def belayer_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 10.6, 15.2, orange)
    m.box(2.2, 10.6, 2.2, 13.8, 12.2, 13.8, orange)
    m.box(4.2, 12.2, 4.2, 11.8, 13.2, 11.8, orange)
    # A hank of rope coiled round the crown: three hoops of it.
    for y in (7.0, 9.0):
        m.box(0.4, y, 0.4, 15.6, y + 1.3, 15.6, rope)
    m.box(0.2, 7.9, 0.2, 15.8, 8.4, 15.8, cord)
    # A peak, and a lamp on the brow that is on whether anyone asked or not.
    m.box(1.6, 5.8, -1.8, 14.4, 6.8, 1.0, tar)
    m.box(5.2, 7.4, -0.8, 10.8, 10.6, 0.8, steel)
    m.box(6.0, 8.0, -1.6, 10.0, 9.8, -0.8, lamp, glow=True)
    # Chin straps down both cheeks and a buckle.
    for x in (1.0, 13.6):
        m.box(x, 0.2, 2.4, x + 1.4, 6.0, 3.6, cord)
    m.box(5, 0.4, 0.8, 11, 1.6, 2.0, cord)
    m.box(7, 0.2, 0.4, 9, 2.0, 1.2, steel)
    m.box(6.8, 12.8, 2.0, 9.2, 14.2, 3.4, steel)


@model('belayer_chestplate', kind='worn', gui=ICON_VIEW)
def belayer_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, tar)
    m.box(3.8, 2.4, 5.2, 12.2, 3.8, 10.8, orange)
    # The harness: two straps crossing the chest and a plate where they meet.
    m.beam((4.6, 12.6, 4.8), (11.2, 4.0, 4.8), 1.5, 0.9, orange)
    m.beam((11.4, 12.6, 4.8), (4.8, 4.0, 4.8), 1.5, 0.9, orange)
    m.box(6.6, 7.6, 3.8, 9.4, 9.8, 4.6, steel)
    m.box(7.4, 8.2, 3.4, 8.6, 9.2, 3.8, lamp, glow=True)
    # Shoulders: padded loops with a clip each.
    for x0, x1 in ((0.6, 4.2), (11.8, 15.4)):
        m.box(x0, 9.2, 5.0, x1, 10.8, 11.0, orange)
        m.box(x0 + 0.4, 10.8, 5.6, x1 - 0.4, 12.0, 10.4, tar)
    m.box(0.8, 7.6, 6.4, 1.8, 9.4, 7.6, steel)
    # Rope worn as a bandolier: coils laid across the body from one shoulder to the opposite hip.
    for i in range(7):
        t = i / 6.0
        m.box(3.8 + t * 7.6, 11.6 - t * 8.4, 3.4 + (i % 2) * 0.5, 5.6 + t * 7.6, 13.0 - t * 8.4, 5.2, rope)
    # The back: a webbing frame, a kit bag and the cape's hinge.
    m.box(4.4, 3, 10.6, 11.6, 12.6, 11.4, orange)
    m.box(5.4, 4, 11.4, 10.6, 8.6, 13.0, sack)
    m.box(5.2, 8.4, 11.2, 10.8, 9.4, 13.2, cord)
    m.box(7.2, 12.6, 10.6, 8.8, 14, 11.8, steel)


@model('belayer_leggings', kind='worn', gui=ICON_VIEW)
def belayer_leggings(m):
    m.box(3.2, 11, 5.4, 12.8, 13.6, 10.6, orange)
    m.box(3.0, 10.2, 5.2, 13.0, 11.2, 10.8, tar)
    m.box(7, 10.4, 4.6, 9, 12.6, 5.4, steel)
    # Gear loops along the belt with a clip hanging from each.
    for x in (4.2, 6.4, 9.2, 11.4):
        m.box(x, 9.2, 4.8, x + 0.8, 11, 5.4, cord)
    for cx in (5.4, 10.6):
        m.box(cx - 2.4, 6.2, 5.0, cx + 2.4, 7.8, 11.0, orange)
        m.box(cx - 2.2, 0.6, 5.4, cx + 2.2, 6.2, 10.6, tar)
        for i in range(4):
            m.cone(cx, 1.2 + i * 1.3, 2.2 + i * 1.3, 2.4, 2.4, rope if i % 2 == 0 else cord, zc=8.0, steps=1, facets=8)
        m.box(cx - 0.4, 3.0, 4.2, cx + 0.4, 6.0, 5.0, steel)
    # A coil of rope hung off the left hip in a loop, with the loose end dangling to the knee.
    m.ring(2.4, 8.0, 2.4, 0.8, 1.0, rope, segs=10, plane='yz', zc=8.0)
    m.box(1.8, 3.4, 7.4, 2.6, 7.0, 8.2, rope)


@model('belayer_boots', kind='worn', gui=ICON_VIEW)
def belayer_boots(m):
    for cx in (4.6, 11.4):
        m.box(cx - 2.6, 0.6, 2.2, cx + 2.6, 1.8, 12.3, tar)
        m.cone(cx, 1.8, 6.4, 2.6, 2.1, orange, zc=5.0, steps=3, facets=10)
        # Rope laced up the shin in a cross.
        for i in range(3):
            m.box(cx - 2.4, 6.2 + i * 2.2, 6.4, cx + 2.4, 6.8 + i * 2.2, 11.4, rope if i % 2 == 0 else cord)
        m.box(cx - 2.4, 12.4, 6.4, cx + 2.4, 13.4, 11.4, tar)
        # Crampons under the sole: six steel spikes, and one at the toe.
        for dx, dz in ((-1.4, 3.4), (1.4, 3.4), (-1.4, 6.0), (1.4, 6.0), (-1.4, 9.0), (1.4, 9.0)):
            m.cone(cx + dx, -1.2, 0.6, 0.15, 0.55, steel, zc=dz, steps=2, facets=6)
        m.box(cx - 0.5, 0.8, 1.0, cx + 0.5, 2.4, 2.4, steel)


@armor('belayer')
def belayer(s):
    """A hard orange cap with a rope hank round its crown and a lamp on the brow, a chest strapped across in webbing with coils worn as a bandolier,
    rope-skirted legs and boots laced up in a cross. Behind, a wing cut from tent cloth in stripes, laced down the edge, the way a windsock is."""
    s.ramp('web', ['FFB878', 'EE843C', 'B8521E', '7A3414'], 'OoqQ')
    s.ramp('rope', ['F4DEA8', 'D4B070', 'A88444', '6E5224'], 'RrsS')
    s.ramp('steel', ['EDF1F4', 'B4BCC4', '7C858E', '4A5058'], 'MmnN')
    s.ramp('tar', ['5A4E44', '3A322A', '221C16'], 'TtX')
    s.dot('L', 0xFFE3A0)
    s.dot('C', 0xB83A2E)
    s.dot('K', 0x161412)

    h = s.head
    h.shade('web')
    h.map('f', ['OOOOOOOo', 'RrRrRrRr', 'OoLLLLoq', 'TTTTTTTT', 'MLLMMLLM', 'rRrRRrRr', 'rRrCCrRr', 'sSsMMsSs'])
    h.map('r', ['OOOOOOoq', 'RrRrRrRr', 'OoOOOOoq', 'TTTTTTqq', 'rRrTTRrr', 'rRrCRrRr', 'rRrCRrRr', 'sSsCSsSs'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['OOOOOOOo', 'RrRrRrRr', 'OoOOOOoq', 'TTTTTTTT', 'rRrRRrRr', 'rRrRRrRr', 'rRsRRsRr', 'sSsSSsSs'])
    h.map('t', ['OOOOOOOo', 'OoooooOq', 'OoRRRRoq', 'OoRrrRoq', 'OoRrrRoq', 'OoRRRRoq', 'OoooooOq', 'qQqQQqQq'])
    for face in 'frbl':
        s.hat.map(face, ['OoOoOoOo', 'RrRrRrRr', 'OoOoOoOq', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '..OOOO..', '..OqqO..', '..OqqO..', '..OqqO..', '..OOOO..', '........', '........'])

    b = s.body
    b.shade('web')
    b.map('f', ['OooOOooQ', 'TOoMMoOT', 'ToOOOOoT', 'TOoLLoOT', 'ToOMMOoT', 'TOoORoOT', 'ToORrOoT', 'TOoRrOoT', 'TooOOooT', 'OoCCCCoQ', 'TOoOOoOT', 'sSTTTTSs'])
    for y in range(1, 11):
        b.put('f', 1 + (y // 2) % 5, y, 'R' if y % 2 else 'r')
    b.map('b', ['OooOOooQ', 'TOoOOoOT', 'TOoRRoOT', 'TOoRrRoT', 'ToOCCOoT', 'TOoSsOoT', 'ToORRoOT', 'TOoOOoOT', 'TooOOooT', 'OoCCCCoQ', 'TOoOOoOT', 'sSTTTTSs'])
    for face in 'rl':
        b.map(face, ['OooQ', 'TOoT', 'ToOT', 'TOoT', 'RrRr', 'ToOT', 'TOoT', 'RrRr', 'ToOT', 'TOoT', 'OooQ', 'sTTs'])
    b.map('t', ['OooOOooQ', 'RrRRRrRr', 'OooOOooQ', 'qQqQQqQq'])
    a = s.arm
    a.shade('web')
    for face in 'frbl':
        a.map(face, ['OooQ', 'TOoT', 'ToOT', 'RrRr', 'sSsS', 'TOoT', 'ToOT', 'TOoT', 'RrRr', 'sSsS', 'TOoT', 'sTTs'])
    a.map('t', ['OooQ', 'ORRQ', 'ORRQ', 'sSSs'])
    w = s.waist
    w.shade('web')
    for face in 'fb':
        w.map(face, ['TTTTTTTT', 'OoCoCoOq', 'ToOMMOoT', 'RrRrRrRr', 'ToOOOOoT', 'sSsSSsSs'], y=6)
    w.map('r', ['TTTT', 'OoCq', 'ToOT', 'RrRr', 'ToOT', 'sSSs'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('web')
    for face in 'frbl':
        g.map(face, ['TTTT', 'ToOT', 'TOoT', 'RrRr', 'sSsS', 'TOoT', 'ToOT', 'RrRr', 'sSsS', 'TOoT', 'ToOT', 'sTTs'])
    g.map('f', ['TTTT', 'ToOT', 'MmoT', 'RrRr', 'sSsS', 'TOoT', 'ToOT', 'RrRr', 'sSsS', 'TOoT', 'ToOT', 'sTTs'])
    f = s.foot
    f.shade('web')
    for face in 'frbl':
        f.map(face, ['TTTT', 'RrRr', 'CCCC', 'RrRr', 'ToOT', 'sSSs'], y=6)
    f.map('f', ['TTTT', 'RrRr', 'CCCC', 'RrRr', 'ToOT', 'MmmM'], y=6)
    f.map('u', ['MmmM', 'KnnK', 'MmmM', 'KnnK'])

    # The wing: tent cloth in stripes, laced down the leading edge with rope, with a patch sewn on and a lamp lit in the corner of it.
    wings(s, 'web', 'wing', lining='rope', edge='steel')
    k = s.wing
    rows = copykit.armor_tool.WING_SHAPES['wing']
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '#':
                continue
            if y % 5 in (1, 2):
                k.put('b', x, y, 'R' if y % 5 == 1 else 'r')
            if x == 0 or (x % 3 == 0 and y % 2 == 0):
                k.put('f', 9 - x, y, 'C' if y % 4 == 0 else 'O')
    for y in range(5, 9):
        for x in range(3, 6):
            k.put('b', x, y, 'S' if (x + y) % 2 else 's')
    k.put('b', 4, 4, 'L')


# Who is still out there.

@humanoid('faller_ropehand')
def ropehand(s):
    """A rope hand in a tarred coat with an orange sleeve band, a flat cap, a hank of rope across one shoulder and a hook on the belt."""
    s.ramp('coat', ['6A5E50', '4E443A', '362E26', '221C16'], 'CcdD')
    s.ramp('band', ['FFB878', 'EE843C', 'B8521E'], 'OoX')
    s.ramp('skin', ['E6C8BC', 'C4A296', '9A7C72'], 'Hhj')
    s.ramp('rope', ['F4DEA8', 'D4B070', 'A88444'], 'RrS')
    s.cover('coat')
    s.body.rect('f', 0, 5, 7, 5, 'D')
    s.body.vline('f', 4, 0, 11, 'd')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CcdD', 'OOOO', 'OoOo', 'CcdD', 'CcdD', 'CcdD', 'CcdD', 'CcdD', 'CcdD', 'CcdD', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, 5.4, 0, 9.6, 1.4, 9.6, '362E26')
    k.at(0, 5.0, 5.6, 9.6, 0.8, 3.0, '221C16')
    for i in range(5):
        k.at(-0.8 + i * 0.6, 2.8 - i * 1.5, -0.2, 2.4, 1.2, 5.6, 'D4B070' if i % 2 else 'A88444')
    k.at(4.6, -2.2, 3.2, 0.8, 3.6, 0.8, 'B4BCC4')
    k.at(4.6, -4.2, 3.2, 1.6, 0.8, 0.8, 'B4BCC4')


@humanoid('faller_spotter')
def spotter(s):
    """A thin watcher in a pale hooded coat with a pair of long glasses at the eyes and a pennant on a pole down the back."""
    s.ramp('coat', ['F4F6F8', 'D4DAE0', 'A4ACB6', '6C7480'], 'WwvV')
    s.ramp('band', ['FFB878', 'EE843C', 'B8521E'], 'OoX')
    s.ramp('steel', ['EDF1F4', 'B4BCC4', '7C858E'], 'MmN')
    s.cover('coat')
    for part in (s.body, s.arm, s.leg):
        part.shade('coat')
    s.body.rect('f', 3, 0, 4, 11, 'O')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('coat')
    s.head.rect('f', 1, 3, 6, 4, 'V').rect('f', 2, 5, 5, 7, 'v')
    k = s.kit
    k.at(-1.6, -0.4, 4.6, 1.8, 1.8, 4.4, 'B4BCC4')
    k.at(1.6, -0.4, 4.6, 1.8, 1.8, 4.4, 'B4BCC4')
    k.at(0, -0.4, 3.2, 5.0, 0.8, 0.8, '7C858E')
    k.at(0, 6.0, -3.6, 0.6, 14.0, 0.6, '6C7480')
    k.at(0, 11.6, -4.8, 0.4, 3.2, 4.4, 'EE843C')


@humanoid('faller_cutter')
def cutter(s):
    """The one who drops. Broad in a red wool cap and a harness of black straps with hooks on every one, and a loop of rope round the axe haft."""
    s.ramp('wool', ['D85A4A', 'B83A2E', '8A2820', '5A1810'], 'CcdD')
    s.ramp('strap', ['4A4038', '2E2820', '1A1612'], 'TtX')
    s.ramp('skin', ['E6C8BC', 'C4A296', '9A7C72'], 'Hhj')
    s.ramp('steel', ['EDF1F4', 'B4BCC4', '7C858E'], 'MmN')
    s.cover('strap')
    s.body.shade('strap')
    s.body.rect('f', 0, 0, 7, 1, 'M')
    for x in (1, 6):
        s.body.vline('f', x, 0, 11, 'C')
    s.body.hline('f', 5, 0, 7, 'C')
    s.arm.shade('strap', tone=1)
    s.leg.shade('strap', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 7, 2, 'C').rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    for face in 'rbl':
        s.head.rect(face, 0, 0, 7, 2, 'c')
    k = s.kit
    k.at(0, 5.6, 0, 9.8, 1.8, 9.8, 'B83A2E')
    for sign in (-1, 1):
        k.at(sign * 4.4, 1.4, -2.0, 1.0, 1.0, 1.0, 'B4BCC4')
        k.at(sign * 4.4, 0.0, -2.0, 0.6, 1.8, 0.6, 'B4BCC4')
    k.at(0, 0.4, 3.8, 6.4, 5.4, 1.6, '5A1810')


@humanoid('faller_passer')
def passer(s):
    """A man in an orange jacket and a red helmet with the lamp still on, a trailing line of cut rope behind him and an expression of polite regret."""
    s.ramp('jacket', ['FFB878', 'EE843C', 'B8521E', '7A3414'], 'OoqQ')
    s.ramp('trouser', ['6A88B8', '486894', '2E4670'], 'BbX')
    s.ramp('skin', ['E6C8BC', 'C4A296', '9A7C72'], 'Hhj')
    s.cover('jacket')
    s.body.rect('f', 0, 9, 7, 11, 'b')
    s.body.vline('f', 4, 0, 8, 'q')
    s.arm.shade('jacket', tone=1)
    s.leg.shade('trouser')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 2, 4, 'X').rect('f', 5, 3, 6, 4, 'X').hline('f', 6, 2, 5, 'h').hline('f', 7, 3, 4, 'j')
    k = s.kit
    k.at(0, 5.4, 0, 9.4, 2.4, 9.4, 'B83A2E')
    k.at(0, 6.4, 4.8, 2.4, 1.6, 0.8, 'FFE3A0', glow=True)
    for i in range(5):
        k.at(0.4 * (i % 2), 1 + i * 2.4, -4.6, 0.7, 2.4, 0.7, 'D4B070' if i % 2 else 'A88444')


# Places. Everything that was ever built here was built for one man on his way past.
import places_faller  # noqa: E402

places_faller.draw(c)
