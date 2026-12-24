"""Copy F4, Smile Please: one group, posed, E-4. Everything holds still for a photograph that is never taken. Ground in cream paper and grey mount card, a sepia sky, a lens that turns over each patch of land."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f4')
c.world(sky=0xD9CBA8, fog=0xE6DABC, clouds=0xF4EEDC, cloud_height=260, fog_end=300, sun_at=70, daylight=0.92, stars=0.0, sunlight=0xFFF1CC, light=0x3E382C,
        music='minecraft:music.game', particle='white_ash', chance=0.003)
c.biome('group_rows', grass=0xD8CDB0, water=0x9CB4B8, sky=0xD9CBA8, fog=0xE6DABC, particle='white_ash', chance=0.004, temp=0.6)
c.biome('lean_wood', grass=0xA8A878, foliage=0xB8B88A, water=0x8CA8A8, sky=0xD4C8A4, fog=0xE0D4B4, particle='white_ash', chance=0.003, temp=0.6)
c.biome('bend_water', grass=0xC8C8A8, water=0x88A8B4, sky=0xDCD0B0, fog=0xE8E0C8, particle='cloud', chance=0.002, temp=0.5)
c.biome('held_breath', grass=0xB8AC8C, water=0x8AA0A4, sky=0xC8BC9C, fog=0xD4C8A8, fog_end=210, particle='ash', chance=0.004, temp=0.5)

c.ground('smileplease_albumen', 'paper', 0xE6DAB8, accent=0xCDBE96, second=0xF6EED6)
c.ground('smileplease_gloss', 'plate', 0xC8C0AC, accent=0xA8A08C, second=0xE8E2D2)
c.ground('smileplease_mount', 'plain', 0x6E6A60, accent=0x58544A, second=0x84807A)
c.ground('smileplease_backdrop', 'weave', 0x8C9C98, accent=0x6E807C, second=0xA8B6B0)
c.ore('smileplease_shutterbrass', 0xD8B050, 'ring', 'lump', 'disc', host='smileplease_mount')
c.ore('smileplease_smilestone', 0xF2E8D0, 'hook', 'curl', 'gem', host='smileplease_albumen')
c.ore('smileplease_posegold', 0xF0C840, 'bar', 'block', 'ingot', host='smileplease_backdrop')
c.ore('smileplease_squintite', 0xB89CD8, 'eye', 'twins', 'drop', host='smileplease_gloss')


def print_rows():
    """A photograph with a white border and a back row of tall figures just out of focus."""
    inner = ['gggggggg', 'gkgkgkgk', 'gkgkgkgk', 'gkgkgkgk', 'ggkggkgg', 'gggggggg']
    rows = ['', '', '.' + '2' * 11 + '3']
    rows += ['.21' + r + '13' for r in inner]
    rows += ['.2' + '1' * 9 + '1' + '3', '.' + '3' * 11 + '4']
    return rows


c.icon('smileplease_blurred_print', 0xEAE0C4, print_rows(), g=0x9C9484, k=0x4A4438)
c.food('smileplease_picnic_roll', 'loaf', 0xD8B878, a=0xF0D8A0, b=0x9C7440, c=0x6A4A28)
c.food('smileplease_pink_lemonade', 'flask', 0xF4B8C0, a=0xF8C8D0, b=0xFFFFFF, c=0xD08090)

gilt = c.mat('cf04_gilt', 'metal', 0xD8B450)
brass = c.mat('cf04_brass', 'metal', 0xB8964A)
suit = c.mat('cf04_suit', 'cloth', 0x7A7266)
dark = c.mat('cf04_dark', 'satin', 0x2A2620)
paper = c.mat('cf04_paper', 'cloth', 0xEAE0C4)
skin = c.mat('cf04_skin', 'satin', 0xDCBC94)
red = c.mat('cf04_red', 'enamel', 0xA82828)
glassm = c.mat('cf04_glass', 'crystal', 0xE4F0F0)
flash = c.mat('cf04_flash', 'energy', 0xFFFFFF)


@model('smileplease_cane', grip=(8, 1))
def cane(m):
    """A swordstick: a dark cane with a gilt crook and a thin blade drawn from it, with a small picture frame for a guard."""
    haft(m, -9, 12, 1.5, 'wood_dark_oak', gilt, [(-8, -3)], cap=gilt, bands=(4,), band=gilt)
    m.arc(8, -11, 2.4, 0, 300, 0.9, 1.2, gilt)
    for i in range(18):
        w = max(0.25, 0.95 * (1 - (i / 18) ** 1.5))
        m.box(8 - w, 12 + i, 7.3, 8 + w, 13 + i, 8.7, 'steel')
    m.box(7.7, 13, 7.1, 8.3, 28, 7.3, glassm)
    m.box(4, 14.2, 6.9, 12, 15.4, 9.1, gilt)
    m.box(4, 10.8, 6.9, 12, 12, 9.1, gilt)
    m.box(4, 10.8, 6.9, 5.2, 15.4, 9.1, gilt)
    m.box(10.8, 10.8, 6.9, 12, 15.4, 9.1, gilt)
    m.box(3, 12, 7.3, 4, 14, 8.7, red)
    m.box(12, 12, 7.3, 13, 14, 8.7, red)


@model('smileplease_shutter_knife', grip=(8, 1), motion='dagger')
def shutter_knife(m):
    """A knife whose blade is a stack of iris leaves, each a little out of line with the one below, closing to a point."""
    haft(m, -6, 3, 1.6, 'wood_dark_oak', paper, [(-5, 0)], cap=gilt)
    m.box(5, 3, 7, 11, 4.6, 9, gilt)
    for i in range(7):
        off = (i % 2) * 0.9 - 0.45
        w = 1.5 - i * 0.12
        m.box(8 - w + off, 4.6 + i * 3, 7.2, 8 + w + off, 8.2 + i * 3, 8.8, 'steel' if i % 2 else brass)
    m.cone(8, 25.6, 31, 0.9, 0.1, 'steel', steps=3)
    m.box(7.5, 5, 8.7, 8.5, 25, 8.9, flash, glow=True)


@model('smileplease_tripod', grip=(8, 6), motion='polearm')
def tripod(m):
    """A tripod for a spear: three splayed legs, a long barrel with a glass eye and a spike of light above it."""
    m.cone(8, -10, 6, 6.4, 1.1, brass, steps=5, facets=3)
    m.rod(8, 6, 11, 2.0, dark)
    m.rod(8, 11, 22, 3.4, dark)
    m.rod(8, 22, 24, 4.2, gilt)
    m.rod(8, 24, 25, 3.0, glassm)
    m.rod(8, 14, 15, 3.8, gilt)
    m.box(7.4, 11, 9.4, 8.6, 20, 9.9, paper)
    m.cone(8, 25, 31, 1.5, 0.1, flash, steps=4)
    m.box(7.3, 25.4, 7.3, 8.7, 28, 8.7, flash, glow=True)


@model('smileplease_crop_axe', grip=(8, 0), motion='axe')
def crop_axe(m):
    """A cropping axe: the blade is an L of steel, the two crop marks that go on the corner of a photograph, with a clamp at the haft."""
    haft(m, -8, 16, 1.8, 'wood_dark_oak', paper, [(-7, -3), (6, 9)], cap=gilt)
    m.box(6.4, 15, 6.8, 9.6, 18, 9.2, gilt)
    m.box(9, 16, 7, 11.4, 29, 9, 'steel')
    m.box(9, 26.6, 7, 20, 29, 9, 'steel')
    m.box(11.4, 17, 7.5, 12, 26, 8.5, glassm)
    m.box(12, 27, 7.5, 19, 27.6, 8.5, glassm)
    m.box(11.4, 24, 7.4, 12.6, 26.6, 8.6, gilt)
    m.box(4, 18, 7, 6.4, 24, 9, 'steel')
    m.box(4, 22, 7, 8, 24, 9, 'steel')
    m.mirror_x()


@model('smileplease_light_meter', grip=(8, 0), motion='staff')
def light_meter(m):
    """A light meter on a staff: a round dial with a needle in a brass ring and a small bulb above it."""
    haft(m, -10, 16, 1.5, 'wood_dark_oak', paper, [(-9, -5)], cap=gilt)
    for dy in range(-5, 6):
        w = math.sqrt(max(0.0, 30 - dy * dy))
        m.box(8 - w, 22 + dy, 7.5, 8 + w, 23 + dy, 8.3, paper)
    m.arc(8, 22.5, 6.0, 0, 360, 1.2, 2.2, brass)
    m.box(7.7, 22, 7.9, 8.3, 27.4, 8.7, red)
    m.box(7.2, 21.4, 7.7, 8.8, 23, 8.9, dark)
    m.box(7.2, 29.6, 7.2, 8.8, 31.4, 8.8, flash, glow=True)
    m.box(6.8, 28.6, 6.8, 9.2, 29.6, 9.2, gilt)


pickaxe('smileplease_flash_pick', 'steel', 'wood_dark_oak', gilt, accent=paper, length=22, style='mattock')
toolaxe('smileplease_trimmer', 'steel', 'wood_dark_oak', brass, accent=paper, length=21, style='broad')
shovel('smileplease_bucket_spade', brass, 'wood_dark_oak', gilt, length=24, style='scoop')
hoe('smileplease_dust_hoe', 'steel', 'wood_dark_oak', paper, length=26, style='scythe')
fishing_rod('smileplease_cable_rod', 'wood_bamboo', dark, gilt, accent=red, length=36, style='reel')


@model('smileplease_name_card', kind='block')
def name_card(m):
    m.box(3, 1, 7.2, 13, 14, 8.6, gilt)
    m.box(3.6, 1.6, 6.9, 12.4, 13.4, 7.4, paper)
    m.box(5, 10, 6.8, 11, 10.8, 7.1, dark)
    m.box(5, 8, 6.8, 9.5, 8.8, 7.1, dark)
    m.box(5, 6, 6.8, 10, 6.8, 7.1, dark)
    m.box(4.2, 2.2, 6.8, 6, 4, 7.1, red)


@model('smileplease_good_side', kind='block')
def good_side(m):
    m.box(7.2, 0, 7.2, 8.8, 6, 8.8, dark)
    m.box(6.4, 5, 6.8, 9.6, 6.6, 9.2, gilt)
    m.arc(8, 11.5, 5.4, 0, 360, 0.9, 1.5, gilt)
    for dy in range(-4, 5):
        w = math.sqrt(max(0.0, 20 - dy * dy))
        m.box(8 - w, 11.5 + dy, 7.4, 8 + w, 12.5 + dy, 8.2, glassm)


@model('smileplease_self_timer', kind='block')
def self_timer(m):
    m.cone(8, 1, 10, 5.8, 5.8, paper, steps=1, facets=16)
    m.cone(8, 10, 11, 6.3, 6.3, gilt, steps=1, facets=16)
    m.box(6.8, 11, 6.8, 9.2, 13.4, 9.2, red)
    m.box(7.6, 10.4, 8, 8.4, 11.2, 12, dark)
    for sx, sz in ((2.4, 8), (13.6, 8), (8, 2.4), (8, 13.6)):
        m.box(sx - 0.4, 10.4, sz - 0.4, sx + 0.4, 11.4, sz + 0.4, dark)
    m.box(7.4, 3, 2.2, 8.6, 4.4, 3.4, flash, glow=True)


@model('smileplease_sunday_helmet', kind='worn', gui=ICON_VIEW)
def sunday_helmet(m):
    """A picture frame worn round the head: four bars of gilt with a corner on each and a crest on top, a window cut in the middle where a fixed smile looks out."""
    m.box(0, 2.6, 0, 16, 5.2, 3.2, gilt)
    m.box(0, 15.6, 0, 16, 18.2, 3.2, gilt)
    m.box(0, 2.6, 0, 2.6, 18.2, 3.2, gilt)
    m.box(13.4, 2.6, 0, 16, 18.2, 3.2, gilt)
    for x0, y0 in ((-0.6, 2), (14.2, 2), (-0.6, 16.4), (14.2, 16.4)):
        m.box(x0, y0, -0.4, x0 + 2.4, y0 + 2.4, 3.6, brass)
    m.box(2.6, 5.2, 0.8, 13.4, 15.6, 1.2, paper)
    m.box(3.6, 10.6, 0.5, 6, 12.2, 0.9, dark)
    m.box(10, 10.6, 0.5, 12.4, 12.2, 0.9, dark)
    m.box(4.6, 7, 0.5, 11.4, 7.8, 0.9, dark)
    m.box(3.8, 7.8, 0.5, 4.8, 8.8, 0.9, dark)
    m.box(11.2, 7.8, 0.5, 12.2, 8.8, 0.9, dark)
    m.box(5.4, 18.2, 0, 10.6, 20.4, 3.2, gilt)
    m.box(7, 20.4, 0.6, 9, 22, 2.6, brass)
    m.box(0.6, 2.6, 3.2, 2.6, 15.6, 15.6, suit)
    m.box(13.4, 2.6, 3.2, 15.4, 15.6, 15.6, suit)
    m.box(0.6, 13.6, 3.2, 15.4, 15.6, 15.6, suit)


@model('smileplease_sunday_chestplate', kind='worn', gui=ICON_VIEW)
def sunday_chestplate(m):
    """A stiff jacket with a white shirt and a red tie, square shoulders and a second picture frame hung round the shoulders like a collar."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, suit)
    m.box(6.2, 4, 5.1, 9.8, 12.6, 5.5, paper)
    m.box(7.4, 3.6, 4.9, 8.6, 9.8, 5.2, red)
    m.box(7.2, 9.6, 4.8, 8.8, 11, 5.3, red)
    m.box(0.4, 10.6, 4.8, 4.4, 12.4, 11.2, suit)
    m.box(11.6, 10.6, 4.8, 15.6, 12.4, 11.2, suit)
    m.box(-0.2, 2, 4.2, 16.2, 3.6, 5.6, gilt)
    m.box(-0.2, 12.4, 4.2, 16.2, 14, 5.6, gilt)
    m.box(-0.2, 2, 4.2, 1.4, 14, 5.6, gilt)
    m.box(14.6, 2, 4.2, 16.2, 14, 5.6, gilt)
    for x0, y0 in ((-0.8, 1.4), (14.2, 1.4), (-0.8, 12.2), (14.2, 12.2)):
        m.box(x0, y0, 3.9, x0 + 2.6, y0 + 2.4, 5.9, brass)
    m.box(4, 2.6, 5.2, 12, 4, 10.8, dark)


icons('smileplease_sunday', pieces=('leggings', 'boots'), main=suit, trim=gilt, dark=dark, accent=paper, lit=flash, legs='full', boots='shoes')


@armor('smileplease_sunday')
def sunday(s):
    """Best clothes gone stiff: a grey suit, a white shirt and a red tie, shoes that shine, and a gilt picture frame round a fixed smile and square shoulders."""
    s.ramp('frame', ['F8E49A', 'DDB84E', 'A8802A', '6C4A14'], 'GgJj')
    s.ramp('suit', ['9C9486', '7A7266', '58524A', '38342E'], 'MmNn')
    s.ramp('skin', ['F4DDBE', 'DCBC94', 'AC8A62'], 'PpQ')
    s.ramp('shirt', ['FFFFFF', 'E6E0D2', 'BDB6A4'], 'ZzX')
    s.dot('R', 0xA82828)
    s.dot('K', 0x2A2420)

    h = s.head
    h.shade('skin')
    h.map('f', ['NNNNNNNN', 'NpPPPPpN', 'PpKPPKpP', 'PPPPPPPP', 'PpPPPPpP', 'PKPPPPKP', 'PpKKKKpP', 'QQQQQQQQ'])
    h.map('r', ['NNNNNNNN', 'NNNNNNNN', 'PPNNNNNN', 'PPNNNNNN', 'PpNNNNNN', 'PPPNNNPP', 'PPPPPPPP', 'QQQQQQQQ'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN', 'PPPPPPPP', 'QQQQQQQQ'])
    h.map('t', ['NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN', 'NNNNNNNN'])
    s.hat.map('f', ['GgGGGGgJ', 'Gj....jJ', 'G......J', 'G......J', 'G......J', 'G......J', 'Gj....jJ', 'jJjjJJjJ'])
    for face in 'rlb':
        s.hat.map(face, ['GgGGGGgJ', 'gJgGgJgJ', 'GgGJJGgJ', 'gGgJgGgJ', 'GJgGgJGJ', 'gGgJGgJj', 'GgGJgGgJ', 'jJjjJJjJ'])
    s.hat.map('t', ['GgGGGGgJ', 'gJjGGjJj', 'GjGJJGjJ', 'gGJggJGj', 'GjJGGJjJ', 'gJjGGjJj', 'GgGJJGgJ', 'jJjjJJjJ'])

    b = s.body
    b.shade('suit')
    b.map('f', ['GgGGGGgJ', 'MmZzzZmM', 'MmZzRzmM', 'MmZzRzmM', 'MnZzRzmN', 'MnZzRzmN', 'mnZzRzmn', 'mnnZRZnm', 'mnnnRnnm', 'nnnJJnnn', 'MmMMmMmM', 'NnNNnNnN'])
    b.map('b', ['GgGGGGgJ', 'MmMmMMmM', 'MnMMmMnM', 'MmMmmMmM', 'MnMMmMnM', 'MmMmMMmM', 'MnMMmMnM', 'MmMmMMmM', 'MnMMmMnM', 'nnnJJnnn', 'MmMMmMmM', 'NnNNnNnN'])
    for face in 'rl':
        b.map(face, ['GgGJ', 'MmmN', 'MmmN', 'MmmN', 'MnnN', 'MmmN', 'MmmN', 'MnnN', 'MmmN', 'nJJn', 'MmmN', 'NnnN'])
    b.map('t', ['GgGGGGgJ', 'MmmmmmmN', 'MmmmmmmN', 'JjJJJJjJ'])
    a = s.arm
    a.shade('suit')
    for face in 'frbl':
        a.map(face, ['GgGJ', 'GgJj', 'MmmN', 'MmmN', 'MnnN', 'MmmN', 'MmmN', 'MnnN', 'MmmN', 'ZzzX', 'PppQ', 'PpQQ'])
    a.map('t', ['GgGJ', 'GggJ', 'GggJ', 'jJJj'])
    w = s.waist
    w.shade('suit')
    for face in 'fb':
        w.map(face, ['nnnJJnnn', 'MmMMmMmM', 'MmMMmMmM', 'NnNNnNnN', 'NnNNnNnN', 'nNnnNnNn'], y=6)
    for face in 'rl':
        w.map(face, ['nJJn', 'MmmN', 'MmmN', 'NnnN', 'NnnN', 'nNNn'], y=6)
    g = s.leg
    g.shade('suit')
    for face in 'frbl':
        g.map(face, ['MmmN', 'MmmN', 'MnmN', 'MmmN', 'MmmN', 'MmmN', 'MmmN', 'MnmN', 'MmmN', 'MmmN', 'NnnN', 'NnnN'])
    f = s.foot
    f.shade('suit')
    for face in 'rbl':
        f.map(face, ['NnnN', 'NnnN', 'NnnN', 'NnJN', 'nNNn', 'nnnn'], y=6)
    f.map('f', ['NnnN', 'NnnN', 'NnJN', 'NnnN', 'nNNn', 'nnnn'], y=6)
    f.map('u', ['nNNn', 'NnnN', 'NnnN', 'nNNn'])


# Who is still out there.

@humanoid('smileplease_smiler')
def smiler(s):
    """A man in his best suit with a smile held for much too long: a grey face, a white grin cut across it and a stiff collar."""
    s.ramp('suit', ['9C9486', '7A7266', '58524A', '38342E'], 'MmNn')
    s.ramp('skin', ['D8CCB8', 'B8AC98', '8C8270'], 'PpQ')
    s.ramp('shirt', ['FFFFFF', 'E6E0D2', 'BDB6A4'], 'ZzX')
    s.cover('suit')
    s.body.rect('f', 3, 1, 5, 9, 'Z').vline('f', 4, 2, 9, 'N')
    s.arm.shade('suit', tone=1)
    s.leg.shade('suit', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N').rect('f', 1, 5, 7, 6, 'Z').hline('f', 5, 1, 7, 'N')
    k = s.kit
    k.at(0, 4.4, 0, 8.6, 0.8, 8.6, '38342E')
    k.at(0, 5.0, 0, 6.2, 1.0, 6.2, '38342E')


@humanoid('smileplease_standin')
def standin(s):
    """A cut-out of a person on a stand: a flat board painted to look like somebody, with the stand showing at the back."""
    s.ramp('board', ['D8C8A4', 'B8A880', '8E8060', '68583C'], 'BbCc')
    s.ramp('paint', ['E8C8B0', 'C8A088', 'A07858'], 'FfH')
    s.cover('board')
    s.body.shade('board')
    s.body.rect('f', 2, 1, 6, 10, 'F').rect('f', 3, 2, 5, 4, 'c')
    s.arm.shade('board', tone=1)
    s.leg.shade('board', tone=2)
    s.head.shade('paint')
    s.head.rect('f', 1, 3, 3, 4, 'H').rect('f', 5, 3, 7, 4, 'H').hline('f', 6, 2, 6, 'H')
    k = s.kit
    k.at(0, 0, -2.4, 9, 11, 0.6, '8E8060')
    k.at(-3, -4, -2.8, 0.6, 6, 0.6, '68583C', rot=('x', 20))
    k.at(3, -4, -2.8, 0.6, 6, 0.6, '68583C', rot=('x', 20))


@humanoid('smileplease_blur')
def blur(s):
    """Somebody who moved during the exposure: pale and soft all over, with two ghost edges either side and no sharp line anywhere."""
    s.ramp('haze', ['F0ECE0', 'D4CEBE', 'B0AA98', '8C8674'], 'HhkK')
    s.cover('haze')
    for part in (s.body, s.arm, s.leg, s.head):
        part.shade('haze')
    s.body.rect('f', 1, 2, 3, 9, 'h').rect('f', 5, 2, 7, 9, 'h')
    s.head.rect('f', 1, 3, 3, 4, 'K').rect('f', 5, 3, 7, 4, 'K')
    k = s.kit
    k.at(-3.2, 0, 0, 1.2, 6, 5, 'D4CEBE')
    k.at(3.2, 0, 0, 1.2, 6, 5, 'D4CEBE')
    k.at(0, 1, 2.6, 7, 5, 0.6, 'D4CEBE')


@humanoid('smileplease_photographer')
def photographer(s):
    """The one who stayed to take it. A dark cloth over the head and shoulders, a brass lens on the front where the face should be and a flash held up in one hand."""
    s.ramp('cloth', ['5A5448', '423E34', '2E2A24', '1C1A16'], 'CcdD')
    s.ramp('skin', ['D8C0A8', 'B89C84', '8C7660'], 'HhJ')
    s.cover('cloth')
    s.body.shade('cloth')
    s.body.rect('f', 3, 1, 5, 9, 'D')
    s.arm.shade('cloth', tone=1)
    s.leg.shade('cloth', tone=2)
    s.head.shade('cloth')
    k = s.kit
    k.at(0, 0, 0, 9.6, 9.6, 9.6, '2E2A24')
    k.at(0, 0.4, 4.4, 5, 5, 3.4, 'B8964A')
    k.at(0, 0.4, 6.4, 3.4, 3.4, 0.8, 'E4F0F0')
    k.at(-5.4, -3, 2, 3, 2.4, 2, 'FFFFFF')


# Where they were. A floor is at y 0 and people stand at y 1.

COMMON = dict(albumen='cc:smileplease_albumen', gloss='cc:smileplease_gloss', mount='cc:smileplease_mount', back='cc:smileplease_backdrop', gilt='gold_block',
              frame='stripped_dark_oak_log[axis=y]', framex='stripped_dark_oak_log[axis=x]', framez='stripped_dark_oak_log[axis=z]', plank='dark_oak_planks',
              quartz='smooth_quartz', white='white_concrete', grey='light_gray_concrete', dark='gray_concrete', black='black_concrete', glass='glass', pane='glass_pane',
              frost='white_stained_glass', lamp='lantern', hang='lantern[hanging=true]', curtain='red_wool', velvet='red_concrete', carpet='red_carpet', carpetw='white_carpet',
              chair='dark_oak_stairs[facing=north]', chairs='dark_oak_stairs[facing=south]', slab='dark_oak_slab[type=bottom]', fence='dark_oak_fence', end='end_rod[facing=up]',
              shelf='chiseled_bookshelf[facing=south]', books='bookshelf', barrel='barrel[facing=up]', iron='iron_block', cream='white_terracotta', sand='smooth_sandstone',
              copper='copper_block', sheet='light_gray_wool')


def stands_row(b, x0, x1, step, y, z, yaw=180):
    for x in range(x0, x1 + 1, step):
        b.stand(x, y, z, yaw=yaw, look='plate')


def tripod_at(b, x, z, h=5):
    """Three legs and a box with a glass eye."""
    for dx, dz in ((-2, -2), (2, -2), (0, 2)):
        b.line((x + dx, 1, z + dz), (x, h, z), 'dark')
    b.fill(x - 1, h, z - 1, x + 1, h + 1, z + 1, 'black')
    b.set(x, h, z + 2, 'glass')
    b.set(x, h + 2, z, 'white')


studio = c.build('smileplease_studio', (31, 22, 25), 'the photographer\'s studio: a painted backdrop, two lamps on stands and a tripod set up to take a photograph of a group that never came', **COMMON)
studio.fill(0, 0, 0, 30, 0, 24, ['plank', 'plank', 'quartz', 'albumen'])
studio.walls(0, 1, 0, 30, 12, 24, ['mount', 'mount', 'grey'])
studio.fill(0, 13, 0, 30, 13, 24, ['plank', 'mount'])
studio.fill(9, 1, 24, 21, 11, 24, 'air')
studio.fill(2, 1, 1, 28, 10, 1, 'back')
studio.fill(2, 1, 1, 2, 10, 1, 'gilt').fill(28, 1, 1, 28, 10, 1, 'gilt').fill(2, 10, 1, 28, 10, 1, 'gilt')
for x in range(5, 27, 4):
    studio.fill(x, 4, 1, x + 1, 7, 1, ['grey', 'white'])
studio.fill(9, 1, 4, 21, 1, 8, 'quartz')
studio.fill(10, 2, 4, 20, 2, 4, 'slab')
stands_row(studio, 12, 18, 3, 2, 6)
for x in (6, 24):
    studio.line((x, 1, 15), (x, 8, 15), 'dark')
    studio.ball(x, 9, 15, 2.0, 'frost', hollow=0.5)
    studio.set(x, 9, 15, 'lamp')
    studio.fill(x - 1, 1, 14, x + 1, 1, 16, 'black')
tripod_at(studio, 15, 18)
studio.fill(3, 1, 4, 5, 4, 4, 'shelf').fill(3, 1, 20, 5, 4, 20, 'books').fill(25, 1, 20, 27, 3, 20, 'books')
for x in range(3, 29, 6):
    studio.set(x, 12, 12, 'hang')
studio.fill(24, 1, 5, 27, 1, 8, 'carpet')
studio.litter(2, 2, 28, 22, 'carpetw', 0.04).decay(0.05, roles=['mount', 'glass'], keep=3)
studio.loot(26, 1, 6, 'west').loot(4, 1, 18, 'east', kind='barrel')
studio.note(7, 1, 20, 'Studio Book', 'Sitting at ten. Family of eleven. Mother to be at the front. Father to be at the back and not to smile.',
            'They have all arrived. They are standing very well. We are waiting for the light to be right.', facing='south')

album = c.build('smileplease_album', (27, 16, 27), 'the family album open on a table the size of a field: every photograph is of the same group and in each one somebody is looking the other way', **COMMON)
album.fill(0, 0, 0, 26, 0, 26, ['quartz', 'quartz', 'albumen'])
album.walls(0, 1, 0, 26, 2, 26, ['plank', 'frame'])
album.fill(1, 1, 1, 12, 1, 25, ['quartz', 'albumen'])
album.fill(14, 1, 1, 25, 1, 25, ['quartz', 'albumen'])
album.fill(13, 1, 1, 13, 5, 25, 'frame')
for page, x0 in ((0, 2), (1, 15)):
    for row in range(3):
        for col in range(2):
            fx, fz = x0 + col * 5, 3 + row * 7
            album.fill(fx, 2, fz, fx + 4, 2, fz + 5, 'gilt')
            album.fill(fx + 1, 2, fz + 1, fx + 3, 2, fz + 4, ['back', 'gloss', 'mount', 'back'][(page + row + col) % 4])
            album.fill(fx + 1, 3, fz + 1, fx + 1, 3, fz + 1, 'grey')
            album.fill(fx + 2, 3, fz + 3, fx + 2, 4, fz + 3, 'white')
album.fill(5, 3, 20, 5, 9, 20, 'frame').fill(5, 9, 20, 9, 9, 20, 'gilt').fill(9, 3, 20, 9, 9, 20, 'frame')
album.fill(18, 3, 2, 18, 11, 2, 'frame').fill(18, 11, 2, 23, 11, 2, 'gilt').fill(23, 3, 2, 23, 11, 2, 'frame')
album.fill(6, 3, 21, 8, 8, 21, 'pane').fill(19, 3, 3, 22, 10, 3, 'pane')
album.stand(7, 3, 22, yaw=180, look='plate')
album.stand(20, 3, 4, yaw=180, look='plate')
for x, z in ((3, 3), (23, 3), (3, 23), (23, 23)):
    album.set(x, 3, z, 'lamp')
album.set(13, 6, 13, 'hang')
album.litter(2, 2, 24, 24, 'carpetw', 0.04).decay(0.05, roles=['quartz', 'pane'], keep=3)
album.loot(7, 2, 12, 'south').loot(20, 2, 12, 'west', kind='barrel')
album.note(11, 2, 21, 'Page Six', 'The same group again. Eleven of them. The fourth from the left has moved a little and been drawn over in pencil so that they have not.',
           'Page seven is the same group again. Page eight. We stopped turning at page forty. It was the same group.', facing='north')

chairs = c.build('smileplease_chairs', (35, 14, 21), 'rows of waiting chairs set out for a group that was told to sit: each row is a step higher than the one before and every chair has been pushed in', **COMMON)
chairs.fill(0, 0, 0, 34, 0, 20, ['albumen', 'plank', 'quartz'])
for row in range(4):
    z0 = 3 + row * 4
    chairs.fill(2, 1, z0 - 1, 32, row + 1, z0 + 2, ['plank', 'mount'])
    for x in range(4, 31, 3):
        chairs.set(x, row + 2, z0, 'chair' if row % 2 == 0 else 'chair')
        if (x + row) % 2 == 0:
            chairs.stand(x, row + 2, z0 + 1, yaw=180, look='plate') if (x + row) % 4 == 0 else None
chairs.fill(2, 1, 17, 32, 1, 19, 'carpet')
for x in (2, 32):
    chairs.fill(x, 1, 1, x, 11, 1, 'frame').fill(x, 1, 19, x, 11, 19, 'frame')
chairs.fill(2, 11, 1, 32, 11, 1, 'framex').fill(2, 11, 19, 32, 11, 19, 'framex')
chairs.fill(2, 12, 1, 32, 12, 19, 'slab')
for x in range(5, 31, 8):
    chairs.set(x, 10, 10, 'hang')
chairs.fill(14, 1, 18, 20, 3, 19, 'back')
chairs.fill(15, 1, 18, 19, 2, 18, 'air')
chairs.litter(2, 2, 32, 18, 'carpetw', 0.03).decay(0.05, roles=['plank', 'slab'], keep=3)
chairs.loot(3, 1, 18, 'east', kind='barrel').loot(31, 2, 17, 'west')
chairs.note(17, 1, 17, 'Seating', 'Front row seated. Second row seated. Third row standing on the chairs. Back row standing on the third row.',
            'Everyone is up. There is one chair left over at the end. It has been there since the first count and nobody has been able to say whose it is.', facing='north')

boss = c.build('smileplease_risers', (55, 22, 55), 'the risers where the back row stand: three steps of boards in an arc, a lens hung over the middle and a floor that is a photograph of a floor', **COMMON)
boss.fill(0, 0, 0, 54, 0, 54, ['plank', 'mount', 'quartz'])
for ring in range(26, 0, -1):
    role = ['albumen', 'gloss', 'albumen', 'back'][(ring // 3) % 4]
    boss.disc(27, 0, 27, ring, role)
boss.disc(27, 0, 27, 12, 'mount', inner=11)
boss.disc(27, 0, 27, 6, 'quartz')
for tier in range(3):
    for ang in range(200, 341, 3):
        r = 17 + tier * 3
        x, z = 27 + r * math.cos(math.radians(ang)), 27 + r * math.sin(math.radians(ang))
        for y in range(1, tier + 2):
            boss.set(x, y, z, 'plank' if y <= tier else 'slab')
for y in range(1, 5):
    boss.disc(27, y, 27, 26.4, ['mount', 'grey', 'gloss'], inner=25)
boss.disc(27, 5, 27, 26.6, 'gilt', inner=24.6)
for ang in range(0, 360, 30):
    px, pz = 27 + 25.6 * math.cos(math.radians(ang)), 27 + 25.6 * math.sin(math.radians(ang))
    for y in range(1, 15):
        boss.set(px, y, pz, 'frame')
    boss.set(px, 15, pz, 'gilt')
boss.disc(27, 19, 27, 15, 'gilt', inner=13.6)
boss.disc(27, 19, 27, 13.2, 'glass')
for ang in range(0, 360, 60):
    boss.line((27 + 14.4 * math.cos(math.radians(ang)), 19, 27 + 14.4 * math.sin(math.radians(ang))), (27, 21, 27), 'iron')
for ang in range(15, 360, 45):
    boss.set(27 + 24 * math.cos(math.radians(ang)), 4, 27 + 24 * math.sin(math.radians(ang)), 'lamp')
boss.fill(25, 1, 52, 29, 4, 54, 'air').fill(24, 1, 49, 30, 5, 49, 'mount').fill(24, 1, 50, 24, 5, 54, 'mount').fill(30, 1, 50, 30, 5, 54, 'mount').fill(24, 6, 49, 30, 6, 54, 'mount')
boss.fill(25, 1, 49, 29, 4, 51, 'air')
# The way down stands in the south gate. The others are for whoever comes to fight.
boss.ways(27, 27, (0, 180), 25, 27, 'gilt')
boss.set(26, 2, 53, 'lamp').set(28, 2, 53, 'lamp')
boss.litter(3, 3, 51, 51, 'carpetw', 0.02)
boss.loot(27, 1, 14, 'south').loot(41, 1, 28, 'west')
boss.note(27, 1, 41, 'Back Row Log', 'There is a row behind every group and it is always taller than it should be. It does not move while you look at it. We have all been looking at it.',
          'Turn the lens on them and they stop. Turn it away and they are nearer. Somebody has to keep it turned and nobody can keep it turned for long.', facing='north')
boss.lair((27, 1, 27), (27, 1, 52))

group = c.build('smileplease_the_group', (47, 26, 39), 'the group E-4 was making a photograph of: eleven people in their best clothes on three steps, held exactly as they were arranged, and nobody at the camera', **COMMON)
group.fill(0, 0, 0, 46, 0, 38, ['albumen', 'quartz', 'plank'])
group.fill(2, 1, 35, 44, 17, 36, 'back')
group.fill(2, 1, 35, 2, 17, 36, 'gilt').fill(44, 1, 35, 44, 17, 36, 'gilt').fill(2, 17, 35, 44, 17, 36, 'gilt')
for x in range(6, 42, 6):
    group.fill(x, 5, 35, x + 2, 12, 35, ['grey', 'white'])
for tier, z in enumerate((21, 26, 31)):
    group.fill(5, 1, z - 1, 41, tier + 1, z + 2, ['plank', 'mount'])
    for x in range(8 + tier * 2, 40 - tier * 2, 5):
        group.stand(x, tier + 2, z, yaw=180, look='plate')
tripod_at(group, 23, 6, h=6)
group.fill(20, 1, 3, 26, 1, 3, 'carpet')
for ang in range(0, 360, 45):
    group.set(23 + 4 * math.cos(math.radians(ang)), 1, 6 + 4 * math.sin(math.radians(ang)), 'lamp')
group.ball(23, 12, 6, 3.2, 'glass', hollow=1)
group.line((23, 17, 6), (23, 24, 6), 'iron')
group.fill(5, 1, 14, 5, 3, 16, 'books').fill(41, 1, 14, 41, 3, 16, 'books')
group.zone('subject', 4, 1, 19, 42, 8, 34)
group.litter(2, 2, 44, 36, 'carpetw', 0.03).decay(0.05, roles=['plank', 'back'], keep=3)
group.loot(10, 1, 10, 'south').loot(36, 1, 10, 'south', kind='barrel')
group.note(23, 1, 12, 'Subject Record', 'Copy F-4. Subject: one group, posed, E-4. Photograph not taken.',
           'The group were arranged by somebody in the copy above and asked to hold still. They are holding still. They have been asked a good many times since and we have not found who was asking.',
           'The camera was not loaded. We have checked. It has never been loaded. We do not know what was going to be taken.', facing='north')

gap = c.build('smileplease_the_gap', (35, 22, 31), 'the place in the middle of the group where somebody should be standing: the ring is cut clean out of the backdrop and the floor under it has never been stepped on', **COMMON)
gap.fill(0, 0, 0, 34, 0, 30, ['albumen', 'quartz', 'gloss'])
gap.fill(2, 1, 22, 32, 15, 23, 'back')
gap.fill(2, 1, 22, 2, 15, 23, 'gilt').fill(32, 1, 22, 32, 15, 23, 'gilt').fill(2, 15, 22, 32, 15, 23, 'gilt')
for ang in range(0, 360, 4):
    for r in (3.0, 3.6, 4.2):
        gap.set(17 + r * math.cos(math.radians(ang)), 6 + r * math.sin(math.radians(ang)), 22, 'air')
        gap.set(17 + r * math.cos(math.radians(ang)), 6 + r * math.sin(math.radians(ang)), 23, 'air')
for ang in range(0, 360, 30):
    gap.set(17 + 4.8 * math.cos(math.radians(ang)), 6 + 4.8 * math.sin(math.radians(ang)), 21, 'end')
gap.disc(17, 0, 14, 3.6, 'mount', inner=2.2)
gap.disc(17, 0, 14, 1.8, 'albumen')
for z, tier in ((11, 0), (16, 1)):
    gap.fill(4, 1, z - 1, 30, tier + 1, z + 2, ['plank', 'mount'])
for x in (6, 9, 12, 22, 25, 28):
    gap.stand(x, 2, 11, yaw=180, look='plate')
for x in (7, 11, 23, 27):
    gap.stand(x, 3, 16, yaw=180, look='plate')
gap.fill(15, 2, 11, 19, 3, 12, 'air')
gap.zone('thin', 12, 1, 8, 22, 9, 21)
for x in (3, 31):
    gap.set(x, 1, 3, 'lamp')
gap.litter(2, 2, 32, 20, 'carpetw', 0.03).decay(0.06, roles=['back', 'plank'], keep=3)
gap.loot(4, 1, 20, 'east', kind='barrel').loot(30, 1, 20, 'west')
gap.note(17, 1, 8, 'Gap', 'Eleven were arranged. Ten are standing. The twelfth place is the width of a doorway and nobody has been put in it.',
         'There is a ring cut in the backdrop behind it, exactly as wide. Whatever the next copy was made from came out of here. We have not found what it was.', facing='south')

post = c.build('smileplease_post', (23, 12, 19), 'the camp MFLUX left behind a dark curtain: a bed, a store and a bench, and a notice asking people to hold very still for the sake of the others', **COMMON)
post.use(bed='gray_bed[facing=north,part=foot]', bed2='gray_bed[facing=north,part=head]', bench='smithing_table', bench2='grindstone[face=floor,facing=north]', stool='dark_oak_stairs[facing=west]')
post.fill(0, 0, 0, 22, 0, 18, ['albumen', 'albumen', 'plank'])
post.walls(3, 1, 2, 19, 6, 15, ['curtain', 'curtain', 'velvet'])
post.fill(3, 7, 2, 19, 7, 15, ['curtain', 'velvet'])
post.fill(10, 1, 2, 12, 4, 2, 'air')
post.fill(5, 1, 14, 17, 1, 14, 'black')
post.fill(7, 1, 3, 9, 3, 3, 'frame').fill(7, 4, 3, 9, 4, 3, 'gilt')
post.set(5, 4, 3, 'pane').set(17, 4, 3, 'pane')
post.set(11, 6, 8, 'hang')
post.set(5, 1, 8, 'lamp').set(17, 1, 12, 'lamp')
post.fill(14, 1, 7, 16, 1, 9, 'carpet')
post.fill(5, 1, 5, 6, 1, 5, 'barrel').fill(5, 1, 7, 6, 1, 7, 'barrel').fill(5, 2, 5, 5, 2, 5, 'barrel')
post.set(16, 1, 12, 'bed').set(16, 1, 13, 'bed2')
post.set(14, 1, 4, 'bench').set(15, 1, 4, 'bench2').set(14, 1, 5, 'stool')
post.zone('post', 3, 1, 2, 19, 6, 15)
post.loot(6, 1, 10, 'east').loot(7, 1, 6, 'east', kind='barrel')
post.note(11, 1, 4, 'Field Post, F4', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
          'Do not move when the lens is on you. Do not move when it is not. If somebody says lovely, do not answer.', facing='south')
