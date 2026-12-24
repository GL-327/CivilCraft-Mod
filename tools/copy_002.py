"""Copy 2, The Twin: a kept house the size of a world. Cream linen, black cloth, warm brass and mown lawns."""

from copykit import *  # noqa: F401,F403

c = Copy('2')
c.world(sky=0x78A7FF, fog=0xD6E2F2, clouds=0xFFF8EC)

c.ground('mown_turf', 'ribs', 0x6FA544, accent=0x8CC25A)
c.ground('swept_path', 'tile', 0xC9B58C, accent=0x9A8660)
c.ore('twinsilver', 0xC8D0DC, 'bar', 'twins', 'ingot')
c.ore('warmstone', 0xD8794A, 'clump', 'lump', 'cube')
c.ore('halfgold', 0xE2B23C, 'ring', 'curl', 'disc')
c.ore('keepsake', 0xB48AD8, 'eye', 'beads', 'gem')
c.icon('house_bell', 0xD9A441, ['.......33', '......3..3', '......3..3', '.......11', '.....221123', '....21112234', '....21122334', '....21122334', '...2111223344', '...2112223344', '..211122233445', '..222223334445', '..kkkkkkkkkkkk', '......kbbk', '.......bb'], k=0x5A3A18, b=0x7A5424)
c.food('sunday_roast', 'bowl', 0xE8E0D0, a=0x9A5A34, b=0xD8B04A, c=0x6A9A3A)
c.food('cold_tea', 'kettle', 0xDCE4E8, a=0xB07A3A)

silver = c.mat('c2_twinsilver', 'metal', 0xC8D0DC)
warm = c.mat('c2_warmstone', 'clay', 0xC86E44)
half = c.mat('c2_halfgold', 'metal', 0xE2B23C)
keep = c.mat('c2_keepsake', 'crystal', 0xB48AD8)
linen = c.mat('c2_linen', 'satin', 0xF0E8D8)
black = c.mat('c2_black', 'cloth', 0x2A2C36)

# Gear. The household's own things, at the size they would be if they had been drawn from memory.


@model('carver_for_twelve', grip=(8, 1))
def carver(m):
    haft(m, -5, 5, 2.4, black, half, [(-3, -2), (2, 3)])
    m.box(6.2, 5, 6.8, 9.8, 7, 9.2, half)
    m.box(6.8, 7, 7.6, 9.2, 26, 8.4, silver)
    m.box(9.2, 8, 7.7, 10.6, 22, 8.3, silver)
    m.box(10.6, 10, 7.8, 11.2, 18, 8.2, linen)
    m.spike(8, 26, 7.4, 30.5, 2.2, silver, depth=0.7)
    m.box(7.3, 3, 6.6, 8.7, 4.4, 9.4, keep, glow=True)


dagger('letter_knife', silver, black, half, accent=keep, length=13, width=1.8, style='leaf', guard='disc')


@model('iron_doorstop', grip=(8, 0), motion='hammer')
def doorstop(m):
    haft(m, -8, 14, 1.8, 'wood_dark_oak', half, [(-6, -5), (8, 9)])
    m.box(2, 14, 4.5, 14, 17, 11.5, 'dark_iron')
    m.box(3, 17, 5, 13, 21, 11, 'dark_iron')
    m.box(5, 21, 5.5, 11, 24, 10.5, 'dark_iron')
    m.box(1.4, 13.2, 4, 14.6, 14.2, 12, half)
    m.box(6.6, 18, 4.4, 9.4, 20.4, 11.6, warm, glow=True)
    m.ring(8, 25.6, 1.8, 0.8, 0.8, half)


bow('curtain_rail', half, black, 'wood_dark_oak', accent='cloth_red', length=36, style='long', string='white_wool')


@model('bell_pull', grip=(8, 4), motion='staff')
def bell_pull(m):
    haft(m, -8, 20, 1.5, 'wood_dark_oak', half, [(-7, -6), (4, 5), (14, 15)])
    m.arc(11, 20, 3, 60, 180, 1.0, 1.2, half)
    m.cone(12.6, 12, 19, 3.2, 1.4, half, steps=4)
    m.box(11.9, 10.4, 7.3, 13.3, 12, 8.7, warm, glow=True)
    m.box(12.2, 19, 7.6, 13, 22.6, 8.4, 'cloth_red')
    m.box(3.6, 2, 7.6, 4.4, 12, 8.4, 'cloth_red')
    m.box(3, -1, 7, 5, 2, 9, half)


pickaxe('coal_hammer', silver, 'wood_dark_oak', half, accent=warm, length=22, style='straight')
toolaxe('kindling_axe', silver, 'wood_oak', black, accent=half, length=19, style='hatchet')
shovel('ash_shovel', half, 'wood_dark_oak', silver, length=24, style='square')
hoe('border_edger', silver, 'wood_oak', half, length=26, style='sickle')
fishing_rod('pond_rod', 'wood_bamboo', black, half, length=36, style='reel')


@model('spare_key', kind='block')
def spare_key(m):
    m.ring(8, 11.6, 2.8, 1.2, 1.2, half)
    m.box(7.3, 2, 7.4, 8.7, 9.4, 8.6, half)
    m.box(8.7, 2.4, 7.5, 11, 3.6, 8.5, half)
    m.box(8.7, 4.6, 7.5, 10.2, 5.8, 8.5, half)
    m.box(7.4, 10.9, 7.4, 8.6, 12.1, 8.6, keep, glow=True)


@model('kettle_lid', kind='block')
def kettle_lid(m):
    m.cone(8, 4, 7, 5.6, 2, silver, steps=3)
    m.box(3, 3.4, 3, 13, 4.2, 13, half)
    m.cone(8, 7, 9.4, 0.9, 1.5, black, steps=2)


@model('place_setting', kind='block')
def place_setting(m):
    m.box(2, 1, 2, 14, 1.6, 14, linen)
    m.cone(8, 1.6, 2.6, 3.4, 4.4, silver, steps=2)
    m.box(3, 1.6, 4, 3.8, 2.2, 12, half)
    m.box(12.2, 1.6, 4, 13, 2.2, 12, half)
    m.box(6.6, 2.6, 7.6, 9.4, 5.6, 8.2, linen)
    m.box(7.2, 2.7, 9, 8.8, 3.3, 10.4, keep, glow=True)


icons('housekeep', main=black, trim=linen, dark='coal', accent=half, lit=keep, helm='cap', face='open', top='ridge', arms='sleeves', front='sash', legs='full', boots='shoes')


@armor('housekeep')
def housekeep(s):
    """A housekeeper's blacks under a starched apron: a frilled cap, a high collar, a ring of keys at the hip, and shoes that make no noise."""
    s.ramp('black', ['4E5262', '343744', '232531', '15161F'], 'BbnN')
    s.ramp('linen', ['FFFCF2', 'F0E8D8', 'CFC3AC', '9E9078'], 'WwlL')
    s.ramp('gold', ['FFE08A', 'D9A441', '8F6420'], 'GgO')
    s.dot('K', 0xC9A0F0)
    h = s.head
    h.map('t', ['WWWWWWWW', 'WwwwwwwW', 'WwWWWWwW', 'WwWllWwW', 'WwWllWwW', 'WwWWWWwW', 'WwwwwwwW', 'WWWWWWWW'])
    h.map('f', ['WwWwWwWw', 'lWlWlWlW', '........', '........', '........', '........', '........', '........'])
    h.map('r', ['WwWwWwWw', 'lWlWlWlW', 'nnn.....', 'nn......', 'nn......', 'n.......', '........', '........'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['WwWwWwWw', 'lWlWlWlW', 'nbbnnbbn', 'nbnnnnbn', 'nnbnnbnn', '.nnbbnn.', '........', '........'])
    s.hat.map('f', ['.WwWWwW.', 'W.W..W.W'] + ['........'] * 6)
    s.hat.map('r', ['.WwWwWw.', 'W.W.W.W.'] + ['........'] * 6)
    s.hat.copy('r', 'l', flip=True)
    b = s.body
    b.shade('black')
    b.map('f', ['nWWKKWWn', 'bWwWWwWb', 'bnWwwWnb', 'bwWwwWwb', 'bwwwwwwb', 'bwwllwwb', 'GGGGGGGG', 'bwwwwwwb', 'bwWwwWwb', 'bwwwwwwb', 'bwlwwlwb', 'bllllllb'])
    b.map('b', ['nbWWWWbn', 'bWwbbwWb', 'bbWwwWbb', 'bbbWWbbb', 'bbnWWnbb', 'bbnwwnbb', 'GGGWWGGG', 'bbWWWWbb', 'bWwbbwWb', 'bWbbbbWb', 'bnbbbbnb', 'nNnnnnNn'])
    b.notch('f', 'b', [1, 0, 0, 0, 0, 0, 0, 1])
    a = s.arm
    sleeve = ['bBBb', 'BbbB', 'bbbn', 'bbnn', 'bnnb', 'bbbn', 'bbnn', 'bnnn', 'WWWW', 'wllw', 'GwwG', '....']
    for face in 'frbl':
        a.map(face, sleeve)
    a.map('t', ['BBBB', 'BbbB', 'bbbn', 'bnnn'])
    w = s.waist
    w.shade('black', rows=(6, 12), faces='rflb')
    w.map('f', ['GGGGGGGG', 'wwWwwWww', 'wwwwwwww', 'wlwwwwlw', 'wllwwllw', 'llllllll'], y=6)
    w.map('r', ['GGGG', 'bGgb', 'bgOb', 'GbGb', 'gbgb', 'nObn'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    for face in 'frbl':
        g.map(face, ['bbBb', 'bbBn', 'bbBn', 'nbBn', 'nbBn', 'nbBn', 'nbBn', 'nnbn', 'nnbn', 'NnbN', '....', '....'])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['BbbB', 'bGGb', 'bnnb', 'NNNN'], y=8)
    f.shade('black', faces='u')


# Who keeps it.

@humanoid('twin_guest')
def twin_guest(s):
    """A guest in a striped dressing gown with a sheet pulled over the face and a nightcap on top of that."""
    s.ramp('gown', ['B87A8A', '8A4A5E', '5E2E40', '3A1A28'], 'RrdD')
    s.ramp('sheet', ['FFFDF4', 'E8E0D0', 'BDB29C', '867B68'], 'WwlL')
    s.cover('gown')
    s.body.tile(['Rrrr', 'Rrrr'], faces='rflb')
    s.arm.tile(['Rrrd', 'Rrrd'], faces='rflb')
    s.leg.tile(['Rrrd', 'Rrrd'], faces='rflb')
    s.body.rect('f', 3, 0, 5, 12, 'W').rect('f', 0, 7, 8, 9, 'd')
    s.head.shade('sheet')
    s.foot.shade('sheet', rows=(9, 12))
    k = s.kit
    k.at(0, 4, 0, 9, 9, 9, 'E8E0D0')
    k.at(0, 0, 0, 9.8, 2, 9.8, 'D2C8B4')
    k.at(-1.8, 4.6, 4.6, 1.2, 0.6, 0.4, '6E6454')
    k.at(1.8, 4.6, 4.6, 1.2, 0.6, 0.4, '6E6454')
    k.cone(0, 8.4, 13, -1, 4.6, 1.2, '8A4A5E', steps=4)
    k.at(2.4, 12.6, -1.4, 2, 2, 2, 'FFFDF4')


@humanoid('twin_footman')
def twin_footman(s):
    """A footman in livery: a powdered wig, a green tailcoat with brass buttons and white stockings."""
    s.ramp('coat', ['5E9A78', '3A6E54', '244A3A', '142C24'], 'CcdD')
    s.ramp('white', ['FFFFF6', 'E6E2D4', 'B8B2A0'], 'Wwl')
    s.dot('G', 0xE8B84A)
    s.cover('coat')
    s.body.rect('f', 2, 0, 6, 8, 'W').rect('f', 3, 0, 5, 3, 'w').dots('f', 'G', (1, 3), (1, 5), (1, 7), mirror=True)
    s.arm.trim('W', edges='b', rows=(0, 10))
    s.leg.shade('white', rows=(5, 12))
    s.foot.shade('coat', tone=3, rows=(9, 12))
    s.head.shade('white')
    s.head.rect('f', 1, 3, 3, 5, 'D').rect('f', 5, 3, 7, 5, 'D')
    k = s.kit
    k.at(0, 8, -0.4, 9.6, 2.6, 9.4, 'F2EEE0')
    for x in (-5, 5):
        for y in (6, 4, 2):
            k.at(x, y, 0.6, 1.8, 1.7, 3.4, 'E6E2D4')
    k.at(0, 3, -5.2, 3, 6, 1.6, 'E6E2D4')
    k.at(0, 0, -5.4, 3.6, 1.4, 1.2, '1E2A26')


@humanoid('twin_valet')
def twin_valet(s):
    """The Valet: a long black coat, white gloves, and where the face should be a silver tray held up to look into."""
    s.ramp('coat', ['3E4050', '262834', '171822', '0C0D14'], 'CcdD')
    s.ramp('white', ['FFFFFF', 'E2E6EC', 'A8B0BC'], 'Wwl')
    s.cover('coat')
    s.body.rect('f', 3, 0, 5, 6, 'W').rect('f', 2, 1, 3, 2, 'w').rect('f', 5, 1, 6, 2, 'w')
    s.body.vline('b', 4, 4, 12, 'D')
    s.arm.shade('white', rows=(9, 12))
    k = s.kit
    k.at(0, 4, 0, 8.6, 8.6, 8.6, '171822')
    k.at(0, 4.2, 5, 8.4, 10, 0.7, 'C8D0DC')
    k.at(0, 4.2, 5.4, 6.6, 8.2, 0.3, 'EEF4FA', glow=True)
    k.at(0, 9, 0, 9.4, 1, 9.4, '0C0D14')
    k.at(0, 11.4, 0, 6.6, 4, 6.6, '171822')
    k.at(0, 9.9, 0, 6.9, 0.8, 6.9, '8A2438')


# Where they keep it.

import places_twin  # noqa: E402

places_twin.draw(c)
