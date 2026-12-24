"""Copy E5, Numbered: the count of D-5. Everything is tagged and counted. Tally marks in fives cut into the hills, fence posts to the horizon, fields ruled in squares."""


import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e5')
c.world(sky=0xD8D2BC, fog=0xE4DEC8, clouds=0xF4F0E0, cloud_height=280, fog_start=40, fog_end=300, sun_at=40, daylight=1.0, stars=0.0, sunlight=0xFFF4D4, light=0x38342C,
        music='minecraft:music.game', particle='white_ash', chance=0.003)
c.biome('tally_hills', grass=0xC8C0A0, water=0x7A9AB0, sky=0xD8D2BC, fog=0xE4DEC8, particle='white_ash', chance=0.004, temp=0.5)
c.biome('fence_flats', grass=0xD4CCA8, water=0x7A9AB0, sky=0xDCD6C0, fog=0xE8E2CC, particle='white_ash', chance=0.003, temp=0.6)
c.biome('ledger_fields', grass=0xB8C0A0, water=0x6A8CA8, sky=0xD4D6C4, fog=0xDEE0CC, particle='ash', chance=0.002, temp=0.5)
c.biome('roll_canyons', grass=0xA8A890, water=0x607C94, sky=0xCCCAB8, fog=0xD8D4C0, fog_end=220, particle='white_ash', chance=0.005, temp=0.4)

c.ground('numbered_ruled_stone', 'lines', 0xA8AAB0, accent=0x6C8CC0, second=0x8C8E96)
c.ground('numbered_chalk', 'sand', 0xF0EEE4, accent=0xC8C6B8, second=0xFFFFFF)
c.ground('numbered_board', 'planks', 0xD8C490, accent=0xA89460, second=0xE8D8A8)
c.ground('numbered_stamp', 'print', 0xB8483A, accent=0x7A2A22, second=0xD86A58)
c.ore('numbered_tallystone', 0xF0F0E8, 'bar', 'lump', 'rod', host='numbered_ruled_stone')
c.ore('numbered_notchiron', 0x8C98A8, 'hook', 'flakes', 'ingot', host='numbered_ruled_stone')
c.ore('numbered_surplite', 0xC8A0E0, 'star', 'twins', 'gem', host='numbered_chalk')
c.ore('numbered_ordinal_tin', 0xD8D4C0, 'ring', 'crust', 'disc', host='numbered_board')
c.icon('numbered_spare_one', 0xE8D8A0, ['', '', '', '....3333', '...311113', '..31122113', '..31k2211k3', '..3112211113', '..3111111113', '..3222222223', '...33333333', '....3.k.3', '.....kkk', '.....k.k', '......k'],
       k=0x2A3038)
c.food('numbered_counted_biscuit', 'sweet', 0xD8B878, a=0xB8924E, b=0xF0D898, c=0x6A4A28)
c.food('numbered_thirteenth_bun', 'cake', 0xE8C888, a=0xC8884A, b=0xF8E8B8, c=0x7A4A2A)

buff = c.mat('ce05_buff', 'cloth', 0xE8D8A0)
slate = c.mat('ce05_slate', 'satin', 0x4A5E78)
chalkm = c.mat('ce05_chalk', 'enamel', 0xF0F0E8)
redm = c.mat('ce05_red', 'enamel', 0xC8503C)
brass = c.mat('ce05_brass', 'metal', 0xC8A858)
steel = c.mat('ce05_steel', 'metal', 0xB8BCC4)
ink = c.mat('ce05_ink', 'enamel', 0x20262E)
rubber = c.mat('ce05_rubber', 'satin', 0xB8483A)
glow = c.mat('ce05_glow', 'energy', 0xF8F0C8)


@model('numbered_ruler', grip=(8, 1))
def ruler(m):
    """A long ruler used as a sword: a flat pale blade ticked on both edges, a long mark every fifth and a brass end with a hole in it."""
    haft(m, -6, 4, 1.8, 'wood_dark_oak', brass, [(-5, -2)], cap=brass)
    m.box(5.6, 4, 7.0, 10.4, 6, 9.0, brass)
    m.box(6.4, 6, 7.4, 9.6, 31, 8.6, buff)
    m.box(7.6, 8, 7.6, 8.4, 30, 8.4, chalkm)
    for i in range(24):
        reach = 1.6 if i % 5 == 0 else 0.8
        m.box(9.6, 7 + i, 7.6, 9.6 + reach, 7.5 + i, 8.4, ink)
        m.box(6.4 - reach, 7 + i, 7.6, 6.4, 7.5 + i, 8.4, ink)
    m.box(7.4, 29, 7.2, 8.6, 30.4, 8.8, ink)


@model('numbered_stamp_maul', grip=(8, 0), motion='axe')
def stamp_maul(m):
    """A rubber stamp as big as a mallet: a turned wooden knob for a handle and a wide square head with a red rubber face and a dial of digits on the side."""
    haft(m, -8, 14, 1.8, 'wood_birch', brass, [(-7, -3)], cap=brass)
    m.cone(8, 14, 18, 1.4, 3.4, 'wood_birch', steps=4, facets=10)
    m.box(2.6, 18, 4.2, 13.4, 24, 11.8, 'wood_dark_oak')
    m.box(2.2, 24, 3.8, 13.8, 26.6, 12.2, rubber)
    m.box(3.4, 26.6, 5, 12.6, 27.4, 11, redm)
    for i in range(4):
        m.box(3.4 + i * 2.4, 20, 11.8, 5.2 + i * 2.4, 23, 12.4, chalkm)
        m.box(3.9 + i * 2.4, 20.8, 12.4, 4.7 + i * 2.4, 22.2, 12.7, ink)
    m.box(1.4, 19, 6, 2.6, 23, 10, brass)
    m.box(13.4, 19, 6, 14.6, 23, 10, brass)


@model('numbered_ticket_punch', grip=(8, 1), motion='dagger')
def ticket_punch(m):
    """A ticket punch: two crossed levers with finger rings, a hinge bolt and an upper jaw that closes on a ring-shaped die."""
    for sign, tex in ((-1, steel), (1, brass)):
        for i in range(6):
            x = 8 + sign * (0.3 + i * 0.5) * -1
            m.box(x - 0.7, 6 + i * 3, 7.0 if sign < 0 else 8.0, x + 0.7, 9 + i * 3, 8.0 if sign < 0 else 9.0, tex)
        for i in range(4):
            x = 8 + sign * (0.6 + i * 0.9)
            m.box(x - 0.6, 5 - i * 2.5, 7.0 if sign < 0 else 8.0, x + 0.6, 7.5 - i * 2.5, 8.0 if sign < 0 else 9.0, rubber)
        m.arc(8 + sign * 4.2, -4, 2.6, 0, 360, 1.0, 1.4, rubber)
    m.box(6.6, 20, 6.6, 9.4, 24, 9.4, steel)
    m.arc(8, 26, 3.0, 0, 360, 1.0, 1.4, brass)
    m.box(7.4, 23, 6.4, 8.6, 27, 9.6, ink)


@model('numbered_abacus', grip=(8, 0), motion='staff')
def abacus(m):
    """An abacus on a pole: a wooden frame with five rods and a pair of beads on each, every pair pushed to a different place. One bead glows."""
    haft(m, -10, 14, 1.5, 'wood_birch', brass, [(-9, -6)], cap=brass)
    m.box(1.4, 14, 7, 14.6, 15.6, 9, 'wood_dark_oak')
    m.box(1.4, 30, 7, 14.6, 31.6, 9, 'wood_dark_oak')
    m.box(1.4, 14, 7, 3, 31.6, 9, 'wood_dark_oak')
    m.box(13, 14, 7, 14.6, 31.6, 9, 'wood_dark_oak')
    for r in range(5):
        y = 17.5 + r * 2.9
        m.box(3, y, 7.7, 13, y + 0.4, 8.3, brass)
        left = (r * 3) % 7
        for b in range(2):
            x = 3.4 + left * 0.9 + b * 1.7
            m.box(x, y - 0.8, 7.2, x + 1.5, y + 1.2, 8.8, glow if (r, b) == (2, 1) else redm)


@model('numbered_pointer', grip=(8, 6), motion='polearm')
def pointer(m):
    """A teacher's pointer: a slim pale rod with a cork grip and a small carved hand on the end with one finger out."""
    m.box(7, -8, 7, 9, 2, 9, 'wood_dark_oak')
    m.rod(8, 2, 26, 1.0, buff)
    for y in (6, 11, 16, 21):
        m.rod(8, y, y + 0.7, 1.7, ink)
    m.box(6.4, 26, 6.8, 9.6, 29, 9.2, buff)
    m.box(8.4, 28, 7.2, 9.4, 31.5, 8.8, buff)
    m.box(6.4, 28, 7.2, 8.2, 29.4, 8.8, buff)
    m.box(6.6, 25.4, 6.6, 9.4, 26.2, 9.4, redm)


pickaxe('numbered_notch_pick', 'steel', 'wood_birch', slate, accent=chalkm, length=22, style='mattock')
toolaxe('numbered_marking_axe', 'steel', 'wood_birch', redm, accent=buff, length=21, style='broad')
shovel('numbered_post_spade', steel, 'wood_birch', slate, length=24, style='scoop')
hoe('numbered_row_hoe', 'steel', 'wood_dark_oak', slate, length=24, style='scythe')
fishing_rod('numbered_line_rod', 'wood_bamboo', brass, redm, accent=chalkm, length=36, style='reel')


@model('numbered_spare_tag', kind='block')
def spare_tag(m):
    m.box(4, 1, 7, 12, 11, 8.6, buff)
    m.box(4, 11, 7, 12, 13, 8.6, buff)
    m.box(6.8, 11.4, 6.8, 9.2, 12.8, 8.8, ink)
    m.box(7.7, 12.8, 7.2, 8.3, 15, 7.8, redm)
    m.box(5, 4, 8.6, 11, 8, 8.9, chalkm)
    m.box(6.4, 5, 8.9, 7.4, 7.2, 9.1, ink)
    m.box(8.6, 5, 8.9, 9.6, 7.2, 9.1, ink)


@model('numbered_loose_tally', kind='block')
def loose_tally(m):
    for i in range(4):
        m.box(4 + i * 1.8, 1, 7, 5 + i * 1.8, 13, 8.2, 'wood_birch')
    for i in range(7):
        m.box(3.4 + i * 1.2, 5 + i * 1.0, 8.2, 4.4 + i * 1.2, 6 + i * 1.0, 8.6, redm)
    m.box(3, 6, 6.6, 12, 7, 7.0, redm)


@model('numbered_hand_counter', kind='block')
def hand_counter(m):
    m.box(3.5, 2, 5, 12.5, 12, 11, steel)
    m.box(4.2, 8, 4.8, 11.8, 11, 5.2, ink)
    for i in range(4):
        m.box(4.6 + i * 1.8, 8.4, 4.6, 6.0 + i * 1.8, 10.6, 5.0, chalkm)
    m.cone(8, 12, 14, 2.2, 1.9, brass, steps=1, facets=10)
    m.cone(8, 14, 15.2, 1.7, 1.7, redm, steps=1, facets=10)
    m.arc(8, 1.5, 3.2, 180, 360, 0.9, 1.0, brass)
    m.box(7.6, 4, 4.6, 8.4, 6, 5.0, brass)


@model('numbered_tagged_helmet', kind='worn', gui=ICON_VIEW)
def tagged_helmet(m):
    """A tall flat-topped clerk's cap in buff with a slate band and a brim, an enamel number plate on the front and a tag on a string over each ear."""
    m.box(0.6, 2.6, 0.6, 15.4, 5.4, 15.4, slate)
    m.box(1.8, 5.4, 1.8, 14.2, 12, 14.2, buff)
    m.box(1.2, 12, 1.2, 14.8, 13, 14.8, slate)
    m.box(1.4, 5.2, 0.0, 14.6, 6.4, 1.2, slate)
    m.box(4.8, 6.4, 0.0, 11.2, 10.4, 0.8, chalkm)
    m.box(5.8, 7.2, -0.1, 6.8, 9.6, 0.2, ink)
    m.box(9.2, 7.2, -0.1, 10.2, 9.6, 0.2, ink)
    for x in (-1.0, 15.0):
        m.box(x, -1.5, 5.6, x + 2, 3.4, 9.6, buff)
        m.box(x + 0.6, 2.2, 6.6, x + 1.4, 4.6, 7.2, redm)
        m.box(x + 0.4, -0.5, 5.4, x + 1.6, 1.5, 5.7, ink)


@model('numbered_tagged_chestplate', kind='worn', gui=ICON_VIEW)
def tagged_chestplate(m):
    """A slate tally board across the chest with four bars and a stroke in chalk, under a collar of tags and with a tag hung from each shoulder strap."""
    m.box(3.6, 2.6, 5.0, 12.4, 13, 10.6, buff)
    m.box(4.2, 3.4, 4.6, 11.8, 11.6, 5.2, slate)
    for i in range(4):
        m.box(4.8 + i * 1.7, 4.2, 4.4, 5.3 + i * 1.7, 10.6, 4.7, chalkm)
    for i in range(7):
        m.box(4.4 + i * 1.0, 4.4 + i * 0.8, 4.2, 5.2 + i * 1.0, 5.0 + i * 0.8, 4.5, chalkm)
    m.box(3.4, 12.6, 4.6, 12.6, 14.2, 11.0, slate)
    for x0, x1 in ((0.4, 4.0), (12.0, 15.6)):
        m.box(x0, 10.6, 4.8, x1, 12.4, 11.2, buff)
        m.box(x0 + 0.8, 7.4, 6.4, x1 - 0.8, 10.6, 6.8, buff)
        m.box(x0 + 1.5, 10.2, 6.2, x1 - 1.5, 11.0, 6.5, redm)
    m.box(5.6, 1.2, 5.0, 10.4, 3.0, 5.4, buff)


icons('numbered_tagged', pieces=('leggings', 'boots'), main=buff, trim=slate, dark=ink, accent=redm, lit=chalkm, legs='kilt', boots='tall')


@armor('numbered_tagged')
def tagged(s):
    """A clerk's cap and a slate tally board over a coat of luggage tags, a tag skirt and tall boots, and across the back a spread of tags on strings like feathers."""
    s.ramp('tag', ['FFF4C8', 'E8D8A0', 'C0AC70', '8A7848'], 'TtuU')
    s.ramp('slate', ['6A7E98', '4A5E78', '34465C', '1E2A3A'], 'SsdD')
    s.ramp('chalk', ['FFFFFF', 'E4E4DC', 'B4B4AC'], 'WwX')
    s.ramp('red', ['E8725A', 'C8503C', '8A3226'], 'RrQ')
    s.dot('K', 0x20262E)

    def stripe(width, rows, a, b, string='r'):
        out = []
        for i in range(rows):
            if i % 4 == 3:
                out.append(string * width)
            else:
                out.append((a if i % 2 == 0 else b) * width)
        return out

    h = s.head
    h.shade('tag')
    h.map('f', ['TtTttTtu', 'SsSSssSd', 'tKWWKWWu', 'tKKKKKKu', 'tTtttTtu', 'TtTttTtu', 'RrRrrRrQ', 'uUuUUuUU'])
    for face in 'rlb':
        h.map(face, ['TtTttTtu', 'SsSSssSd', 'TtttttTu', 'tTtttTtu', 'TtTttTtu', 'TtttttTu', 'RrRrrRrQ', 'uUuUUuUU'])
    h.map('t', ['SsssssSd', 'StTttTsd', 'StTttTsd', 'StTttTsd', 'StTttTsd', 'StTttTsd', 'StTttTsd', 'dDDDDDDd'])
    s.hat.map('f', ['........', '........', '........', '........', '........', '........', '........', '........'])
    for face in 'rl':
        s.hat.map(face, ['........', '........', 'TT......', 'TtR.....', 'TWt.....', 'tTt.....', '........', '........'])
    s.hat.map('b', ['........', '........', '........', '........', '........', '........', '........', '........'])

    b = s.body
    b.shade('tag')
    board = ['TtTttTtu', 'SsSSssSd']
    for y in range(8):
        row = ['S' if (x + y) % 3 else 's' for x in range(8)]
        for bx in (1, 3, 5):
            row[bx] = 'W'
        row[7 - y] = 'w'
        board.append(''.join(row))
    board += ['SsSSssSd', 'dDdDDdDD']
    b.map('f', board)
    b.map('b', stripe(8, 12, 'T', 't') + [])
    for face in 'rl':
        b.map(face, ['TtTt', 'SssD', 'TtuU', 'TtuU', 'RrrQ', 'TtuU', 'tTuU', 'RrrQ', 'TtuU', 'TtuU', 'SssD', 'dDDD'])
    b.map('t', ['TtttttTu', 'TtSSssTu', 'TtSSssTu', 'uUUUUUUu'])
    a = s.arm
    a.shade('tag')
    for face in 'frbl':
        a.map(face, ['SssD', 'SssD', 'TtuU', 'TtuU', 'RrrQ', 'TtuU', 'tTuU', 'RrrQ', 'TtuU', 'TtuU', 'SssD', 'dDDD'])
    a.map('t', ['SssD', 'SssD', 'SssD', 'dDDd'])
    w = s.waist
    w.shade('tag')
    for face in 'fb':
        w.map(face, ['SsSSssSd', 'TtuUTtuU', 'RrrQRrrQ', 'TtuUTtuU', 'tTuUtTuU', 'uUuUUuUU'], y=6)
    for face in 'rl':
        w.map(face, ['SssD', 'TtuU', 'RrrQ', 'TtuU', 'tTuU', 'uUUu'], y=6)
    g = s.leg
    g.shade('slate')
    for face in 'frbl':
        g.map(face, ['SsSd', 'sWsd', 'SsSd', 'SWWd', 'SsSd', 'sWsd', 'SsSd', 'SWsd', 'SsSd', 'TtuU', 'RrrQ', 'dDDD'])
    f = s.foot
    f.shade('tag')
    for face in 'frbl':
        f.map(face, ['TtuU', 'tTuU', 'TtuU', 'RrrQ', 'uUuU', 'dDDD'], y=6)
    f.map('f', ['TtuU', 'tWWu', 'TtuU', 'RrrQ', 'uUuU', 'dDDD'], y=6)
    f.map('u', ['dDDd', 'DddD', 'DddD', 'dDDd'])

    lens = [19, 13, 17, 11, 19, 12, 16, 14, 18, 10]
    copykit.armor_tool.WING_SHAPES['tags'] = [''.join('#' if (y < 3 or y < lens[x]) else '.' for x in range(10)) for y in range(20)]
    wings(s, 'tag', 'tags', lining='slate', edge='red')
    k = s.wing
    for x in range(10):
        for y in range(3, lens[x]):
            if y >= lens[x] - 4 and x % 2 == 0:
                k.put('b', x, y, 'W' if y == lens[x] - 3 else 'K')
            elif y == 5 + x % 3:
                k.put('b', x, y, 'R')


# Who is still out there.

@humanoid('numbered_tagged')
def tagged_mob(s):
    """Somebody tagged all over: a tag on every limb, a number on the chest and a blank face with two dark eyes. The tags have been moved about."""
    s.ramp('tag', ['FFF4C8', 'E8D8A0', 'C0AC70', '8A7848'], 'TtuU')
    s.ramp('red', ['E8725A', 'C8503C', '8A3226'], 'RrQ')
    s.ramp('skin', ['E4E0D4', 'C4C0B4', '9C988C'], 'HhJ')
    s.cover('skin')
    s.body.rect('f', 0, 1, 8, 12, 'T').rect('f', 1, 3, 4, 6, 't').rect('f', 5, 6, 8, 9, 'U').vline('f', 4, 0, 12, 'R')
    s.arm.shade('tag', tone=1)
    s.arm.rect('f', 0, 4, 4, 5, 'R').rect('b', 0, 4, 4, 5, 'R')
    s.leg.shade('skin', tone=1)
    s.leg.rect('f', 0, 5, 4, 8, 'T').rect('b', 0, 5, 4, 8, 'T')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 5, 'U').rect('f', 5, 3, 7, 5, 'U').hline('f', 6, 2, 6, 'h')
    k = s.kit
    k.at(-4.6, 3.2, 1.4, 1.6, 2.4, 0.3, 'E8D8A0')
    k.at(4.8, 5.6, 1.4, 1.6, 2.4, 0.3, 'E8D8A0')
    k.at(0.6, -3.0, 1.4, 1.6, 2.4, 0.3, 'E8D8A0')
    k.at(0, 7.2, 0, 8.2, 0.7, 8.2, '8A7848')


@humanoid('numbered_spare')
def spare_mob(s):
    """A chalk white skeleton with one arm too many: a spare arm folded across its chest, and a ring of tags round the neck."""
    s.ramp('bone', ['FFFFFF', 'E8E8E0', 'BCBCB4', '8C8C84'], 'BbcC')
    s.ramp('tag', ['FFF4C8', 'E8D8A0', 'C0AC70', '8A7848'], 'TtuU')
    s.cover('bone')
    s.body.rect('f', 0, 3, 8, 4, 'c').rect('f', 0, 6, 8, 7, 'c').vline('f', 4, 0, 12, 'C')
    s.arm.shade('bone', tone=1)
    s.leg.shade('bone', tone=2)
    s.head.shade('bone')
    s.head.rect('f', 1, 3, 3, 5, 'C').rect('f', 5, 3, 7, 5, 'C').hline('f', 6, 2, 6, 'c')
    k = s.kit
    k.at(0, 7.0, 0, 7.6, 0.5, 7.6, 'E8D8A0')
    k.at(-1.6, 3.4, 2.2, 5.6, 1.2, 1.2, 'E8E8E0', rot=('z', 20))
    k.at(1.6, 3.0, 2.2, 5.6, 1.2, 1.2, 'E8E8E0', rot=('z', -20))


@humanoid('numbered_one_more')
def one_more_mob(s):
    """The one more: a person in plain grey with no face at all and a third arm growing out of the back. It stands a little closer than it should."""
    s.ramp('grey', ['E0E0DC', 'BEBEBA', '9A9A96', '72726E'], 'GgjJ')
    s.cover('grey')
    s.body.rect('f', 2, 2, 6, 3, 'g').vline('f', 4, 3, 12, 'j')
    s.arm.shade('grey', tone=1)
    s.leg.shade('grey', tone=2)
    s.head.shade('grey')
    s.head.rect('f', 1, 1, 7, 7, 'G')
    k = s.kit
    k.at(2.4, 5.6, -2.4, 1.8, 6.4, 1.8, 'BEBEBA', rot=('z', -14))


@humanoid('numbered_census')
def census_mob(s):
    """The one who counted the room: a slate suit, a white collar, a red tie and a clipboard held out in front that has been written on every line."""
    s.ramp('suit', ['6A7E98', '4A5E78', '34465C', '1E2A3A'], 'SsdD')
    s.ramp('skin', ['DCC8B0', 'B8A48C', '8C7C68'], 'HhJ')
    s.ramp('red', ['E8725A', 'C8503C', '8A3226'], 'RrQ')
    s.cover('suit')
    s.body.rect('f', 3, 0, 5, 3, 'H').vline('f', 4, 1, 8, 'R').rect('f', 3, 8, 5, 9, 'D')
    s.arm.shade('suit', tone=1)
    s.leg.shade('suit', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.6, 0, 9.6, 0.8, 9.6, '34465C')
    k.at(0, 5.6, 0, 6.4, 1.6, 6.4, '34465C')
    k.at(-4.6, 2.6, 2.8, 3.6, 4.4, 0.5, 'C0AC70')
    k.at(-4.6, 2.6, 3.1, 2.8, 3.6, 0.2, 'FFFFFF')


# The places are drawn in places_numbered.py.

import places_numbered  # noqa: E402

places_numbered.draw(c)
