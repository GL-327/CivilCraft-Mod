"""Copy E4, Flashbulb: one camera flash, held. White soft ground, hard black shadows to walk on, red eyes on everything."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e4')
c.world(sky=0xF2F4F8, fog=0xFFFFFF, clouds=0xFFFFFF, cloud_height=320, fog_end=300, sun_at=82, daylight=1.0, stars=0.0, sunlight=0xFFFFF0, light=0x585860,
        music='minecraft:music.game', particle='white_ash', chance=0.004)
c.biome('glare_flats', grass=0xF4F2EC, water=0xDDE6F2, sky=0xF2F4F8, fog=0xFFFFFF, particle='white_ash', chance=0.004, temp=0.6)
c.biome('caster_field', grass=0xEDEAE0, water=0xDDE6F2, sky=0xEEF0F6, fog=0xFAF8F4, particle='end_rod', chance=0.0015, temp=0.6)
c.biome('bloom_rings', grass=0xFFF1CE, water=0xE8E0C8, sky=0xFFFAEA, fog=0xFFFBEC, particle='white_ash', chance=0.005, temp=0.7)
c.biome('umbra_pits', grass=0xCFCFD8, water=0xBCC4D8, sky=0xE6E8F2, fog=0xEEF0F6, fog_end=220, particle='ash', chance=0.004, temp=0.5)

c.ground('flashbulb_glare', 'speckle', 0xF6F4EE, accent=0xE2DFD4, second=0xFFFFFF)
c.ground('flashbulb_umbra', 'crackle', 0x0C0C12, accent=0x262632, second=0x050508)
c.ground('flashbulb_bleach', 'strata', 0xDDD9CC, accent=0xC6C2B2, second=0xEEEADE)
c.ground('flashbulb_halo', 'bubbles', 0xFFE9A8, accent=0xFFD070)
c.ore('flashbulb_popglass', 0xBFE8F4, 'shard', 'shards', 'gem', host='flashbulb_bleach')
c.ore('flashbulb_shadowslate', 0x6C6C8C, 'bar', 'block', 'plate', host='flashbulb_umbra')
c.ore('flashbulb_glaresilver', 0x8CA8D4, 'star', 'flakes', 'star', host='flashbulb_bleach')
c.ore('flashbulb_redeye_garnet', 0xE0201C, 'eye', 'beads', 'drop', host='flashbulb_umbra')

lens = []
for y in range(13):
    row = ''
    for x in range(13):
        d = math.hypot(x - 6, y - 6)
        if d > 6.4:
            row += '.'
        elif d > 5.3:
            row += 'k'
        elif abs(x - 4) + abs(y - 4) <= 1:
            row += 'w'
        elif d <= 2.1:
            row += 'k'
        else:
            row += str(1 + min(4, int(d / 1.4)))
    lens.append(row)
c.icon('flashbulb_red_lens', 0xE0201C, lens, k=0x101014, w=0xFFFFFF)
c.food('flashbulb_pop_rocks', 'sweet', 0xF2E6D8, a=0xFF8A7A, b=0xBFE8F4, c=0x6A5A58)
c.food('flashbulb_dark_broth', 'bowl', 0x2A2A34, a=0x4A4A5C, b=0xA8A8C0, c=0x15151C)

dark = c.mat('ce04_dark', 'enamel', 0x15151C)
pale = c.mat('ce04_pale', 'enamel', 0xF4F2EC)
steel = c.mat('ce04_steel', 'metal', 0xB8BCC4)
red = c.mat('ce04_red', 'energy', 0xE0201C)
lamp = c.mat('ce04_lamp', 'energy', 0xFFF6D8)
glassm = c.mat('ce04_glass', 'crystal', 0xE8F0FF)
slate = c.mat('ce04_slate', 'satin', 0x44445A)
brassm = c.mat('ce04_brass', 'metal', 0xC8A24A)
greym = c.mat('ce04_grey', 'satin', 0x8A8A92)


@model('flashbulb_silhouette', grip=(8, 1))
def silhouette(m):
    """A blade with no thickness: a wide flat sheet of black with a white line down each edge and a red lens in the guard. From the side it is a hair."""
    haft(m, -8, 2, 1.4, 'wood_dark_oak', dark, [(-6, -2)], cap=red)
    m.box(4.2, 2, 7.3, 11.8, 3.6, 8.7, pale)
    m.box(7.1, 1.6, 7.0, 8.9, 3.8, 9.0, red, glow=True)
    m.box(5.4, 3.6, 7.7, 10.6, 28, 8.3, dark)
    m.box(5.2, 3.6, 7.6, 5.6, 28, 8.4, pale)
    m.box(10.4, 3.6, 7.6, 10.8, 28, 8.4, pale)
    m.box(6.4, 28, 7.7, 9.6, 30, 8.3, dark)
    m.box(7.2, 30, 7.7, 8.8, 32, 8.3, dark)
    m.box(7.7, 6, 7.2, 8.3, 20, 7.5, slate)


@model('flashbulb_red_eye_pen', grip=(8, 1), motion='dagger')
def red_eye_pen(m):
    """A pen torch held like a dagger: a white barrel with a black grip, a dish that flares at the end and a red lens in the middle of it."""
    m.rod(8, -5, 8, 2.2, pale)
    for y in (-3, 0, 3):
        m.rod(8, y, y + 1.2, 2.8, dark)
    m.cone(8, 8, 15, 1.4, 4.4, steel, steps=4, facets=10)
    m.cone(8, 12.5, 15.4, 1.0, 3.8, lamp, steps=2, facets=10)
    m.box(7.2, 12, 7.2, 8.8, 17, 8.8, red, glow=True)
    m.box(7.6, 17, 7.6, 8.4, 20, 8.4, dark)


@model('flashbulb_tripod', grip=(8, 6), motion='polearm')
def tripod(m):
    """One leg of a tripod: a telescoping pole in three sections with a clamp at each joint, three little feet and a mounting screw for a point."""
    for x0, x1 in ((4.2, 7.0), (9.0, 11.8)):
        m.box(x0, -9, 7.2, x1, -6, 8.8, steel)
    m.box(7.2, -9, 4.2, 8.8, -6, 7.0, steel)
    m.rod(8, -6, 6, 2.6, steel)
    m.rod(8, 6, 16, 2.0, pale)
    m.rod(8, 16, 24, 1.5, dark)
    for y in (6, 16):
        m.rod(8, y - 0.8, y + 0.8, 3.4, dark)
        m.box(10, y - 0.6, 7.2, 11.6, y + 0.6, 8.8, red, glow=True)
    m.box(6, 24, 6.4, 10, 25.4, 9.6, steel)
    m.cone(8, 25.4, 31, 1.5, 0.2, steel, steps=4)
    m.box(7.7, 25.4, 7.7, 8.3, 28, 8.3, lamp, glow=True)


@model('flashbulb_dark_slide', grip=(8, 0), motion='axe')
def dark_slide(m):
    """The cover for a plate, enlarged: a flat black rectangle for a head with a pull tab, a white edge down the cutting side and a plain wooden haft."""
    haft(m, -8, 14, 1.8, 'wood_dark_oak', dark, [(-7, -3)], cap=dark)
    m.box(5.6, 14, 7.0, 9.6, 17, 9.0, steel)
    m.box(4.0, 16, 7.5, 16, 30, 8.5, dark)
    m.box(15.4, 16, 7.4, 16.4, 30, 8.6, pale)
    m.box(4.0, 16, 7.4, 16.4, 16.8, 8.6, pale)
    m.box(7, 20, 7.4, 9, 26, 8.6, slate)
    m.box(1.6, 22, 7.7, 4.0, 24, 8.3, dark)
    m.box(10, 19, 7.4, 14, 20, 8.6, red, glow=True)


@model('flashbulb_flash_gun', grip=(8, -12), motion='staff')
def flash_gun(m):
    """A flash gun on a stick: a bracket, a big polished dish facing up and a bright bulb standing in the middle of it."""
    haft(m, -10, 10, 1.5, 'wood_dark_oak', dark, [(-9, -5)], cap=steel)
    m.box(5.4, 10, 7, 10.6, 12, 9, steel)
    m.cone(8, 12, 22, 1.6, 7.6, steel, steps=5, facets=14)
    m.cone(8, 15, 22.4, 1.2, 6.8, pale, steps=4, facets=14)
    m.rod(8, 14, 25, 1.4, glassm)
    m.box(7.6, 16, 7.6, 8.4, 24, 8.4, lamp, glow=True)
    m.box(6.8, 25, 6.8, 9.2, 26.4, 9.2, steel)
    m.box(7.2, 12.5, 4.6, 8.8, 14, 7.4, red, glow=True)


pickaxe('flashbulb_gaffer_pick', 'steel', 'wood_dark_oak', dark, accent=pale, length=22, style='mattock')
toolaxe('flashbulb_grip_axe', 'steel', 'wood_dark_oak', pale, accent=dark, length=21, style='broad')
shovel('flashbulb_reflector_spade', steel, 'wood_dark_oak', dark, length=24, style='scoop')
hoe('flashbulb_boom_hook', 'steel', 'wood_dark_oak', dark, length=30, style='scythe')
fishing_rod('flashbulb_cable_rod', 'wood_dark_oak', dark, steel, accent=red, length=36, style='reel')


@model('flashbulb_neutral_filter', kind='block')
def neutral_filter(m):
    m.box(3.5, 1.5, 7, 12.5, 14.5, 9, steel)
    m.box(4.6, 2.6, 6.8, 11.4, 13.4, 9.2, glassm)
    m.box(4.6, 2.6, 6.7, 11.4, 13.4, 7.0, slate)
    m.box(5.4, 11.4, 6.6, 7.4, 12.4, 7.2, pale)


@model('flashbulb_self_timer', kind='block')
def self_timer(m):
    m.cone(8, 1, 3, 6.0, 6.0, steel, steps=1, facets=14)
    m.cone(8, 3, 8, 5.4, 5.4, pale, steps=1, facets=14)
    m.box(7.5, 3.4, 4.9, 8.5, 7.8, 5.5, dark)
    m.box(7.5, 5.4, 4.9, 10.6, 6.2, 5.5, dark)
    m.box(7, 8, 7, 9, 9.6, 9, red, glow=True)


@model('flashbulb_grey_card', kind='block')
def grey_card(m):
    m.box(3, 1, 7.3, 13, 15, 8.7, slate)
    m.box(3.4, 1.4, 7.0, 12.6, 14.6, 7.4, greym)
    m.box(3, 1, 7.0, 13, 1.8, 8.8, pale)
    m.box(5, 11.4, 6.8, 11, 12.2, 7.2, pale)


icons('flashbulb_shade', pieces=('leggings', 'boots'), main=dark, trim=pale, dark=dark, accent=red, lit=red, legs='full', boots='boots')


@model('flashbulb_shade_helmet', kind='worn', gui=ICON_VIEW)
def shade_helmet(m):
    """A flat cut-out of a head: one black plate with nothing behind it, a white line round its edge and two red lenses where the eyes would be."""
    m.box(1.4, 2.6, 7.4, 14.6, 20, 8.6, dark)
    m.box(3.4, 20, 7.4, 12.6, 22.6, 8.6, dark)
    m.box(1.2, 2.6, 7.2, 1.8, 20, 8.8, pale)
    m.box(14.2, 2.6, 7.2, 14.8, 20, 8.8, pale)
    m.box(3.2, 20, 7.2, 12.8, 22.8, 7.6, pale)
    m.box(3.6, 11, 6.2, 6.6, 14, 7.6, red, glow=True)
    m.box(9.4, 11, 6.2, 12.4, 14, 7.6, red, glow=True)
    m.box(4.2, 11.6, 5.8, 5.4, 12.8, 6.4, lamp, glow=True)
    m.box(10.0, 11.6, 5.8, 11.2, 12.8, 6.4, lamp, glow=True)


@model('flashbulb_shade_chestplate', kind='worn', gui=ICON_VIEW)
def shade_chest(m):
    """A flat plate over the chest and two flat plates on the shoulders, each as thin as a card, and a long pale sheet hanging behind: the wearer's own shadow."""
    m.box(3.6, 2.6, 6.2, 12.4, 13, 7.0, dark)
    m.box(3.4, 2.6, 6.0, 3.8, 13, 7.2, pale)
    m.box(12.2, 2.6, 6.0, 12.6, 13, 7.2, pale)
    for x0, x1 in ((0.4, 3.8), (12.2, 15.6)):
        m.box(x0, 9.6, 4.6, x1, 13.4, 5.2, dark)
        m.box(x0, 9.6, 4.4, x1, 10.2, 5.4, pale)
    m.box(6.6, 6, 5.8, 9.4, 8.2, 6.4, red, glow=True)
    m.box(3.6, 0, 9.6, 12.4, 12, 10.0, slate)


@armor('flashbulb_shade')
def shade(s):
    """Black all over with a white line round every edge, as if cut from a photograph of a person. The helmet has two red lenses. Behind the back hangs a long thin sheet,
    the wearer's shadow, with a pair of red eyes in it."""
    s.ramp('dark', ['3C3C4C', '24242E', '14141C', '08080E'], 'KkJj')
    s.ramp('pale', ['FFFFFF', 'ECE8DC', 'C4C0B2'], 'WwV')
    s.ramp('red', ['FF7A66', 'E0201C', '8E0C10'], 'RrQ')
    s.dot('G', 0xFFFFFF)

    def edge(part, faces, w, h, y0=0):
        for face in faces:
            part.rect(face, 0, y0, 1, y0 + h, 'w')
            part.rect(face, w - 1, y0, w, y0 + h, 'w')

    h = s.head
    h.shade('dark')
    edge(h, 'frlb', 8, 8)
    h.rect('f', 0, 0, 8, 1, 'W')
    h.rect('f', 1, 3, 3, 5, 'R')
    h.rect('f', 5, 3, 7, 5, 'R')
    h.rect('f', 1, 3, 2, 4, 'G')
    h.rect('f', 5, 3, 6, 4, 'G')
    h.rect('f', 2, 4, 3, 5, 'r')
    h.rect('f', 6, 4, 7, 5, 'r')
    h.rect('r', 0, 0, 8, 1, 'W')
    h.rect('l', 0, 0, 8, 1, 'W')
    h.rect('b', 0, 0, 8, 1, 'W')
    h.rect('t', 0, 0, 8, 1, 'W')
    h.rect('t', 0, 7, 8, 8, 'W')

    b = s.body
    b.shade('dark')
    edge(b, 'fb', 8, 12)
    edge(b, 'rl', 4, 12)
    b.rect('f', 0, 0, 8, 1, 'W')
    b.rect('f', 3, 2, 5, 4, 'r')
    b.rect('f', 3, 2, 4, 3, 'R')
    b.rect('f', 0, 11, 8, 12, 'V')
    b.rect('b', 0, 0, 8, 1, 'W')
    a = s.arm
    a.shade('dark')
    for face in 'frbl':
        a.rect(face, 0, 0, 4, 1, 'W')
        a.rect(face, 0, 0, 1, 12, 'w')
        a.rect(face, 3, 0, 4, 12, 'w')
        a.rect(face, 0, 11, 4, 12, 'V')
    w = s.waist
    w.shade('dark')
    g = s.leg
    g.shade('dark')
    for face in 'frbl':
        g.rect(face, 0, 0, 1, 12, 'w')
        g.rect(face, 3, 0, 4, 12, 'w')
    f = s.foot
    f.shade('dark')
    for face in 'frbl':
        f.rect(face, 0, 5, 4, 6, 'W')
    f.map('u', ['KkkK', 'kJJk', 'kJJk', 'KkkK'])

    copykit.armor_tool.WING_SHAPES['shadow'] = ['##########'] * 20
    wings(s, 'dark', 'shadow', lining='pale', edge='dark')
    k = s.wing
    for x in range(10):
        k.put('b', x, 0, 'W')
        k.put('b', x, 19, 'V')
    for y in range(20):
        k.put('b', 0, y, 'w')
        k.put('b', 9, y, 'w')
    for x, y in ((2, 3), (3, 3), (6, 3), (7, 3), (2, 4), (3, 4), (6, 4), (7, 4)):
        k.put('b', x, y, 'R' if y == 3 else 'r')


# Who is still out there.

@humanoid('flashbulb_cutout')
def cutout(s):
    """A person cut from black paper: every part is flat black with a white line round its edge and two red eyes. It is thin from the side."""
    s.ramp('paper', ['34343E', '20202A', '12121A', '08080E'], 'KkJj')
    s.ramp('pale', ['FFFFFF', 'ECE8DC', 'C4C0B2'], 'WwV')
    s.ramp('red', ['FF7A66', 'E0201C', '8E0C10'], 'RrQ')
    s.cover('paper')
    s.body.rect('f', 0, 0, 1, 12, 'w').rect('f', 7, 0, 8, 12, 'w').rect('f', 0, 0, 8, 1, 'W')
    s.arm.rect('f', 0, 0, 1, 12, 'w').rect('f', 3, 0, 4, 12, 'w')
    s.leg.rect('f', 0, 0, 1, 12, 'w').rect('f', 3, 0, 4, 12, 'w')
    s.head.rect('f', 0, 0, 8, 1, 'W').rect('f', 0, 0, 1, 8, 'w').rect('f', 7, 0, 8, 8, 'w')
    s.head.rect('f', 1, 3, 3, 5, 'R').rect('f', 5, 3, 7, 5, 'R').rect('f', 1, 3, 2, 4, 'W').rect('f', 5, 3, 6, 4, 'W')
    k = s.kit
    k.at(0, 4, 0, 14, 12, 0.6, '14141C')


@humanoid('flashbulb_popper')
def popper(s):
    """A bulb for a head. A clear glass globe with a white-hot coil in it sits on a brass cap and the rest is a dark coat that has been scorched at the cuffs."""
    s.ramp('coat', ['5A5A68', '3E3E4C', '2A2A36', '181822'], 'AaBb')
    s.ramp('brass', ['E8CC7A', 'C8A24A', '8E6E28'], 'PpO')
    s.cover('coat')
    s.body.rect('f', 3, 0, 5, 12, 'P').rect('f', 0, 11, 8, 12, 'b')
    s.arm.rect('f', 0, 10, 4, 12, 'B')
    s.leg.rect('f', 0, 10, 4, 12, 'B')
    s.head.shade('brass')
    k = s.kit
    k.at(0, 4.6, 0, 6.6, 1.6, 6.6, 'C8A24A')
    k.at(0, 8.4, 0, 8.6, 6.4, 8.6, 'FFF6D8', glow=True)
    k.at(0, 8.4, 0, 3.0, 3.0, 3.0, 'FF9A40', glow=True)
    k.at(0, 11.8, 0, 3.2, 1.4, 3.2, 'DDEBFF')


@humanoid('flashbulb_photographer')
def photographer(s):
    """The one with the camera. A long black coat, a black cloth over the head and a big camera box with a lens at both ends and a red light on it."""
    s.ramp('coat', ['4A4A56', '30303C', '1E1E28', '101018'], 'AaBb')
    s.ramp('skin', ['D8C0A8', 'B89C84', '8C7660'], 'HhJ')
    s.cover('coat')
    s.body.rect('f', 2, 0, 6, 12, 'a').rect('f', 3, 3, 5, 5, 'H')
    s.arm.shade('coat', tone=1)
    s.head.shade('coat')
    s.head.rect('f', 2, 4, 6, 7, 'J')
    s.head.rect('f', 2, 4, 3, 5, 'b').rect('f', 5, 4, 6, 5, 'b')
    k = s.kit
    k.at(0, 3.2, 0, 9.6, 6.0, 9.6, '1A1A22')
    k.at(0, 3.2, 0, 4.8, 4.8, 15.0, '2A2A32')
    k.at(0, 3.2, 8.2, 3.4, 3.4, 1.6, 'DDEBFF')
    k.at(0, 3.2, -8.2, 3.4, 3.4, 1.6, 'DDEBFF')
    k.at(0, 6.7, 0, 1.4, 1.0, 1.4, 'FF2A20', glow=True)
    k.at(0, 7.6, 0, 11.0, 0.8, 11.0, '1A1A22')


# The places are drawn in places_flashbulb.py.

import places_flashbulb  # noqa: E402

places_flashbulb.draw(c)
