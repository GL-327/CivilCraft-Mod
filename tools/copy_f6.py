"""Copy F6, Repotted: the pot plant from Windowsill grown again out of bone. Pots the size of hills, white hard plants and saucers of red sap."""


import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f6')
c.world(sky=0xE9DDD0, fog=0xE8C8BC, clouds=0xF4EEE6, cloud_height=300, fog_end=300, sun_at=40, daylight=0.85, stars=0.0, sunlight=0xFFD8C0, light=0x3C2E2A,
        music='minecraft:music.game', particle='white_ash', chance=0.004)
c.biome('pot_rows', grass=0xE4DCC8, water=0xB83A3A, sky=0xE9DDD0, fog=0xE8C8BC, particle='white_ash', chance=0.004, temp=0.8)
c.biome('cracked_pots', grass=0xD8CFB8, water=0xA83030, sky=0xE4D6CA, fog=0xE2BCB0, particle='spore_blossom_air', chance=0.005, temp=0.9)
c.biome('sap_saucers', grass=0xEAD8C8, water=0xC83C3C, sky=0xEDDDD2, fog=0xEEC8C0, particle='dripping_water', chance=0.004, temp=0.7)
c.biome('pith_fields', grass=0xDCD2C0, water=0xA03838, sky=0xE0D4C8, fog=0xDDBFB4, fog_end=210, particle='white_ash', chance=0.006, temp=0.8)

c.ground('repotted_sherd', 'crackle', 0xB8603A, accent=0x7E3820, second=0xDA8C62)
c.ground('repotted_bone', 'ribs', 0xEDE6D4, accent=0xC4B9A0, second=0xFBF8EE)
c.ground('repotted_soil', 'speckle', 0x2E2420, accent=0x5A4A3C, second=0xE8E0CC)
c.ground('repotted_pith', 'bubbles', 0xDCD2C0, accent=0xA89C86)
c.ore('repotted_sherdstone', 0xE8A070, 'clump', 'lump', 'plate', host='repotted_sherd')
c.ore('repotted_rootbone', 0xF4EEDC, 'wire', 'crust', 'rod', host='repotted_soil')
c.ore('repotted_saucer_tin', 0xB4BCC4, 'ring', 'flakes', 'disc', host='repotted_bone')
c.ore('repotted_pithpearl', 0xF2D8D8, 'bead', 'beads', 'bead', host='repotted_pith')
c.icon('repotted_core', 0xE8DCC4, ['', '', '.....2..2', '....212312', '...21312313', '..2131312134', '.21321113214', '.31211r1121', '.2131rRr1314', '.31211r1121', '..2131312134', '...21312314', '....213124', '.....3.34', '......4'],
       r=0xD04040, R=0xF08080)
c.icon('repotted_seed', 0xEFE6D0, ['', '', '', '', '......2', '.....212', '....21112', '....21r12', '...21rR12', '....21r12', '....21112', '.....212', '......2'], r=0xC03838, R=0xF07070)
c.icon('repotted_can', 0xB8BCC0, ['', '', '..........3', '.........32', '...22222.32', '..211111132', '.21111111132', '.2111rrrr12', '.211rRRRr12', '.2111rrrr12', '.21111111134', '..2111111334', '...3333334'], r=0xB03030, R=0xE06060)
c.food('repotted_pith_bread', 'loaf', 0xE4D8BC, a=0xF6EEDA, b=0xB8A988, c=0x8A7A5C)
c.food('repotted_sap_flask', 'flask', 0xE8D8D0, a=0xC83838, b=0xF07878, c=0x802020)

sherd = c.mat('cf06_sherd', 'clay', 0xC26A3E)
bone = c.mat('cf06_bone', 'enamel', 0xEDE6D2)
tin = c.mat('cf06_tin', 'metal', 0xB4BCC4)
soilm = c.mat('cf06_soil', 'satin', 0x2E2420)
pith = c.mat('cf06_pith', 'rock', 0xDCD2C0)
sapm = c.mat('cf06_sap', 'crystal', 0xC83A3A)
glow = c.mat('cf06_glow', 'energy', 0xF06060)


@model('repotted_splitter', grip=(8, 1))
def splitter(m):
    """A wall of a broken pot cut to a blade: a long jagged shard of terracotta with a white crack down its middle and a root growing out of the grip into a crossguard of twigs."""
    haft(m, -6, 5, 1.7, bone, soilm, [(-5, -1)], cap=bone)
    m.box(3.4, 5, 7.2, 12.6, 6.4, 8.8, bone)
    m.crystal(3.6, 5.4, 11.5, 1.0, bone, tip=0.2, lean=-2.4, facets=5)
    m.crystal(12.4, 5.4, 11.5, 1.0, bone, tip=0.2, lean=2.4, facets=5)
    m.crystal(8, 5.4, 9, 0.9, bone, tip=0.2, lean=0, facets=5, zc=5.4)
    for i in range(15):
        w = max(0.5, 3.4 * (1 - i / 17.0)) + (0.9 if i % 3 == 0 else 0)
        m.box(8 - w, 6.4 + i * 1.65, 7.2, 8 + w + (0.7 if i % 4 == 1 else 0), 8.0 + i * 1.65, 8.8, sherd)
    m.box(7.6, 7.4, 8.8, 8.4, 28, 9.1, bone)
    m.box(7.9, 7, 6.9, 8.4, 20, 7.2, sapm)


@model('repotted_graft', grip=(8, 1), motion='dagger')
def graft(m):
    """A grafting knife: a short curved blade with a thin red edge and a handle of a bone twig bound in white tape."""
    haft(m, -4, 4, 1.5, bone, bone, [(-3, 0)], cap=sherd)
    m.box(6.4, 4, 7.0, 9.6, 5.2, 9.0, tin)
    m.arc(5.2, 6, 6.4, -20, 80, 2.2, 1.4, tin)
    m.arc(5.2, 6, 7.5, -10, 85, 0.7, 1.2, sapm)
    m.crystal(11, 3, 9, 0.7, bone, tip=0.2, lean=2.2, facets=5)
    m.box(9, 4.2, 7.3, 10, 6, 8.7, soilm)


@model('repotted_trellis', grip=(8, 6), motion='polearm')
def trellis(m):
    """A trellis pole: a tall bone pole with lattice rungs lashed across it and a small bone flower open at the top."""
    m.rod(8, -8, 28, 1.6, bone)
    for i in range(7):
        y = -4 + i * 4
        m.box(3.4, y, 7.4, 12.6, y + 0.9, 8.6, bone)
        m.box(3.0 + (i % 2) * 0.8, y - 0.6, 7.2, 4.0 + (i % 2) * 0.8, y + 1.6, 8.8, soilm)
    for x in (3.8, 12.2):
        m.rod(x, -4, 24, 0.8, bone)
    m.crystal(8, 27, 31, 1.4, bone, tip=0.2, lean=0, facets=6)
    for lean in (-2.4, 2.4):
        m.crystal(8, 26, 30, 1.0, bone, tip=0.2, lean=lean, facets=5)
    m.box(7.4, 29, 7.4, 8.6, 31, 8.6, sapm, glow=True)


@model('repotted_mallet', grip=(8, 0), motion='axe')
def mallet(m):
    """A mallet whose head is a clay pot turned on its side and cracked: the rim is the striking face and the bone handle comes out of the hole in the bottom."""
    haft(m, -8, 16, 1.7, bone, soilm, [(-7, -3), (4, 8)], cap=bone)
    m.cone(8, 14, 20, 3.0, 5.6, sherd, steps=4, facets=12)
    m.box(1.6, 20, 1.6, 14.4, 22.4, 14.4, sherd)
    m.box(2.2, 21.4, 2.2, 13.8, 22.6, 13.8, soilm)
    m.box(6.8, 14.4, 0.6, 7.6, 22, 1.2, bone)
    m.box(10.4, 17, 14.8, 11.2, 22.4, 15.4, bone)
    m.crystal(8, 22.4, 28, 1.4, bone, tip=0.2, lean=1.8, facets=5)


@model('repotted_siphon', grip=(8, 0), motion='staff')
def siphon(m):
    """A siphon on a stalk: a hollow bone straw rising out of a glass bulb of red sap, with a bone leaf either side of the bulb."""
    haft(m, -10, 9, 1.5, bone, soilm, [(-9, -5)], cap=sherd)
    m.box(5.0, 9, 6.0, 11.0, 18, 10.0, sapm)
    m.box(5.6, 9.6, 6.6, 10.4, 15, 9.4, glow, glow=True)
    m.box(6.2, 18, 6.8, 9.8, 19.4, 9.2, bone)
    m.rod(8, 19, 25, 1.0, bone)
    m.crystal(8, 24, 29, 1.1, bone, tip=0.3, lean=2.0, facets=5)
    for sign in (-1, 1):
        m.crystal(8 + sign * 3.6, 10, 18, 1.2, bone, tip=0.2, lean=sign * 3.2, facets=5)


pickaxe('repotted_bone_pick', bone, 'wood_dark_oak', sherd, accent=sapm, length=22, style='mattock')
toolaxe('repotted_root_axe', sherd, 'wood_dark_oak', bone, accent=tin, length=21, style='broad')
shovel('repotted_pot_spade', sherd, 'wood_dark_oak', bone, length=24, style='scoop')
hoe('repotted_furrow_hoe', bone, 'wood_dark_oak', sherd, length=24, style='hoe')
fishing_rod('repotted_sap_rod', 'wood_dark_oak', bone, sherd, accent=sapm, length=36, style='plain')


@model('repotted_root_tag', kind='block')
def root_tag(m):
    m.box(7.6, 1, 7.4, 8.4, 14, 8.6, bone)
    m.box(4, 3, 7.0, 12, 11, 9.0, bone)
    m.box(5, 4, 6.8, 11, 10, 7.1, soilm)
    m.box(6.2, 6, 6.7, 9.8, 8, 6.9, sapm)
    m.box(7.2, 11, 6.8, 8.8, 13, 7.2, sherd)


@model('repotted_pith_pouch', kind='block')
def pith_pouch(m):
    m.cone(8, 1, 10, 5.2, 3.2, pith, steps=4, facets=10)
    m.box(6, 10, 6, 10, 12.4, 10, soilm)
    m.crystal(8, 11, 16, 1.0, bone, tip=0.2, lean=1.6, facets=5)
    m.box(6.2, 3, 3.0, 9.8, 7, 3.6, sapm)


@model('repotted_grow_bag', kind='block')
def grow_bag(m):
    m.box(3.5, 1, 4.5, 12.5, 11, 11.5, soilm)
    m.box(3.2, 10, 4.2, 12.8, 12, 11.8, sherd)
    m.crystal(8, 11, 17, 1.3, bone, tip=0.2, lean=0, facets=6)
    m.crystal(8, 11, 15, 1.0, bone, tip=0.2, lean=2.8, facets=5)
    m.box(7, 5, 3.9, 9, 8, 4.3, sapm, glow=True)


@model('repotted_cracked_helmet', kind='worn', gui=ICON_VIEW)
def cracked_helmet(m):
    """A clay pot worn upside down with the crack running across it: the rim is at the neck, a slit shows two red lights and bone roots come out of the break and climb the sides."""
    m.cone(8, 2.6, 12, 7.8, 4.6, sherd, steps=4, facets=12)
    m.box(0.4, 2.6, 0.4, 15.6, 4.2, 15.6, sherd)
    m.box(2.6, 6.2, 0.3, 13.4, 8.6, 1.0, soilm)
    m.box(4.2, 6.8, 0.2, 5.6, 7.8, 0.5, glow, glow=True)
    m.box(10.4, 6.8, 0.2, 11.8, 7.8, 0.5, glow, glow=True)
    m.box(9.8, 8.6, 0.2, 10.6, 14.6, 0.8, bone)
    m.box(7, 12, 7, 9, 12.6, 9, soilm)
    m.crystal(14.4, 6, 16, 1.2, bone, tip=0.2, lean=-2.6, facets=5, zc=5)
    m.crystal(1.6, 5, 14, 1.0, bone, tip=0.2, lean=2.4, facets=5, zc=10)
    m.crystal(8, 12, 22, 1.3, bone, tip=0.2, lean=3.6, facets=5)


@model('repotted_cracked_chestplate', kind='worn', gui=ICON_VIEW)
def cracked_chestplate(m):
    """A ribcage of bone grown over the chest in a lattice with sap showing red in the gaps, one broken plate of pot on the left shoulder and a bare root pushing up from the right like an antler."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, soilm)
    for y in (3.4, 5.6, 7.8, 10.0):
        m.box(3.6, y, 5.0, 12.4, y + 1.2, 11.0, bone)
    m.box(7.4, 2.6, 4.8, 8.6, 13, 5.4, bone)
    m.box(5.4, 4.6, 4.6, 6.4, 9, 5.0, sapm, glow=True)
    m.box(9.6, 4.6, 4.6, 10.6, 9, 5.0, sapm, glow=True)
    m.box(0.2, 10.4, 4.4, 5, 12.6, 11.6, sherd)
    m.box(0.6, 12.6, 4.8, 3.8, 13.6, 11.2, sherd)
    m.box(11, 10.8, 5, 15.8, 12, 11, bone)
    m.crystal(14, 11, 23, 1.6, bone, tip=0.2, lean=-2.0, facets=6)
    m.crystal(14, 16, 22, 1.0, bone, tip=0.2, lean=2.4, facets=5)
    m.crystal(2.4, 12.6, 19, 1.1, bone, tip=0.2, lean=-1.4, facets=5)


icons('repotted_cracked', pieces=('leggings', 'boots'), main=bone, trim=sherd, dark=soilm, accent=sapm, lit=glow, legs='wraps', boots='boots')


@armor('repotted_cracked')
def cracked(s):
    """A cracked pot for a helmet with the rim at the neck, bone roots out of the crack and over the body in a lattice, red sap in the gaps and a plate of pot broken on one shoulder."""
    s.ramp('sherd', ['E8A074', 'C26A3E', '8E4528', '5A2814'], 'CcdD')
    s.ramp('bone', ['FFFBF0', 'EDE6D2', 'C9BEA4', '968A70'], 'BbnN')
    s.ramp('sap', ['F08080', 'D04040', '801818'], 'RrQ')
    s.ramp('dark', ['3A2C26', '221814'], 'Kk')
    s.dot('L', 0xFF6060)

    h = s.head
    h.shade('sherd')
    h.map('f', ['CcCccCcd', 'cBbccnCd', 'ccBcccdd', 'cKKKKKKd', 'cKLKKLKd', 'CcBcccCd', 'BbnBBbnB', 'dDdDDdDD'])
    h.map('r', ['CcCccCcd', 'cBbBccCd', 'CcBcccCd', 'ccCBbccd', 'CcBcccCd', 'CcCBnCcd', 'BbnBBbnB', 'dDdDDdDD'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['CcCccCcd', 'cBbBBnCd', 'CcBcccCd', 'ccBccBcd', 'CcBcBccd', 'CcCBnCcd', 'BbnBBbnB', 'dDdDDdDD'])
    h.map('t', ['CcccCcCd', 'cCBbcccd', 'cBbCcDcd', 'cCBDDbcd', 'cDcBbDcd', 'cCcDBcCd', 'CcccBbcd', 'dDdDDdDD'])
    s.hat.map('f', ['.B...B..', '.Bn..nB.', '..B..B..', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['..B.....', '.Bn.....', '.nB.....', '..nB....', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['.B..B...', '.Bn.nB..', '..B.Bn..', '..nB.B..', '........', '........', '........', '........'])
    s.hat.map('t', ['..B..B..', '.BnB.nB.', 'BnBBBnBn', '.BnBnBn.', '..BnBn..', '...Bn...', '........', '........'])

    b = s.body
    b.shade('bone')
    b.map('f', ['CcCBBcCd', 'BbnBBnbB', 'BnBbbBnB', 'bBnKKnBb', 'BnBrrBnB', 'bBnKKnBb', 'BnBrrBnB', 'bBnKKnBb', 'BnBnnBnB', 'CcCCccCd', 'BbnBBnbB', 'dDdDDdDD'])
    b.map('b', ['CcCBBcCd', 'BbnBBnbB', 'BnBbbBnB', 'bBnBBnBb', 'BnbBBbnB', 'bBnBBnBb', 'BnbBBbnB', 'bBnBBnBb', 'BnBnnBnB', 'CcCCccCd', 'BbnBBnbB', 'dDdDDdDD'])
    for face in 'rl':
        b.map(face, ['CccD', 'BbnN', 'bBnN', 'BKrN', 'bBnN', 'BKrN', 'bBnN', 'BKrN', 'bBnN', 'CccD', 'BbnN', 'dDDD'])
    b.map('t', ['CcCBBcCd', 'cBbBBnCd', 'cBBBBBcd', 'dDDDDDDD'])
    a = s.arm
    a.shade('bone')
    for face in 'frbl':
        a.map(face, ['CcCd', 'CccD', 'BbnN', 'bBnN', 'BKnN', 'bBnN', 'BnbN', 'bBnN', 'BnbN', 'CcCd', 'CccD', 'dDDD'])
    a.map('t', ['CccD', 'CccD', 'CccD', 'dDDD'])
    w = s.waist
    w.shade('bone')
    for face in 'fb':
        w.map(face, ['CcCCccCd', 'BbnBBnbB', 'bBnBBnBb', 'BnBnnBnB', 'CcCCccCd', 'dDdDDdDD'], y=6)
    for face in 'rl':
        w.map(face, ['CccD', 'BbnN', 'bBnN', 'BnBn', 'CccD', 'dDDD'], y=6)
    g = s.leg
    g.shade('bone')
    for face in 'frbl':
        g.map(face, ['bBnN', 'BbnN', 'bBnN', 'BnbN', 'CccD', 'CcCD', 'BbnN', 'bBnN', 'BnbN', 'bBnN', 'CccD', 'dDDD'])
    f = s.foot
    f.shade('sherd')
    for face in 'frbl':
        f.map(face, ['CcCd', 'CccD', 'BbnN', 'CcCD', 'cdcD', 'dDDD'], y=6)
    f.map('u', ['dDDd', 'DddD', 'DddD', 'dDDd'])


# Who is still out there.

@humanoid('repotted_sprout')
def sprout(s):
    """A bone sapling that stood up out of its soil: a white stalk of a body, a red bud for a head and thin bone twigs for arms."""
    s.ramp('bone', ['FFFBF0', 'EDE6D2', 'C9BEA4', '968A70'], 'BbnN')
    s.ramp('sap', ['F08080', 'D04040', '801818'], 'RrQ')
    s.cover('bone')
    s.body.rect('f', 3, 1, 5, 11, 'N').vline('f', 4, 0, 12, 'n')
    s.arm.shade('bone', tone=1)
    s.leg.shade('bone', tone=2)
    s.leg.rect('f', 0, 9, 4, 12, 'n').rect('b', 0, 9, 4, 12, 'n')
    s.head.shade('sap')
    s.head.rect('f', 1, 3, 3, 5, 'Q').rect('f', 5, 3, 7, 5, 'Q')
    k = s.kit
    k.at(-3.4, 5.4, 0, 3.0, 0.6, 1.8, 'EDE6D2', rot=('z', 35))
    k.at(3.4, 5.4, 0, 3.0, 0.6, 1.8, 'EDE6D2', rot=('z', -35))
    k.at(0, 6.6, 0, 2.0, 2.4, 2.0, 'D04040')
    k.at(0, 8.2, 0, 0.8, 1.6, 0.8, 'EDE6D2')


@humanoid('repotted_crock')
def crock(s):
    """A cracked pot that walks: a terracotta body split by a white seam, a bone arm out of the crack and a pot rim for a face with two red lights in the dark of it."""
    s.ramp('sherd', ['E8A074', 'C26A3E', '8E4528', '5A2814'], 'CcdD')
    s.ramp('bone', ['FFFBF0', 'EDE6D2', 'C9BEA4', '968A70'], 'BbnN')
    s.cover('sherd')
    s.body.rect('f', 1, 2, 7, 10, 'c').vline('f', 3, 0, 12, 'B').vline('f', 4, 2, 9, 'b')
    s.arm.shade('sherd', tone=1)
    s.leg.shade('sherd', tone=2)
    s.head.shade('sherd')
    s.head.rect('f', 1, 3, 7, 6, 'D').rect('f', 2, 4, 3, 5, 'C').rect('f', 5, 4, 6, 5, 'C')
    k = s.kit
    k.at(0, 5.0, 0, 10.0, 1.6, 10.0, 'C26A3E')
    k.at(-3.2, 2.0, 2.2, 1.2, 5.0, 1.2, 'EDE6D2', rot=('z', 15))
    k.at(3.6, 1.0, 1.4, 1.0, 5.0, 1.0, 'EDE6D2', rot=('z', -20))


@humanoid('repotted_tendril')
def tendril(s):
    """A long loop of root with no body to speak of: a thin pale body, arms to the ground, a bud for a head and rootlets trailing from the feet."""
    s.ramp('bone', ['FFFBF0', 'EDE6D2', 'C9BEA4', '968A70'], 'BbnN')
    s.ramp('sap', ['F08080', 'D04040', '801818'], 'RrQ')
    s.cover('bone')
    s.body.rect('f', 2, 0, 6, 12, 'n').hline('f', 3, 1, 7, 'N').hline('f', 8, 1, 7, 'N')
    s.arm.shade('bone', tone=2)
    s.arm.rect('f', 0, 7, 4, 12, 'n')
    s.leg.shade('bone', tone=1)
    s.head.shade('bone')
    s.head.rect('f', 2, 4, 6, 6, 'Q')
    k = s.kit
    k.at(0, 6.4, 0, 1.4, 2.4, 1.4, 'D04040')
    k.at(-1.8, -6.2, 0, 0.6, 3.2, 0.6, 'EDE6D2', rot=('z', 20))
    k.at(1.8, -6.2, 0, 0.6, 3.2, 0.6, 'EDE6D2', rot=('z', -20))
    k.at(0, -6.6, 1.2, 0.6, 3.4, 0.6, 'C9BEA4', rot=('x', 18))


@humanoid('repotted_walker')
def walker(s):
    """A bone plant that broke its pot and walks: a body of white roots, a lump of the pot still stuck on its back and a bud head with a red centre."""
    s.ramp('bone', ['FFFBF0', 'EDE6D2', 'C9BEA4', '968A70'], 'BbnN')
    s.ramp('sherd', ['E8A074', 'C26A3E', '8E4528', '5A2814'], 'CcdD')
    s.ramp('sap', ['F08080', 'D04040', '801818'], 'RrQ')
    s.cover('bone')
    s.body.rect('f', 1, 1, 7, 11, 'b').rect('f', 1, 2, 7, 4, 'C').vline('f', 4, 4, 12, 'N').vline('f', 2, 5, 11, 'n').vline('f', 6, 5, 11, 'n')
    s.arm.shade('bone', tone=1)
    s.leg.shade('bone', tone=2)
    s.leg.rect('f', 0, 8, 4, 12, 'N').rect('b', 0, 8, 4, 12, 'N')
    s.head.shade('bone')
    s.head.rect('f', 1, 3, 3, 5, 'Q').rect('f', 5, 3, 7, 5, 'Q').hline('f', 6, 2, 6, 'N')
    k = s.kit
    k.at(0, 3.4, -4.0, 7.6, 7.0, 3.0, 'C26A3E')
    k.at(2.4, 2.0, -5.2, 2.4, 3.6, 0.8, 'EDE6D2', rot=('z', 20))
    k.at(0, 7.0, 0, 2.2, 4.0, 2.2, 'EDE6D2', rot=('z', 8))
    k.at(-3.4, 7.8, 0, 1.2, 4.8, 1.2, 'EDE6D2', rot=('z', -30))
    k.at(3.4, 7.2, 0, 1.2, 4.0, 1.2, 'EDE6D2', rot=('z', 30))


# Where they were. A floor is at y 0 and people stand at y 1.

import places_repotted  # noqa: E402

places_repotted.draw(c)
