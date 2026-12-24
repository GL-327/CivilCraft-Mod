"""Copy G2, Valhalla: a hall of the slain as a pub sign heard it, at closing time, from a drunk. Old torch gold and black pine, bronze round shields and cold stone."""

import math

import copykit
import places_valhalla
from copykit import *  # noqa: F401,F403

c = Copy('g2')
c.world(sky=0x46546E, fog=0x9A8E78, clouds=0xC9B98C, cloud_height=300, fog_start=130, fog_end=620, sun_at=80, daylight=0.85, stars=0.0, sunlight=0xF2C878, light=0x2E2A30,
        music='minecraft:music.game', particle='ash', chance=0.0015)
c.biome('ash_fell', grass=0x5E6A52, foliage=0x4A5A48, water=0x4A6A86, sky=0x3E4C66, fog=0x8A8472, particle='white_ash', chance=0.004, temp=0.2)
c.biome('fjord_reach', grass=0x6A7C5E, foliage=0x56684E, water=0x2F5C84, sky=0x4C5E7A, fog=0xA0A8A8, particle='snowflake', chance=0.003, temp=0.1)
c.biome('shield_field', grass=0x7C9A52, foliage=0x688A48, water=0x4A7A9A, sky=0x52627E, fog=0xB2A682, temp=0.4)
c.biome('iron_wood', grass=0x6E7660, foliage=0x8E8A86, water=0x46667E, sky=0x44526A, fog=0x908C86, particle='ash', chance=0.003, temp=0.25)

c.ground('valhalla_ash', 'speckle', 0x2E2C30, accent=0x6A6660, second=0x4A464A)
c.ground('valhalla_turf', 'plain', 0x6E9A44, accent=0x84AE54, second=0x5A8238)
c.ground('valhalla_hallstone', 'brick', 0x3E3C44, accent=0x8C7A4A, second=0x2A282E)
c.ground('valhalla_shield', 'round', 0xB98A3A, accent=0xE6BE62, second=0x7A5A24)
c.ore('valhalla_bogiron', 0x9A5A3A, 'clump', 'lump', 'ingot', host='valhalla_ash')
c.ore('valhalla_skaldsilver', 0xDDE4EA, 'wire', 'beads', 'coil', host='valhalla_turf')
c.ore('valhalla_rimesteel', 0x8AB4D2, 'shard', 'shards', 'plate', host='valhalla_hallstone')
c.ore('valhalla_hoardgold', 0xF0BC3A, 'ring', 'crust', 'disc', host='valhalla_ash')


# The boss's part: the Host's drinking horn, a curved cow horn with a gold rim and the mead still in it.
c.icon('valhalla_host_horn', 0xD8C8A0, [
    '..........gggg..',
    '........gg2ww2g.',
    '.......g2wwwww2g',
    '.......gg2222gg.',
    '......1222223...',
    '.....12222233...',
    '....122222334...',
    '...1222223344...',
    '..12222233344...',
    '..1222233444....',
    '.122223344......',
    '.1222344........',
    '.12234..........',
    '.1234...........',
    '..14............',
    '................'], g=0xF0BC3A, w=0xC88A22)

c.food('valhalla_mead', 'jar', 0xC88A22, a=0xF0C860, b=0x8A5A14, c=0x5A3A18)
c.food('valhalla_smoked_boar', 'skewer', 0x8A4A30, a=0xC8805A, b=0x4A2A1E, c=0x8A6A44)

ironm = c.mat('cg2_iron', 'metal', 0x6A6E84)
darkm = c.mat('cg2_dark', 'metal', 0x2E3040)
rimem = c.mat('cg2_rime', 'metal', 0x9AC4DE)
bronze = c.mat('cg2_bronze', 'metal', 0xB98A3A)
goldm = c.mat('cg2_gold', 'metal', 0xF0BC3A)
leatherm = c.mat('cg2_leather', 'leather', 0x6A4A32)
furm = c.mat('cg2_fur', 'cloth', 0x7A6E62)
featherm = c.mat('cg2_feather', 'feather', 0x24242E)
bonem = c.mat('cg2_bone', 'satin', 0xE0D4B8)
stonem = c.mat('cg2_stone', 'rock', 0x45434B)
rope = c.mat('cg2_rope', 'wrap', 0x9A7A4E)
redm = c.mat('cg2_red', 'enamel', 0x9C2E2A)
runem = c.mat('cg2_rune', 'energy', 0x8AD8FF)


@model('valhalla_oathblade', grip=(8, 1))
def oathblade(m):
    """A long pattern welded blade with a rune fuller that glows, a guard with up turned horns, a grip bound in rope and a round bronze pommel."""
    haft(m, -7, 5, 1.8, 'wood_oak', rope, [(-5.5, -1)])
    m.cone(8, -9, -6.6, 2.8, 2.8, bronze, steps=1, facets=12)
    m.box(4, 5, 7, 12, 6.6, 9, bronze)
    m.box(3.2, 6.6, 7.2, 4.6, 8.4, 8.8, bronze)
    m.box(11.4, 6.6, 7.2, 12.8, 8.4, 8.8, bronze)
    m.spike(8, 6.6, 8, 30, 3.8, ironm, depth=1.5, steps=6)
    for y in (11, 15, 19, 23):
        m.box(6.2, y, 7.0, 9.8, y + 0.6, 9.0, darkm)
    m.box(7.6, 8, 7.5, 8.4, 25, 8.5, runem, glow=True)


@model('valhalla_seax', grip=(8, 1), motion='dagger')
def seax(m):
    """A broken backed single edged knife: the back of the blade is thick and drops sharply to the point. A bone handle with three bronze rivets."""
    m.rod(8, -6, 3, 2.4, bonem)
    for y in (-4, -1.5, 1):
        m.box(7.2, y, 6.8, 8.8, y + 0.8, 9.2, bronze)
    m.box(5.8, 3, 7, 10.2, 4.2, 9, bronze)
    m.box(6.2, 4.2, 7.2, 9.8, 14, 8.8, ironm)
    m.spike(6.2, 14, 8.6, 21, 3.6, ironm, depth=1.6, steps=5)
    m.box(9.2, 6, 7.0, 10.0, 14.6, 9.0, darkm)
    m.box(6.4, 5, 7.6, 7.0, 15, 8.4, rimem)


@model('valhalla_bearded_axe', grip=(8, 1), motion='axe')
def bearded_axe(m):
    """A bearded axe: the edge sweeps down into a hook below the haft, the cheek is pierced for a rune and the haft is wrapped in leather."""
    haft(m, -9, 24, 1.8, 'wood_oak', leatherm, [(-8, -1), (13, 16)], cap=bronze)
    m.box(2.6, 16, 6.6, 7.4, 25, 9.4, ironm)
    m.box(2.6, 12, 6.8, 4.6, 16, 9.2, ironm)
    m.box(2.0, 12.5, 6.4, 2.6, 25.5, 9.6, rimem)
    m.box(7.4, 18, 7.0, 9.6, 23, 9.0, ironm)
    m.box(4.4, 19.4, 6.2, 6.0, 21.6, 9.8, runem, glow=True)
    m.box(7.2, 15.2, 6.4, 9.8, 16.4, 9.6, bronze)


@model('valhalla_boar_spear', grip=(8, 6), motion='polearm')
def boar_spear(m):
    """A boar spear: a broad leaf blade with two wings of bronze lugs under it, so a charging boar stops on the shaft. A red tassel hangs from the lugs."""
    haft(m, -10, 20, 1.6, 'wood_oak', leatherm, [(-4, 2)])
    m.rod(8, 19.6, 21, 2.6, bronze)
    m.box(5.2, 17.6, 7.0, 10.8, 18.8, 9.0, bronze)
    m.box(4.4, 16.4, 7.2, 5.6, 20.4, 8.8, bronze)
    m.box(10.4, 16.4, 7.2, 11.6, 20.4, 8.8, bronze)
    m.box(8.8, 11, 7.6, 9.8, 17, 8.4, redm)
    m.spike(8, 21, 8, 31.5, 4.4, ironm, depth=1.5, steps=6)
    m.box(7.6, 22, 7.5, 8.4, 28, 8.5, rimem)


@model('valhalla_galdr_staff', grip=(8, 0), motion='staff')
def galdr_staff(m):
    """A tall pole with rune plates that glow and, on the top, a raven standing with its head turned to see who has come."""
    haft(m, -9, 24, 1.6, 'wood_oak', rope, [(-8, -3)], cap=bronze)
    for y in (6, 12, 18):
        m.box(7.0, y, 6.4, 9.0, y + 2.4, 6.9, runem, glow=True)
        m.box(6.6, y - 0.4, 6.0, 9.4, y, 10.0, bronze)
    m.box(6.2, 24, 6.6, 9.8, 25, 9.4, bronze)
    m.box(5.8, 25, 6.4, 10.2, 29, 9.6, featherm)
    m.box(5.0, 26, 7.0, 5.8, 28.6, 9.0, featherm)
    m.box(10.2, 26, 7.0, 11.0, 28.6, 9.0, featherm)
    m.box(6.2, 28.8, 7.0, 9.4, 32, 9.0, featherm)
    m.box(9.4, 29.6, 7.6, 12.6, 30.8, 8.4, bonem)
    m.box(8.4, 30.6, 6.9, 9.0, 31.4, 7.2, goldm)


pickaxe('valhalla_thrall_pick', ironm, 'wood_oak', rope, accent=bronze, length=22, style='mattock')
toolaxe('valhalla_felling_axe', ironm, 'wood_oak', leatherm, accent=bronze, length=22, style='felling')
shovel('valhalla_turf_spade', ironm, 'wood_oak', leatherm, length=24, style='square')
hoe('valhalla_reaping_hook', ironm, 'wood_birch', leatherm, accent=bonem, length=24, style='scythe')
fishing_rod('valhalla_fjord_line', 'wood_bamboo', leatherm, bonem, accent=rimem, length=36, style='reel')


@model('valhalla_raven_feather', kind='block')
def raven_feather(m):
    """One long black flight feather on a slant: a pale quill, a vane that swells in the middle and narrows to a point, and a blue sheen along the upper edge."""
    for i in range(13):
        cx, y = 3.2 + i * 0.85, 2.2 + i * 0.95
        w = 0.9 + 3.0 * math.sin(math.pi * (i + 1) / 14)
        m.box(cx - w * 0.7, y, 7.4, cx + w * 0.3, y + 1.2, 8.6, featherm)
        m.box(cx + w * 0.3 - 0.2, y, 7.0, cx + w * 0.3 + 0.6, y + 1.2, 9.0, rimem)
        m.box(cx - 0.3, y - 0.1, 7.0, cx + 0.5, y + 1.3, 9.0, bonem if i < 5 else darkm)
    for i in range(4):
        m.box(0.6 + i * 0.8, 0.2 + i * 0.8, 7.6, 1.6 + i * 0.8, 1.2 + i * 0.8, 8.4, bonem)


@model('valhalla_shield_boss', kind='block')
def shield_boss(m):
    """The bronze boss cut out of a broken shield: a dome on a flat rim with eight rivets, still on a strip of the old leather."""
    m.box(1.5, 1, 6.6, 14.5, 1.8, 9.4, leatherm)
    m.cone(8, 1.8, 3.2, 6.6, 6.6, bronze, steps=1, facets=16)
    m.cone(8, 3.2, 7.4, 4.0, 0.9, bronze, steps=3, facets=12)
    for a in range(0, 360, 45):
        m.box(8 + 5.4 * math.cos(math.radians(a)) - 0.4, 3.2, 8 + 5.4 * math.sin(math.radians(a)) - 0.4, 8 + 5.4 * math.cos(math.radians(a)) + 0.4, 4.0, 8 + 5.4 * math.sin(math.radians(a)) + 0.4, goldm)


@model('valhalla_pocket_runestone', kind='block')
def pocket_runestone(m):
    """A small rune stone, leaning a little, standing on a flat footing with its carved face lit blue."""
    m.box(4.6, 0, 5.4, 11.4, 2, 10.6, stonem)
    m.box(5.4, 2, 6.0, 10.6, 11, 10.0, stonem)
    m.box(6.2, 11, 6.6, 9.8, 13.4, 9.4, stonem)
    m.box(7.4, 3.4, 5.5, 8.6, 10.6, 5.9, runem, glow=True)
    for i in range(3):
        m.box(6.4 - i * 0.7, 8.0 + i * 0.9, 5.5, 7.4 - i * 0.7, 9.0 + i * 0.9, 5.9, runem, glow=True)
        m.box(8.6 + i * 0.7, 8.0 + i * 0.9, 5.5, 9.6 + i * 0.7, 9.0 + i * 0.9, 5.9, runem, glow=True)


@model('valhalla_wolfmail_helmet', kind='worn', gui=ICON_VIEW)
def wolfmail_helmet(m):
    """A round iron cap with a nasal bar down the face, a curtain of mail that hangs from the cap to the shoulders at the back and sides, and a raven's wing laid along the top as a crest."""
    m.box(0.4, 9.4, 0.8, 15.6, 15, 15.2, ironm)
    m.box(-0.2, 8.4, 0.4, 16.2, 9.8, 15.6, bronze)
    m.box(7.2, 2.6, 0.2, 8.8, 9, 0.9, bronze)
    m.box(0.4, 0.6, 12.4, 15.6, 8.4, 15.4, darkm)
    m.box(0.0, 3.0, 2.0, 1.2, 8.4, 14.0, darkm)
    m.box(14.8, 3.0, 2.0, 16.0, 8.4, 14.0, darkm)
    for x in (2, 6, 10, 14):
        m.box(x - 0.4, 1.2, 12.2, x + 0.4, 8, 12.6, ironm)
    m.box(7.2, 15, 2.0, 8.8, 18.6, 14.0, featherm)
    m.box(7.2, 18.4, 3.0, 8.8, 20.0, 11.0, featherm)
    m.box(4.6, 11.0, 0.4, 6.0, 12.4, 0.8, goldm)
    m.box(10.0, 11.0, 0.4, 11.4, 12.4, 0.8, goldm)


@model('valhalla_wolfmail_chestplate', kind='worn', gui=ICON_VIEW)
def wolfmail_chestplate(m):
    """A mail shirt under a grey wolf pelt thrown over the shoulders, the wolf's head lying on the breast, and a round bronze shield hung on each shoulder like a pauldron."""
    m.box(3.6, 2.6, 5.2, 12.4, 12.6, 10.8, darkm)
    m.box(3.4, 2.4, 4.9, 12.6, 3.6, 11.1, leatherm)
    for y in (4.4, 6.4, 8.4):
        m.box(3.7, y, 4.9, 12.3, y + 0.5, 5.1, ironm)
    m.box(0.2, 11.4, 4.2, 15.8, 13.8, 11.8, furm)
    m.box(3.6, 6.6, 4.2, 12.4, 12, 4.8, furm)
    m.box(6.4, 5.6, 3.6, 9.6, 9.6, 4.4, furm)
    m.box(6.8, 6.4, 3.3, 7.4, 6.9, 3.7, goldm)
    m.box(8.6, 6.4, 3.3, 9.2, 6.9, 3.7, goldm)
    for x0 in (-1.8, 13.4):
        m.box(x0, 10.6, 3.6, x0 + 4.4, 13.6, 12.4, bronze)
        m.box(x0 + 1.2, 13.6, 6.4, x0 + 3.2, 14.6, 9.6, goldm)


icons('valhalla_wolfmail', pieces=('leggings', 'boots'), main=ironm, trim=bronze, dark=darkm, accent=furm, lit=runem, legs='full', boots='tall')


@armor('valhalla_wolfmail')
def wolfmail(s):
    """Dark iron mail under a bronze round shield on each shoulder and a grey wolf pelt for a cape. The helm has a bar down the nose and a raven's wing for a crest."""
    s.ramp('iron', ['8A8EA0', '5E6276', '42465A', '2A2C3C'], 'IiDd')
    s.ramp('bronze', ['F0D080', 'D0A04C', 'A07434', '6A4A20'], 'BbNn')
    s.ramp('fur', ['C8BAA6', '9A8C7A', '6E6254', '463E34'], 'FfEe')
    s.ramp('lea', ['8A6444', '644430', '422A1E'], 'LlM')
    s.ramp('rav', ['5A5C78', '34364A', '1E1E2A'], 'VvW')
    s.dot('K', 0x14141C)
    s.dot('R', 0x8AD8FF)

    h = s.head
    h.shade('iron')
    h.map('f', ['IIiIIiID', 'IiIIiIiD', 'NnNnNnNn', 'Ii.bB.iD', 'Ii.bB.iD', 'Id....dD', 'D......D', '........'])
    h.map('r', ['IIiIIiID', 'IiIIiIiD', 'NnNnNnNn', 'DdDiDdDd', 'iDdDiDdD', 'DdiDdDiD', 'iDdDiDdD', 'DiDdDiDd'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['IIiIIiID', 'IiIIiIiD', 'NnNnNnNn', 'DdiDdDiD', 'iDdDiDdD', 'DdiDdDiD', 'iDdDiDdD', 'DiDdDiDd'])
    h.map('t', ['IiIIIiII', 'VvVVVvVV', 'VvVVVvVV', 'VvVVVvVV', 'VvVVVvVV', 'VvVVVvVV', 'VvVVVvVV', 'IiIIIiII'])
    s.hat.map('f', ['........', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '..vV....', '.vVVv...', '.vVVv...', '..vV....', '........', '........', '........'])

    b = s.body
    b.shade('iron')
    b.map('f', ['FfFfEfFf', 'fEfFfEfF', 'DdiDdDiD', 'iDdFFdiD', 'DdFfEfdD', 'iDdFEdiD', 'DdiDdDiD', 'iDdDiDdD', 'LlLLLLlL', 'DdiDdDiD', 'iDdDiDdD', 'LlLLLLlM'])
    b.map('b', ['FfFfEfFf', 'fEfFfEfF', 'DdiDdDiD', 'iDdDiDdD', 'DdiDdDiD', 'iDdDiDdD', 'DdiDdDiD', 'iDdDiDdD', 'LlLLLLlL', 'DdiDdDiD', 'iDdDiDdD', 'LlLLLLlM'])
    for face in 'rl':
        b.map(face, ['FfFE', 'fEfF', 'DdiD', 'iDdD', 'DdiD', 'iDdD', 'DdiD', 'iDdD', 'LllL', 'DdiD', 'iDdD', 'LllM'])
    b.map('t', ['FfFfEfFf', 'fEfFfEfF', 'FfFfEfFf', 'fEfFfEfF'])
    a = s.arm
    a.shade('iron')
    for face in 'frbl':
        a.map(face, ['BbBN', 'bBbn', 'NbBn', 'bNnn', 'iDdD', 'DdiD', 'iDdD', 'DdiD', 'iDdD', 'LllM', 'iDdD', 'dDDd'])
    a.map('t', ['BbBN', 'bBbn', 'NbBn', 'nNnn'])
    w = s.waist
    w.shade('iron')
    for face in 'fb':
        w.map(face, ['LlLLLllM', 'DdiDdDiD', 'iDdDiDdD', 'FfFfEfFf', 'fEfFfEfF', 'eEeFeEeF'], y=6)
    for face in 'rl':
        w.map(face, ['LllM', 'DdiD', 'iDdD', 'FfFE', 'fEfF', 'eEeF'], y=6)
    g = s.leg
    g.shade('iron')
    for face in 'frbl':
        g.map(face, ['iDdD', 'DdiD', 'iDdD', 'DdiD', 'iDdD', 'LllM', 'iDdD', 'DdiD', 'iDdD', 'DdiD', 'LllM', 'dDDd'])
    f = s.foot
    f.shade('lea')
    for face in 'frbl':
        f.map(face, ['LlLM', 'LlLM', 'FfFE', 'FfEe', 'llMM', 'MMMM'], y=6)
    f.map('u', ['MMMM', 'MllM', 'MllM', 'MMMM'])
    wings(s, 'fur', 'cape', lining='lea', edge='fur')
    k = s.wing
    k.map('b', ['_FfFfEfFf_', '__________', '____bB____', '___BBBb___', '__BbBBbN__', '__BBnnBb__', '___bNnb___', '____nN____'], y=1)
    k.map('b', ['eEeEeEeEeE'], y=18)
    k.map('b', ['__EeEe__eE'], y=19)


# Who is still out in the yard.

@humanoid('valhalla_fallen')
def fallen(s):
    """A fighter who has got up again: slate blue skin with old wounds, a rusted iron cap with a nose bar, a ragged red wrap across the chest and a matted beard."""
    s.ramp('wrap', ['B8483C', '8E2E26', '5E1C18', '3A100E'], 'RrQq')
    s.ramp('skin', ['8C9CA8', '6A7C8C', '4A5A6C'], 'HhJ')
    s.ramp('rust', ['A8704A', '7A4A2C', '4A2C1A'], 'TtU')
    s.ramp('trou', ['5E5A56', '423E3C', '2C2A28'], 'PpO')
    s.ramp('beard', ['8A7C6A', '645848', '40382E'], 'BbN')
    s.cover('wrap')
    s.body.rect('f', 0, 0, 8, 12, 'r').rect('f', 0, 0, 8, 1, 'R').vline('f', 3, 0, 12, 'Q').vline('f', 4, 0, 12, 'q').rect('f', 0, 9, 8, 12, 'p')
    s.body.rect('b', 0, 0, 8, 12, 'r').hline('b', 5, 0, 8, 'Q')
    s.arm.shade('skin', tone=1)
    s.arm.rect('f', 0, 0, 4, 2, 'r')
    s.leg.shade('trou')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N').rect('f', 2, 5, 6, 8, 'B').hline('f', 6, 3, 5, 'b')
    s.head.rect('f', 0, 0, 8, 2, 'T')
    k = s.kit
    k.at(0, 4.6, 0, 8.8, 2.4, 8.8, '7A4A2C')
    k.at(0, 6.6, 0, 6.4, 1.2, 6.4, 'A8704A')
    k.at(0, 3.2, 4.6, 0.9, 3.4, 0.9, 'A8704A')
    k.at(0, -3.2, 4.0, 5.6, 3.6, 0.9, '645848')


@humanoid('valhalla_brother')
def brother(s):
    """A shield brother: a bronze helm with a big round plate hung at each cheek like a small shield, a red plume and a black plaited beard over a grey tunic."""
    s.ramp('tun', ['A8A8B0', '7C7C88', '55555F', '35353E'], 'AaSs')
    s.ramp('skin', ['E0BC9C', 'BE9C80', '947658'], 'HhJ')
    s.ramp('bro', ['F0D080', 'D0A04C', 'A07434', '6A4A20'], 'BbNn')
    s.ramp('trou', ['5A4A3A', '40342A', '2C241C'], 'TtU')
    s.cover('tun')
    s.body.rect('f', 0, 0, 8, 12, 'a').rect('f', 0, 5, 8, 6, 'N').vline('f', 3, 0, 5, 'S').rect('f', 2, 6, 6, 9, 'B').dots('f', 'N', (3, 7), (4, 7))
    s.body.rect('b', 0, 0, 8, 12, 'a').rect('b', 2, 1, 6, 6, 'B')
    s.arm.shade('tun', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('trou')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'U').rect('f', 5, 3, 7, 4, 'U').rect('f', 2, 5, 6, 8, 'U').hline('f', 5, 3, 5, 'S')
    s.head.rect('f', 0, 0, 8, 2, 'B')
    k = s.kit
    k.at(0, 5.0, 0, 8.8, 2.4, 8.8, 'D0A04C')
    k.at(-4.9, 1.0, 0, 1.0, 5.2, 5.2, 'F0D080')
    k.at(4.9, 1.0, 0, 1.0, 5.2, 5.2, 'F0D080')
    k.at(-5.1, 1.0, 0, 0.6, 1.6, 1.6, 'A07434')
    k.at(5.1, 1.0, 0, 0.6, 1.6, 1.6, 'A07434')
    k.at(0, 7.2, -1.0, 1.4, 3.2, 6.0, 'B8483C')
    k.at(0, -4.2, 4.2, 2.2, 3.6, 1.0, '2C241C')


@humanoid('valhalla_warden')
def warden(s):
    """A raven warden: a long coat of black feathers down to the heels, a mask of a raven's skull with a long pale beak and a spear of red banded ash in the hand."""
    s.ramp('fea', ['6C6E8C', '44465E', '2A2A3C', '181822'], 'VvWw')
    s.ramp('skin', ['D8B898', 'B49878', '8C7058'], 'HhJ')
    s.ramp('bone', ['F0E8D4', 'CCC0A4', '9C9078'], 'BbN')
    s.ramp('trou', ['3C3C4C', '2A2A38', '1C1C26'], 'TtU')
    s.cover('fea')
    s.body.rect('f', 0, 0, 8, 12, 'v')
    for y in range(1, 11, 2):
        s.body.hline('f', y, 0, 8, 'V')
        s.body.hline('f', y + 1, 0, 8, 'w')
    s.body.rect('b', 0, 0, 8, 12, 'v')
    s.arm.shade('fea', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('trou')
    s.head.shade('bone')
    s.head.rect('f', 1, 3, 3, 5, 'w').rect('f', 5, 3, 7, 5, 'w').dots('f', 'N', (3, 6), (4, 6))
    k = s.kit
    k.at(0, 0.0, 5.0, 2.6, 2.4, 6.4, 'F0E8D4')
    k.at(0, -0.6, 9.6, 1.6, 1.4, 5.0, 'CCC0A4')
    k.at(0, 5.0, 0, 8.8, 2.0, 8.8, '2A2A3C')
    k.at(-3.0, 8.0, 0, 1.2, 4.0, 3.0, '181822')
    k.at(3.0, 8.0, 0, 1.2, 4.0, 3.0, '181822')
    k.at(0, 6.4, -3.6, 6.4, 3.0, 2.4, '44465E')


@wolf('valhalla_snared_wolf')
def snared_wolf(s):
    """A wolf in a hunter's gear: iron grey fur, red war paint in bars across the face and ribs and a leather strap harness with a bronze ring on the chest."""
    s.ramp('fur', ['A4A29C', '7E7C78', '5A5856', '363432'], 'FfKk')
    s.ramp('hide', ['B88A56', '8A6238', '5C3E22'], 'Lhm')
    s.ramp('red', ['C8503E', '9A3226', '6A1E18'], 'Rrq')
    s.dot('E', 'F0C040')
    s.dot('B', 'E6BE62')
    s.cover('fur')
    s.mane.shade('hide')
    s.mane.tile(['LhLh', 'hLhL', 'LhLh', 'hLhL'], 0, 6, 'rflb')
    s.mane.rect('f', 3, 0, 5, 6, 'B')
    s.body.shade('fur', 1)
    s.body.vline('r', 2, 0, 8, 'R').vline('r', 4, 0, 8, 'R').vline('l', 2, 0, 8, 'R').vline('l', 4, 0, 8, 'R')
    s.body.hline('t', 2, 0, 6, 'h').hline('t', 4, 0, 6, 'h')
    s.head.rect('f', 1, 2, 2, 3, 'E').rect('f', 4, 2, 5, 3, 'E')
    s.head.vline('f', 0, 1, 5, 'R').vline('f', 5, 1, 5, 'R').hline('f', 4, 1, 5, 'r')
    s.nose.shade('fur', 3)
    s.leg.rect('f', 0, 5, 2, 8, 'K')
    s.leg.hline('f', 4, 0, 2, 'h')
    s.tail.shade('fur', rows=(5, 8))
    s.ear.shade('fur', 3)


@shell('valhalla_raven', 'parrot')
def raven(k):
    """A raven standing upright on a post, black with a blue sheen on the wings, a heavy pale beak, a wedge tail and one bright eye that is always turned your way."""
    k.at(0, 6.6, 0, 5.4, 6.0, 9.0, '1E1E2A', rot=('x', -14))
    k.at(0, 5.0, 0.6, 4.2, 2.6, 6.8, '34344A')
    k.at(-3.0, 7.0, -0.6, 1.4, 4.6, 8.0, '2C2C40', rot=('x', -6))
    k.at(3.0, 7.0, -0.6, 1.4, 4.6, 8.0, '2C2C40', rot=('x', -6))
    k.at(-3.2, 7.8, -0.8, 0.6, 2.6, 6.0, '4A5A8C')
    k.at(3.2, 7.8, -0.8, 0.6, 2.6, 6.0, '4A5A8C')
    k.at(0, 4.4, -6.4, 3.4, 1.0, 7.0, '181822', rot=('x', 12))
    k.at(0, 9.6, 3.2, 3.8, 3.6, 4.0, '1E1E2A')
    k.at(0, 9.2, 5.4, 2.0, 1.6, 3.6, '9A9AA8')
    k.at(0, 8.4, 5.2, 1.6, 0.8, 3.0, '5A5A66')
    k.at(1.9, 10.2, 4.0, 0.7, 0.7, 0.7, 'F2E8A0', glow=True)
    k.at(-1.9, 10.2, 4.0, 0.7, 0.7, 0.7, '2A2A3C')
    for sx in (-1, 1):
        k.at(sx * 1.2, 1.6, 0.4, 0.7, 3.2, 0.7, '3A3A44')
        k.at(sx * 1.2, 0.3, 1.2, 1.3, 0.6, 2.6, '3A3A44')


places_valhalla.draw(c)
