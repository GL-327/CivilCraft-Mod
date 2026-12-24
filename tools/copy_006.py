"""Copy 6, Dry Sea: salt white and bone under a white sky that does not move, with old brass, hull rust and the last of the blue."""

from copykit import *  # noqa: F401,F403

c = Copy('6')
c.world(sky=0xF4F2EA, fog=0xEEE8DA, clouds=0xFFFFFF, cloud_height=320, sun_at=12, daylight=1.0, sunlight=0xFFFFF4, light=0x121212, fog_end=280,
        mood='minecraft:ambient.underwater.loop.additions.rare')
c.biome('drysea_shelves', grass=0xB8B078, foliage=0xA8A070, water=0x8AA8B8)
c.biome('drysea_reef', grass=0x9A9A80, foliage=0x8A8A70, water=0x6A8A9A, fog=0xE4DED0)
c.biome('drysea_saltpan', grass=0xC8C0A0, foliage=0xB8B090, water=0x9AB8C8, sky=0xFFFFFF, fog=0xFFFFFA, particle='mycelium', chance=0.004)

c.ground('brine_crust', 'crackle', 0xEEEAE0, accent=0xC4BCAC)
c.ground('seabed_silt', 'sand', 0x8A8A84, accent=0x6A6A66)
c.ground('bleached_reef', 'bubbles', 0xE8E0D0, accent=0xC0B098)
c.ore('brinestone', 0xF0ECE2, 'clump', 'crust', 'cube', host='seabed_silt')
c.ore('hullrust', 0xA8542A, 'ring', 'lump', 'plate')
c.ore('pearlslate', 0xDCD2EC, 'bead', 'beads', 'bead')
c.ore('deepblue', 0x2A62C8, 'drop', 'shards', 'gem')
c.icon('tideless_earbone', 0xE8E0CC, ['', '.....2222', '...221111222', '..2111111112', '.21112222112', '.2112kkkk213', '.212k....k23', '.212k....k23', '.2112kkk2233',
                                      '..21122223333', '..222111123334', '...233333334', '....3444443', '......444'], k=0x6A5E4A)
c.food('dried_fish', 'skewer', 0xB89A6A, a=0xD8C090, b=0x8A6A3A, c=0x5A4A3A)
c.food('bottled_sea', 'jar', 0x3A7AC8, a=0x8AC0E8, b=0xE8F4FF)

brass = c.mat('c6_brass', 'metal', 0xC89A4A)
canvas = c.mat('c6_canvas', 'cloth', 0x8A7E60)
rust = c.mat('c6_hullrust', 'metal', 0xA8542A)
pearl = c.mat('c6_pearl', 'crystal', 0xE0D8F0)
blue = c.mat('c6_deepblue', 'energy', 0x2A6AD8)
bone = c.mat('c6_bone', 'clay', 0xE8E0CC)
salt = c.mat('c6_salt', 'crystal', 0xF4F0E8)
rope = c.mat('c6_rope', 'wrap', 0xB8A070)


# Gear. What a ship carries, kept by people who never got to use it on water.

@model('tideless_harpoon', grip=(8, 6), motion='polearm')
def tideless_harpoon(m):
    m.box(7.2, -12, 7.2, 8.8, 22, 8.8, 'wood_dark_oak')
    for y in range(-4, 6, 2):
        m.box(6.9, y, 6.9, 9.1, y + 1, 9.1, rope)
    m.ring(8, -12.4, 1.8, 0.8, 0.8, brass)
    m.box(6.8, 21, 6.8, 9.2, 23.4, 9.2, brass)
    # A long head with two barbs turned back, for something that will not want to come.
    m.spike(8, 23.4, 8, 31.8, 3.2, rust)
    m.spike(8.6, 25.6, 12.4, 22.4, 1.6, rust)
    m.spike(7.4, 25.6, 3.6, 22.4, 1.6, rust)
    m.box(7.5, 26, 7.3, 8.5, 29, 8.7, salt)
    m.ribbon([(8.8, 21), (12, 16), (11, 9), (13.6, 2)], 0.7, 0.7, 0.7, rope)
    m.box(7.3, 21.8, 8.9, 8.7, 22.6, 9.4, blue, glow=True)


@model('last_watch_cutlass', grip=(8, 1), motion='greatsword')
def cutlass(m):
    haft(m, -4, 4, 2.0, 'leather_dark', brass, [(-3, -2), (1, 2)])
    # A basket of brass round the hand, and a short heavy blade with a curve to it.
    m.arc(8, 1, 4.6, 180, 360, 0.9, 1.0, brass)
    m.box(3.2, 3.6, 7, 12.8, 5, 9, brass)
    m.ribbon([(8, 5), (7.4, 12), (6.9, 18), (7.8, 23), (10.4, 27.6)], 3.6, 1.6, 1.0, rust, edge=salt, edge_width=0.8)
    m.box(7.4, 6, 7.6, 8.6, 14, 8.4, 'steel')
    m.box(7.4, -4.6, 7.4, 8.6, -3.4, 8.6, pearl, glow=True)


@model('sounding_lead', grip=(8, 0), motion='hammer')
def sounding_lead(m):
    haft(m, -8, 14, 1.8, rope, brass, [(-6, -5), (4, 5), (10, 11)])
    # The lead: a long weight with a cup in its foot for the tallow that brings up the bottom.
    m.cone(8, 14, 16, 3.2, 4.6, 'dark_iron', steps=2)
    m.box(3.4, 16, 3.4, 12.6, 26, 12.6, 'dark_iron')
    m.cone(8, 26, 29, 4.6, 2.0, 'dark_iron', steps=3)
    m.ring(8, 29.6, 1.4, 0.6, 0.6, brass)
    for y in (18, 21, 24):
        m.box(3.1, y, 3.1, 12.9, y + 0.7, 12.9, 'cloth_white' if y != 21 else 'cloth_red')
    m.box(5.6, 15.4, 5.6, 10.4, 16.2, 10.4, blue, glow=True)


bow('salted_bow', bone, rope, rust, accent=pearl, glow=blue, length=34, style='curved', string='white_wool')


@model('ghost_tide_staff', grip=(8, 2), motion='staff')
def ghost_tide_staff(m):
    haft(m, -8, 18, 1.7, 'wood_birch', rope, [(-7, -6), (8, 9)])
    # A glass float in a net, with the last of the blue still inside it.
    m.crystal(8, 18, 27.6, 4.2, 'glass_blue', facets=8)
    m.crystal(8, 20, 25.6, 2.2, blue, facets=8, glow=True)
    m.ring(8, 22.8, 4.4, 0.5, 4.4, rope, segs=10)
    m.box(7.6, 17, 3.6, 8.4, 28, 4.2, rope)
    m.box(7.6, 17, 11.8, 8.4, 28, 12.4, rope)
    m.box(7.2, 27.6, 7.2, 8.8, 29.2, 8.8, brass)
    m.spike(8, -8, 8, -12, 1.8, bone)


pickaxe('brine_pick', rust, 'wood_dark_oak', brass, accent=salt, length=22, style='curved')
toolaxe('hull_axe', rust, 'wood_dark_oak', rope, accent=brass, length=21, style='felling')
shovel('silt_scoop', brass, 'wood_birch', rust, length=24, style='scoop')
hoe('kelp_rake', rust, 'wood_birch', rope, length=26, style='sickle')
fishing_rod('dry_line', 'wood_bamboo', rope, brass, glow=blue, length=36, style='reel')


@model('deep_weight', kind='block')
def deep_weight(m):
    m.box(3, 1, 4, 13, 6, 12, 'dark_iron')
    m.box(2.6, 5.6, 3.6, 13.4, 6.4, 12.4, brass)
    m.arc(8, 6.4, 3, 0, 180, 1.0, 1.0, brass)
    m.box(6, 2, 3.6, 10, 4.4, 4.2, blue, glow=True)


@model('last_bubble', kind='block')
def last_bubble(m):
    m.cone(8, 1, 9, 4.4, 4.0, 'glass', steps=3)
    m.cone(8, 9, 12, 2.0, 1.4, 'glass', steps=2)
    m.box(6.6, 12, 6.6, 9.4, 14, 9.4, 'wood_oak')
    m.box(6.4, 4, 6.4, 9.6, 7.2, 9.6, pearl, glow=True)


@model('listening_shell', kind='block')
def listening_shell(m):
    # A conch lying on its side: a long whorled cone, the lip flared open and the blue inside it.
    m.cone(9, 2, 15, 5.4, 0.6, bone, steps=6, facets=8, lean=68)
    for i, x in enumerate((6.5, 9.5, 12.5)):
        m.rbox(x, 5.2 - i * 0.3, 8, 0.8, 5.6 - i * 1.4, 6.6 - i * 1.6, salt, axis='z', angle=-20)
    m.rbox(3.2, 4.6, 8, 1.4, 6.8, 7.2, pearl, axis='z', angle=-22)
    m.rbox(3.0, 4.6, 8, 0.8, 4.4, 4.6, blue, axis='z', angle=-22, glow=True)


icons('diving_dress', main=canvas, trim=brass, dark='coal', accent=rust, lit=blue, helm='helm', face='open', top='ridge', arms='sleeves', front='core', legs='full', boots='tall')


@armor('diving_dress')
def diving_dress(s):
    """A standard diving dress for a sea that is not there: a round brass helmet with three portholes and a grille, a brass corselet
    bolted at the collar, lead weights on the chest, the air hose down the back and boots soled with lead."""
    s.ramp('brass', ['FFE09A', 'D8A848', 'A07028', '5E400E'], 'GgQq')
    s.ramp('glass', ['7AC8D8', '2A6878', '143844'], 'WwV')
    s.ramp('canvas', ['C8B890', '9A8A64', '6A5E40', '3E3624'], 'CcdD')
    s.ramp('lead', ['8A8E96', '5E626A', '3A3E46'], 'LlN')
    s.dot('B', 0xFFF0C0)
    s.dot('H', 0xE8FFFF)
    h = s.head
    h.shade('brass')
    h.map('f', ['gQqqqqQg', 'QqWWWWqQ', 'qWHwwwWq', 'qWwwwwWq', 'qWwwwVWq', 'QqWWWWqQ', 'gQBqqBQg', 'GgGgGgGg'])
    h.map('r', ['GgggggQq', 'gQqqqQgq', 'gqWHwqgq', 'gqwwVqgq', 'gQqqqQgq', 'GggggggQ', 'gBggBggq', 'GgGgGgGq'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['GgggggQq', 'gggggggq', 'ggQQQQgq', 'ggQLLQgq', 'ggQLLQgq', 'ggQQQQgq', 'gBggggBq', 'GgGgGgGq'])
    h.map('t', ['GGggggQq', 'GggggggQ', 'gggQQggq', 'ggQLLQgq', 'ggQLLQgq', 'gggQQggq', 'QggggggQ', 'qQqqqqQq'])
    s.hat.map('f', ['........', '........', '..q..q..', '..q..q..', '..q..q..', '........', '........', '........'])
    b = s.body
    b.shade('canvas')
    b.map('f', ['GgGGGGgQ', 'gBgggBgq', 'QqgggqQq', 'CcLLLLcd', 'CcLNNLcd', 'CcLLLLcd', 'CccccccD', 'NNNNNNNN', 'CcccdccD', 'CcdccdcD', 'CccdcccD', 'DdDDdDDD'])
    b.map('b', ['GgGGGGgQ', 'gBggggBq', 'QqgLLgqQ', 'CcdLLdcD', 'CcdLlLcD', 'CccLLccD', 'CcdLLdcD', 'NNNNNNNN', 'CccdccdD', 'CcdcccdD', 'CccccdcD', 'DdDdDdDD'])
    b.checker('canvas', 2)
    a = s.arm
    for face in 'frbl':
        a.map(face, ['GgGQ', 'gBgq', 'CccD', 'CcdD', 'CccD', 'CcdD', 'dccD', 'CcdD', 'CccD', 'LlLN', 'NNNN', 'CcdD'])
    a.map('t', ['GGGg', 'GggQ', 'gggQ', 'gQQQ'])
    w = s.waist
    w.shade('canvas', rows=(6, 12), faces='rflb')
    for face in 'fb':
        w.map(face, ['NNNNNNNN', 'CcccdccD', 'CcdcccdD', 'CccccccD', 'CcdccdcD', 'DdDdDdDd'], y=6)
    w.map('r', ['NNNN', 'CccD', 'CcdD', 'CccD', 'CcdD', 'DdDd'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    for face in 'frbl':
        g.map(face, ['CccD', 'CcdD', 'CccD', 'dccD', 'LllN', 'LllN', 'CcdD', 'CccD', 'CcdD', 'dccD', 'CccD', 'DdDd'])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['LllN', 'LllN', 'LlNN', 'GgGQ', 'LlLN', 'NNNN'], y=6)
    f.map('f', ['LllN', 'LllN', 'GGgQ', 'GgGQ', 'LlLN', 'NNNN'], y=6)
    f.shade('lead', faces='u')


# The crew of the Patience, and what came down out of the dry with them.

@humanoid('drysea_beached_hand')
def beached_hand(s):
    """A deckhand in a striped jersey gone stiff with salt, a woollen cap and a crust of white over one side of the face."""
    s.ramp('jersey', ['D8D8E0', 'A8AAB8', '6A6E80'], 'JjK')
    s.ramp('stripe', ['3A4A78', '24304E'], 'Ss')
    s.ramp('skin', ['B8A890', '8A7A64', '5A4E40'], 'Hhk')
    s.cover('jersey')
    for y in (1, 3, 5, 7, 9):
        s.body.rect('f', 0, y, 8, y + 1, 'S').rect('b', 0, y, 8, y + 1, 's')
    s.arm.tile(['JJJJ', 'SSSS'], faces='rflb')
    s.leg.shade('stripe', tone=1)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'k').rect('f', 5, 3, 7, 4, 'k').rect('f', 2, 6, 6, 7, 'k').rect('f', 4, 0, 8, 8, 'J').rect('f', 5, 3, 7, 4, 'K')
    k = s.kit
    k.at(0, 8.6, 0, 9.2, 2.4, 9.2, '6A2A2A')
    k.at(0, 10.2, 0, 5, 1.2, 5, '8A3A3A')
    k.at(2.4, 4, 4.4, 4, 6, 1.2, 'F0ECE2')
    k.at(3.2, 1.4, 3.6, 3, 2, 2, 'E0DCD0')


@humanoid('drysea_shellback')
def shellback(s):
    """Something living in a dented diving helmet the way a crab lives in a shell. One porthole is lit from inside."""
    s.ramp('body', ['C8B8A0', '9A8A70', '6A5E48', '3E3626'], 'BbdD')
    s.ramp('rust', ['D88A50', 'A8542A', '6A3014'], 'Rrx')
    s.cover('body')
    s.body.tile(['Bbdb', 'bdbD'], faces='rflb')
    s.body.rect('f', 0, 0, 8, 2, 'r').rect('b', 0, 0, 8, 2, 'r')
    s.head.shade('rust')
    k = s.kit
    k.at(0, 4.4, 0, 10.4, 10, 10.4, 'C89A4A')
    k.at(0, 10.2, 0, 7, 1.6, 7, 'D8A848')
    k.at(0, 0, 0, 11, 1.4, 11, 'A07028')
    k.at(0, 5, 5.3, 4.4, 4.4, 0.6, '5E400E')
    k.at(0, 5, 5.5, 3.2, 3.2, 0.4, '7AE8F8', glow=True)
    k.at(5.3, 5, 0, 0.6, 3.6, 3.6, '5E400E')
    k.at(5.5, 5, 0, 0.4, 2.4, 2.4, '2A6878')
    k.at(-3, 9.4, 3, 2, 1, 2, 'E8E0D0')


@humanoid('drysea_netman')
def netman(s):
    """The Netman: a fisherman in oilskins with a sou'wester and a net hung over his head and shoulders, still catching."""
    s.ramp('oil', ['F8D858', 'D8A830', '9A7418', '5A420A'], 'OoyY')
    s.ramp('net', ['D8C898', 'A8986A'], 'Nn')
    s.cover('oil')
    s.body.rect('f', 3, 0, 5, 12, 'y').rect('f', 0, 8, 8, 9, 'Y')
    for x in range(0, 8, 2):
        s.body.vline('f', x, 0, 6, 'N').vline('b', x, 0, 7, 'N')
    s.body.rect('f', 0, 2, 8, 3, 'n').rect('f', 0, 5, 8, 6, 'n')
    s.head.shade('oil', tone=2)
    s.head.rect('f', 1, 3, 3, 4, 'Y').rect('f', 5, 3, 7, 4, 'Y')
    k = s.kit
    k.at(0, 8.8, 0.6, 11, 0.8, 12, 'D8A830')
    k.at(0, 10, -0.4, 8.6, 2.4, 8.6, 'F8D858')
    k.at(0, 6, -5.2, 10.4, 6, 0.6, 'D8A830')
    for x in (-4.6, -1.6, 1.6, 4.6):
        k.at(x, 4.6, 5.0, 0.4, 7, 0.4, 'D8C898')
    k.at(0, 7.6, 5.0, 9.6, 0.4, 0.4, 'D8C898')
    k.at(0, 3.0, 5.0, 9.6, 0.4, 0.4, 'D8C898')


# Where it ran aground, and what people did there afterwards.
import places_drysea  # noqa: E402

places_drysea.draw(c)
