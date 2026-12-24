"""F11, The Great Pyramid. A builder's level was left in a pit with its line still swinging, and the void made the one place such a thing
would be needed: a pyramid a thousand blocks along each side, half built. Everything there is white stone, white sand and sun-dried brick,
with one red, the paint the masons marked their stones with, and one metal, the bronze of the bob that hangs over it all."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f11')
c.world(sky=0x5E9CD2, fog=0xF0E8D4, clouds=0xFFF8E8, cloud_height=300, fog_start=170, fog_end=800, light=0x1A1712, particle='white_ash', chance=0.0015)
c.biome('white_desert', grass=0xC8BE84, foliage=0xB4AC70, water=0x4FA08C, sky=0x5E9CD2, fog=0xF2EAD6, temp=2.0)
c.biome('great_works', grass=0xC8BE84, foliage=0xB4AC70, water=0x4FA08C, sky=0x5A98D0, fog=0xF4ECD8, particle='white_ash', chance=0.004, temp=2.0)
c.biome('river_strip', grass=0x7FA83C, foliage=0x6E9A34, water=0x3E8A72, sky=0x6CA6D0, fog=0xE4E8CC, temp=1.4)
c.biome('stone_cliffs', grass=0xC0B47C, foliage=0xAEA468, water=0x4FA08C, sky=0x5E9CD2, fog=0xF0E2C4, temp=2.0)
c.biome('work_streets', grass=0xC4B478, foliage=0xA8A05C, water=0x5C9080, sky=0x649ED0, fog=0xEEDFBE, temp=1.8)


def face(name, paint):
    """A block's face, painted a pixel at a time by paint(x, y, noise) with noise from 0 to 1 that runs on over the edge."""
    r = copykit.rng(name)
    soft, fine = copykit._field(r, 4), copykit._field(r, 8)
    im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            im.putpixel((x, y), tuple(int(v) for v in paint(x, y, 0.55 * soft[y][x] + 0.3 * fine[y][x] + 0.15 * r.random())[:3]) + (255,))
    c.faces[name] = im
    c.icons[name] = copykit._cube_icon(im)


def of(colours, v):
    return rgb(colours[min(len(colours) - 1, max(0, int(v * len(colours))))])


SAND = (0xDCD0B4, 0xE4D9C0, 0xEBE2CC, 0xF1E9D6, 0xF7F1E2)
CHALK = (0xC2B69C, 0xCEC3AB, 0xD9CFB9, 0xE3DAC6, 0xECE4D2)
CASED = (0xD9D4C8, 0xE4E0D6, 0xEDEAE2, 0xF4F2EC, 0xFBFAF6)
ROUGH = (0x9E8458, 0xB0966A, 0xBFA67B, 0xCCB58B, 0xD8C39C)
BRICK = (0x8E6C46, 0x9E7B54, 0xAE8B62, 0xBC9A72, 0xC9A983)
OCHRE = (0x8C2F1E, 0xA83C26, 0xBE4A30)


def sand(x, y, n):
    # The wind combs it. Each ripple has a light back and a shaded foot.
    wave = math.sin((y + 1.5 * math.sin((x + 3) / 16 * math.tau) + 0.6 * math.sin(x / 8 * math.tau)) / 16 * math.tau * 3)
    return of(SAND, 0.46 + wave * 0.24 + (n - 0.5) * 0.5)


def chalk(x, y, n):
    # Beds of it lie a hand apart, with a shell here and there.
    bed = (y + int(1.4 * math.sin((x + 4) / 16 * math.tau))) % 8
    if (x, y) in ((3, 5), (4, 5), (4, 6), (11, 12), (12, 12), (12, 11)):
        return rgb(0xF4EEDF)
    return of(CHALK, 0.1 + n * 0.2 if bed == 6 else 0.36 + n * 0.5 + (0.1 if bed == 7 else 0))


def casing(x, y, n):
    # Rubbed until it shone. What is left to see is a vein or two and the light.
    vein = abs((x * 0.6 + y + 3 * math.sin(x / 16 * math.tau)) % 16 - 7) < 0.7
    return of(CASED, 0.6 + (n - 0.5) * 0.36 - (0.16 if vein else 0) - (0.1 if y == 15 or x == 15 else 0))


def core(x, y, n):
    # Split off with wedges and squared by eye: slanting tooth marks, a pit where a wedge went in.
    tooth = (x + y * 2) % 7
    if (x, y) in ((5, 3), (6, 4), (13, 10), (12, 11), (2, 12)):
        return rgb(ROUGH[0])
    return of(ROUGH, 0.3 + n * 0.62 - (0.18 if tooth == 0 else 0) + (0.1 if tooth == 1 else 0))


LEVEL = ('................', '.......##.......', '.......##.......', '......#..#......', '......#..#......', '.....#..#.#.....', '.....#..#.#.....', '....#...#..#....',
         '....########....', '...#....#...#...', '...#....#...#...', '..#....###...#..', '..#....###...#..', '.##.....#....##.', '................', '................')


def marked(x, y, n):
    # The masons' mark: a level with its line, done fast with a brush.
    return of(OCHRE, 0.15 + n * 0.85) if LEVEL[y][x] == '#' else core(x, y, n)


def painted(x, y, n):
    # A line of red paint seen from close to. The brush ran dry here and there.
    if n < 0.2:
        return core(x, y, n + 0.2)
    return of(OCHRE, (n - 0.2) * 1.2 + (0.12 if (y + x // 5) % 5 == 0 else 0))


def brick(x, y, n):
    # Mud, sand and chopped straw, dried in the sun. Four courses to a block.
    row, down = y // 4, y % 4
    along = (x + row * 4) % 8
    if down == 3 or along == 7:
        return of((0x7E5F3C, 0x8A6A46, 0x967650), n)
    if (x * 5 + y * 9) % 37 in (3, 4):
        return rgb(0xDCC488)
    return of(BRICK, 0.28 + n * 0.5 + (0.14 if down == 0 else 0) - (0.1 if along == 0 else 0) + 0.06 * ((row * 3 + (x + row * 4) // 8) % 3 - 1))


face('pyramid_sand', sand)
face('pyramid_chalk', chalk)
face('pyramid_casing', casing)
face('pyramid_core', core)
face('pyramid_marked', marked)
face('pyramid_painted', painted)
face('pyramid_brick', brick)


# the blocks that are no cube

def strands():
    """Rope along its own length: three strands laid over each other, with the light on the back of each."""
    tone = (0x6E4E2E, 0x8E6A42, 0xAE8757, 0xC9A472, 0xDDBE8E)
    im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            k = (x + y) % 6
            im.putpixel((x, y), rgb(tone[(0, 2, 3, 4, 3, 1)[k]]) + (255,))
    return im


def cube(x0, y0, z0, x1, y1, z1, faces, texture='#0', **more):
    return {'from': [x0, y0, z0], 'to': [x1, y1, z1], 'faces': {side: {'uv': uv, 'texture': texture} for side, uv in faces.items()}, **more}


def shaped():
    casing = 'civilcraft:block/pyramid_casing'
    stairs = {'pyramid_casing_stairs' + end: {'parent': 'minecraft:block/' + base, 'textures': {'bottom': casing, 'top': casing, 'side': casing}}
              for end, base in (('', 'stairs'), ('_outer', 'outer_stairs'), ('_inner', 'inner_stairs'))}
    look = {'0': 'civilcraft:block/pyramid_rope', 'particle': 'civilcraft:block/pyramid_rope'}
    long, end = [0, 0, 16, 3], [0, 0, 3, 3]
    flat = {'textures': look, 'elements': [
        cube(0, 0, 6, 16, 2, 10, {'up': [0, 0, 16, 4], 'north': [0, 4, 16, 6], 'south': [0, 6, 16, 8], 'west': [0, 0, 4, 2], 'east': [0, 0, 4, 2]}),
        cube(0, 2, 7, 16, 3, 9, {'up': [0, 9, 16, 11], 'north': [0, 11, 16, 12], 'south': [0, 12, 16, 13], 'west': [0, 0, 2, 1], 'east': [0, 0, 2, 1]})]}
    turned = {side: {'uv': [0, 0, 16, 4], 'texture': '#0', 'rotation': 90} for side in ('north', 'south', 'east', 'west')}
    up = {'textures': look, 'elements': [{'from': [6, 0, 6], 'to': [10, 16, 10], 'faces': turned}]}
    wood, tie, line = {'0': 'minecraft:block/stripped_oak_log', '1': 'civilcraft:block/pyramid_rope', '2': 'civilcraft:block/pyramid_painted', 'particle': 'minecraft:block/stripped_oak_log'}, '#1', '#2'
    every = ('north', 'south', 'east', 'west', 'up', 'down')

    def leg(sign):
        return cube(7.1, -1.6, 6.9, 8.9, 14.6, 9.1, {'north': [7, 0, 9, 16], 'south': [7, 0, 9, 16], 'east': [6, 0, 8, 16], 'west': [6, 0, 8, 16], 'up': [0, 0, 2, 2], 'down': [0, 0, 2, 2]},
                    rotation={'origin': [8, 14, 8], 'axis': 'z', 'angle': 22.5 * sign})
    level = {'textures': wood, 'ambientocclusion': False, 'elements': [
        leg(1), leg(-1),
        cube(3.6, 5.0, 7.3, 12.4, 6.5, 8.7, {side: [0, 6, 9, 7.5] for side in every}),
        # The mark in the middle of the bar. When the line hangs over it, what the level stands on is level.
        cube(7.7, 4.9, 7.2, 8.3, 6.6, 8.8, {side: [0, 0, 1, 2] for side in every}, line),
        cube(6.6, 12.6, 6.4, 9.4, 14.4, 9.6, {side: [0, 0, 3, 2] for side in every}, tie),
        cube(3.2, 4.7, 6.8, 4.6, 6.8, 9.2, {side: [0, 4, 2, 6] for side in every}, tie),
        cube(11.4, 4.7, 6.8, 12.8, 6.8, 9.2, {side: [0, 4, 2, 6] for side in every}, tie)]}
    c.shape(['pyramid_casing_stairs', 'pyramid_rope', 'pyramid_level'], {**stairs, 'pyramid_rope': flat, 'pyramid_rope_up': up, 'pyramid_level': level}, {'pyramid_rope': strands()})


shaped()

# what is dug up, eaten and left behind

c.ore('pyramid_rampstone', 0x94402C, 'shard', 'block', 'plate', host='pyramid_chalk')
c.ore('pyramid_casing_silver', 0x86A6C6, 'bar', 'twins', 'ingot', host='pyramid_chalk')
c.ore('pyramid_haulcopper', 0xDC7434, 'hook', 'beads', 'coil', host='pyramid_chalk')
c.ore('pyramid_capstone_gold', 0xF2B62C, 'star', 'shards', 'gem', host='pyramid_chalk')

c.icon('pyramid_bob_point', 0xC98C3C, [
    '................',
    '..kkkkkkkkkkk...',
    '.k1111222233k...',
    '.k111222233kk...',
    '..kk1111k33k....',
    '...k111223k.....',
    '...k112233k.....',
    '....k1223k......',
    '....k1223k......',
    '.....k12k.......',
    '.....k12k.......',
    '.....k1wk.......',
    '......wk........',
    '......wk........',
    '......w.........',
    '................'], k=0x5A3410, w=0xFFF4D0)
c.icon('pyramid_cone_loaf', 0xCF8F48, [
    '................',
    '.......12.......',
    '......1123......',
    '......1223......',
    '.....112w33.....',
    '.....1122233....',
    '....1w122233....',
    '....11222w33....',
    '...1112222333...',
    '...112w222233...',
    '..11122222w333..',
    '..111222222333..',
    '..kk1222222kk4..',
    '..4kkkkkkkkk44..',
    '...4444444444...',
    '................'], k=0x7A4A22, w=0xF8DCA4)
c.icon('pyramid_barley_beer', 0xB9744A, [
    '................',
    '......f.........',
    '....ffFff.......',
    '...fFFFFff......',
    '...kfffffk......',
    '....1hhh3.......',
    '....11223.......',
    '...1112233......',
    '..111122233.....',
    '..1r12r2r33.....',
    '..1112222334....',
    '..1112222334....',
    '...112223344....',
    '....1222334.....',
    '.....22334......',
    '......334.......'], f=0xF4E2B0, F=0xFFF6DA, k=0x7A4226, h=0xD9A23E, r=0x8C2F1E)

stone = c.mat('cf11_stone', 'rock', 0xF0EAD8)
rough = c.mat('cf11_rough', 'rock', 0xBFA67B)
black = c.mat('cf11_black', 'rock', 0x3E3C44)
gilt = c.mat('cf11_gilt', 'metal', 0xF2BE3C)
bronze = c.mat('cf11_bronze', 'metal', 0xB9803A)
bright = c.mat('cf11_bright', 'metal', 0xF2D494)
copper = c.mat('cf11_copper', 'metal', 0xD07A48)
worn = c.mat('cf11_worn', 'metal', 0xF4C09A)
green = c.mat('cf11_green', 'enamel', 0x5FA88C)
wood = c.mat('cf11_wood', 'wood', 0xB08A56)
dark = c.mat('cf11_dark', 'wood', 0x7A5632)
rope = c.mat('cf11_rope', 'wrap', 0xC4A070)
hide = c.mat('cf11_hide', 'cloth', 0x8A5A3A)
red = c.mat('cf11_red', 'enamel', 0xB23A26)
paint = c.mat('cf11_paint', 'enamel', 0xCC4A30)
clay = c.mat('cf11_clay', 'clay', 0xB4744C)
linen = c.mat('cf11_linen', 'cloth', 0xF2ECDC)
thread = c.mat('cf11_thread', 'cloth', 0xE8DCC0)
plaster = c.mat('cf11_plaster', 'clay', 0xF6F2E8)


@model('pyramid_bob_line', grip=(8, 0), motion='hammer')
def bob_line(m):
    """A plumb bob as big as a head on the end of a short stick: the cord is wound round the stick, goes through a bronze eye and holds up a turned
    bronze bob with a bright band round its widest part, point outwards."""
    haft(m, -9, 6, 1.9, dark, rope, [(-7, -2.6)], cap=bronze)
    m.rod(8, 0.6, 1.6, 4.8, dark).rod(8, 6.4, 7.4, 4.8, dark)
    m.cone(8, 1.6, 4, 1.9, 2.7, rope, steps=2).cone(8, 4, 6.4, 2.7, 1.9, rope, steps=2)
    m.path([(9.6, 5.8), (10.6, 8.2), (8.2, 9.6), (8, 11.4)], 0.7, 0.7, rope)
    m.ring(8, 11.8, 1.5, 0.8, 0.9, bronze, segs=8)
    m.rod(8, 12.6, 14, 3.0, bronze)
    m.cone(8, 14, 17, 1.8, 4.6, bronze, steps=4)
    m.rod(8, 17, 18.8, 10.2, bright)
    m.cone(8, 18.8, 21.4, 4.8, 4.2, bronze, steps=2)
    m.cone(8, 21.4, 29.4, 4.1, 0.8, bronze, steps=8)
    m.cone(8, 29.4, 31.9, 0.8, 0.2, bright, steps=2)


@model('pyramid_slab_saw', grip=(8, -3), motion='greatsword')
def slab_saw(m):
    """A stone saw: a long straight strip of copper without a single tooth, gone green along its back and worn bright along its edge, held stiff by a
    wooden back with rope round it, and at the far end a peg through it for a second pair of hands."""
    haft(m, -11, 1.6, 1.9, dark, rope, [(-9.4, 0)])
    m.box(5.2, 1.4, 6.6, 11.6, 3.4, 9.4, dark)
    m.slab(7.2, 3.4, 10.4, 29, 0.8, copper)
    m.slab(10.0, 4.4, 11.3, 28.2, 0.5, worn)
    m.slab(6.6, 3.4, 7.6, 29, 1.0, green)
    m.slab(5.3, 3.4, 7.0, 25.6, 1.9, wood)
    for y in (5, 11.4, 17.8, 24):
        m.box(5.0, y, 6.7, 8.4, y + 1.3, 9.3, rope)
    m.box(7.8, 26.4, 1.8, 9.6, 28.2, 14.2, dark)
    m.box(7.6, 26.2, 1.4, 9.8, 28.4, 2.6, rope).box(7.6, 26.2, 13.4, 9.8, 28.4, 14.6, rope)
    m.box(10.2, 13.4, 7.5, 11.9, 15.8, 8.5, stone).box(10.6, 9, 7.6, 11.8, 10.2, 8.4, stone).box(10.5, 20.4, 7.5, 11.7, 21.4, 8.5, stone)


@model('pyramid_lever', grip=(8, 2), motion='polearm')
def lever(m):
    """An oak beam that gets thicker towards its foot, with a red cubit mark every so often, bound in rope where hands go and shod at the end
    with a bent copper shoe that has been under a great many stones."""
    m.rod(8, -14, -4, 1.7, wood).rod(8, -4, 8, 2.1, wood).rod(8, 8, 20, 2.6, wood)
    m.rod(8, -15, -14, 2.2, dark)
    for y in (-10.6, -7.2, 11.4, 14.8, 18):
        m.rod(8, y, y + 0.7, 2.9 if y > 8 else 2.2, red)
    for y in (-2.6, -0.8, 1.0, 2.8, 4.6):
        m.rod(8, y, y + 1.5, 2.7, rope)
    m.box(6.2, 19.4, 6.2, 9.8, 24.4, 9.8, copper)
    m.box(6.0, 20.4, 6.0, 10, 21.3, 10, dark).box(6.0, 22.8, 6.0, 10, 23.6, 10, dark)
    m.box(5.6, 24.4, 6.6, 10.4, 27.6, 9.0, copper)
    m.box(5.2, 27.6, 7.2, 10.8, 30.4, 8.6, copper)
    m.box(5.0, 30.4, 7.6, 11, 31.8, 8.4, worn)
    m.box(7.6, 27.6, 6.6, 8.4, 30.6, 7.4, green)


bow('pyramid_rope_bow', dark, rope, bronze, accent=red, length=40, style='recurve', string=rope)


@model('pyramid_setting_staff', grip=(8, 0), motion='staff')
def setting_staff(m):
    """A measuring rod with red and white cubits up it that ends in a level: two gilt legs, a bar across them and a thread down the middle with a
    bob on it."""
    for i, y in enumerate(range(-14, 15, 3)):
        m.box(7.1, y, 7.1, 8.9, y + 3, 8.9, red if i % 2 else linen)
    m.rod(8, -15.6, -14, 2.4, bronze)
    m.box(3.4, 15, 6.8, 12.6, 16.4, 9.2, gilt)
    for sign in (-1, 1):
        m.bar(8 + sign * 4.4, 15.6, 8, 29.4, 1.6, 1.8, gilt)
        m.box(8 + sign * 4.4 - 1.1, 14.4, 6.5, 8 + sign * 4.4 + 1.1, 16.8, 9.5, bright)
    m.box(5, 20.6, 7.2, 11, 21.8, 8.8, gilt)
    m.box(6.4, 28.2, 6.4, 9.6, 30.6, 9.6, rope)
    m.spike(8, 30.2, 8, 31.2, 1.8, bright, depth=1.8, steps=2)
    m.slab(7.85, 18.6, 8.15, 28.4, 0.3, thread)
    m.cone(8, 16.6, 18.8, 0.2, 1.3, bronze, steps=3)
    m.rod(8, 18.6, 19.4, 1.6, bright)


@model('pyramid_pounder', grip=(8, 0))
def pounder(m):
    """A ball of black stone held between the halves of a split stick and tied in with hide. The two sides it is used on have gone pale."""
    haft(m, -7, 12, 1.9, wood, rope, [(-5.2, 1.6)])
    m.bar(7, 10.4, 5, 15, 1.3, 1.6, wood).bar(9, 10.4, 11, 15, 1.3, 1.6, wood)
    m.box(6.2, 11, 6.4, 9.8, 13, 9.6, hide)
    m.cone(8, 13.4, 16, 2.6, 5.0, black, steps=3)
    m.rod(8, 16, 19.6, 10.4, black)
    m.cone(8, 19.6, 22.2, 5.0, 2.6, black, steps=3)
    m.box(1.7, 16.2, 6, 2.9, 19.4, 10, rough).box(13.1, 16.2, 6, 14.3, 19.4, 10, rough)
    m.box(4.6, 15.2, 2.5, 5.8, 20.4, 13.5, hide).box(10.2, 15.2, 2.5, 11.4, 20.4, 13.5, hide)


@model('pyramid_adze', grip=(8, 0))
def adze(m):
    """An adze made from one crooked branch: it goes up, turns over and comes down again, and a long copper blade is lashed along the end of it."""
    haft(m, -6, 8, 1.8, wood, rope, [(-4.4, 1.6)])
    m.path([(8, 7.6), (7.9, 13), (7.2, 17.4), (5, 19.8), (2.2, 19.4)], 1.9, 1.9, wood)
    m.box(-0.6, 9.4, 6.6, 1.2, 20.6, 9.4, copper)
    m.box(-1.0, 6.6, 5.6, 0.8, 9.6, 10.4, copper)
    m.box(-1.2, 4.8, 5.2, 0.4, 6.8, 10.8, worn)
    for y in (13.6, 15.6, 17.6):
        m.box(-1.0, y, 6.2, 2.6, y + 1.1, 9.8, hide)
    m.box(0.8, 12.8, 7, 2.8, 20, 9, wood)


@model('pyramid_float', grip=(8, 1))
def plaster_float(m):
    """A plasterer's float on a long handle: a flat board of pale wood with a grip across its back and wet white plaster over its lower half that
    has begun to run."""
    haft(m, -7, 14, 1.8, wood, rope, [(-5.4, 1.2)], cap=dark)
    m.box(5.4, 13.2, 7, 10.6, 15, 9, dark)
    m.box(3.2, 15, 7.4, 12.8, 27, 8.6, wood)
    m.box(4.6, 17, 8.6, 5.6, 25, 9.8, dark).box(10.4, 17, 8.6, 11.4, 25, 9.8, dark)
    m.box(2.8, 21.6, 6.6, 13.2, 27.6, 7.6, plaster)
    m.box(3.6, 19.4, 6.8, 6.4, 21.6, 7.5, plaster).box(9.4, 18.2, 6.8, 11.2, 21.6, 7.5, plaster)
    m.box(2.6, 25.6, 6.3, 13.4, 28.4, 8.9, plaster)


@model('pyramid_flood_hoe', grip=(8, 0))
def flood_hoe(m):
    """A hoe in the shape of an A: a long wooden blade is let into the top of the handle, comes down at a slant and is held there by a twisted rope
    half way."""
    haft(m, -7, 23, 1.8, wood, rope, [(-5.4, 0.8)])
    m.box(5.8, 22, 6.6, 10.2, 24.8, 9.4, dark)
    m.bar(7.4, 23.4, -1.4, 9.6, 2.4, 3.4, wood)
    m.bar(-0.6, 11.2, -3.4, 6.4, 2.0, 4.6, dark)
    m.bar(-3.0, 7.2, -4.2, 5.0, 1.4, 4.9, copper)
    m.bar(7.6, 14.2, 2.0, 14.8, 1.1, 1.1, rope)
    m.box(6.6, 13.2, 6.6, 9.4, 15.4, 9.4, rope)
    m.box(1.0, 13.4, 6.0, 3.2, 16, 10, rope)


@model('pyramid_mooring_line', grip=(8, -1), scale=0.75)
def mooring_line(m):
    """A barge pole with a coil of thick rope hung over its fork, and at the end of the rope a copper pin that somebody has bent into a hook."""
    m.path([(8, -7), (8, 8), (8.2, 18), (8.8, 27)], 1.8, 1.8, wood, taper=0.8)
    m.rod(8, -5, 1.4, 2.4, rope).rod(8, -8, -7, 2.5, bronze)
    m.bar(8.6, 26, 6, 30.6, 1.3, 1.4, wood).bar(8.8, 26, 12, 30.2, 1.3, 1.4, wood)
    m.box(7, 24.8, 6.6, 10.6, 26.8, 9.4, hide)
    m.path([(6.4, 28.6), (9.4, 28.2), (12.4, 28.8), (14.4, 26.4), (14.8, 20), (14.6, 14.6)], 0.9, 0.9, rope)
    m.ring(11.8, 12.4, 0.1, 0.1, 0.1, rope, segs=3)
    m.path([(14.6, 14.6), (14.6, 11.4), (13.4, 9.6), (11.8, 10.2), (11.8, 11.8)], 0.8, 0.8, copper)
    m.ring(8.1, 12, 2.6, 0.9, 3.0, rope, segs=9)


@model('pyramid_boning_rods', kind='block')
def boning_rods(m):
    """Three rods of one length on a flat stone. A string runs tight from the first to the last and the middle one ought to touch it."""
    m.box(1.4, 0, 4.6, 14.6, 2, 11.4, stone)
    m.box(1.4, 2, 4.6, 14.6, 2.4, 5.2, rough)
    for x, high in ((3.2, 13), (8, 11.6), (12.8, 13)):
        m.rod(x, 2, high, 1.6, wood)
        m.rod(x, 2, 3, 2.2, dark)
    m.rod(3.2, 13, 13.8, 2.0, red).rod(12.8, 13, 13.8, 2.0, red).rod(8, 11.6, 12.4, 2.0, bright)
    m.slab(3.2, 12.3, 12.8, 12.7, 0.4, thread)
    m.path([(12.8, 12.4), (14.2, 10), (14.4, 6.6)], 0.4, 0.4, thread)
    m.cone(14.4, 4.4, 6.8, 0.2, 0.9, bronze, steps=3)


@model('pyramid_paint_pot', kind='block')
def paint_pot(m):
    """A round clay pot full of red, which has run down one side of it, with a reed brush left standing in it."""
    def round_(y0, y1, r, tex):
        m.box(8 - r, y0, 8 - r * 0.62, 8 + r, y1, 8 + r * 0.62, tex)
        m.box(8 - r * 0.62, y0, 8 - r, 8 + r * 0.62, y1, 8 + r, tex)
    round_(0.6, 1.8, 3.4, clay)
    round_(1.8, 3.4, 4.8, clay)
    round_(3.4, 7.2, 5.6, clay)
    round_(7.2, 8.8, 4.6, clay)
    round_(8.8, 9.8, 3.6, clay)
    round_(9.8, 11, 4.6, clay)
    round_(11, 11.3, 3.7, paint)
    round_(4.6, 5.5, 5.75, red)
    m.box(5.4, 5.8, 2.1, 7, 11.4, 3.6, paint).box(5.8, 3.2, 2.0, 6.7, 5.8, 3, paint).box(8, 8.2, 2.9, 9, 11.3, 4.4, paint)
    m.bar(8.8, 10.6, 12.8, 17.4, 0.9, 0.9, wood)
    m.bar(8.2, 9.8, 9.6, 12.2, 1.7, 1.7, thread)


@model('pyramid_hand_level', kind='block')
def hand_level(m):
    """A level small enough to stand on a hand: two legs, a bar and a thread with a gilt bead, and the thread does not hang down. It hangs out to
    one side, at whoever is looking."""
    for sign in (-1, 1):
        m.bar(8 + sign * 6, 0.6, 8, 14, 1.7, 1.9, wood)
        m.box(8 + sign * 6 - 1.3, 0, 6.7, 8 + sign * 6 + 1.3, 1.2, 9.3, dark)
    m.box(3.8, 5.2, 7.2, 12.2, 6.6, 8.8, wood)
    m.box(7.6, 5, 7, 8.4, 6.8, 9, red)
    m.box(6.7, 12.6, 6.6, 9.3, 15, 9.4, rope)
    m.beam((8, 13, 9), (12.4, 7.6, 13.4), 0.35, 0.35, thread, plane='xy')
    m.box(11.6, 5.8, 12.4, 13.6, 7.8, 14.4, gilt)
    m.box(12.2, 4.8, 13, 13, 5.8, 13.8, bright)


# the cased armour

@armor('pyramid_cased')
def cased(s):
    """A pyramid somebody walks about in: courses of rough stone round the chest and arms, each set in a little from the one below, white casing
    from the hips down with its upper edge broken off as it is on the real one, a gilt capstone for a head and an A-frame on the back."""
    s.ramp('case', ['FFFFFA', 'F0EBDE', 'D8D0BE', 'B4AA94'], 'WwXx')
    s.ramp('rough', ['E2CCA2', 'C8AF82', 'A98F64', '80694A'], 'RrSs')
    s.ramp('gilt', ['FFF0A6', 'F8CC4C', 'D8982A', '9C6418'], 'GgHh')
    s.ramp('wood', ['D8B07A', 'B48A54', '8A6436', '5E4222'], 'DdEe')
    s.ramp('red', ['DC6A4C', 'B23A26', '7E2416'], 'PpQ')
    # The capstone: five courses of gold over the brow and a point.
    s.crest = [('gilt', 0.4, 14.6, 0.4, 15.6, 17.0, 15.6), ('gilt', 2.0, 17.0, 2.0, 14.0, 19.2, 14.0), ('gilt', 3.6, 19.2, 3.6, 12.4, 21.4, 12.4),
               ('gilt', 5.2, 21.4, 5.2, 10.8, 23.6, 10.8), ('gilt', 6.6, 23.6, 6.6, 9.4, 26.0, 9.4)]
    courses = ['RRrRRRrR', 'rrSrrrSr', 'sSsssSss', 'RrRRRrRR', 'rSrrrSrr', 'SsssSsss']

    def laid(part, face, rows, y0, y1, wide):
        for y in range(y0, y1):
            for x in range(wide):
                part.put(face, x, y, rows[(y - y0) % len(rows)][x])

    h = s.head
    h.shade('rough')
    h.map('f', ['GgGgGgGg', 'gHgggHgg', 'hHhhhHhh', 'RrS..SrR', 'rS....Sr', 'Ss....sS', 'Rr....rR', 'sS....Ss'])
    for face in 'rl':
        h.map(face, ['GgGgGgGg', 'gHgggHgg', 'hHhhhHhh', 'RRrRRRrR', 'rrSrrrSr', 'sSsssSss', 'RrRRRrR.', 'rSrrrS..'])
    h.map('b', ['GgGgGgGg', 'gHgggHgg', 'hHhhhHhh', 'RRrRRRrR', 'rrSrrrSr', 'sSsssSss', 'RrRRRrRR', 'rSrrrSrr'])
    h.map('t', ['GgGgGgGg', 'gGggggGg', 'GgHHHHgG', 'ggHGGHgg', 'ggHGGHgg', 'GgHHHHgG', 'gGggggGg', 'GgGgGgGg'])
    b = s.body
    for face, wide in (('f', 8), ('b', 8), ('r', 4), ('l', 4)):
        laid(b, face, courses, 0, 12, wide)
    # Where the casing ends, a white tooth here and there reaches further up.
    for face in 'fb':
        b.map(face, ['________', '_w____w_', 'wWw_wwWw', 'WwWwWwWw'], y=8)
        b.vline(face, 3, 0, 8, 'p')
    for face in 'rl':
        b.map(face, ['____', '_w__', 'wWww', 'WwWw'], y=8)
    b.map('f', ['RRrPpRrR', 'rrSpQrSr'], y=0)
    b.map('t', ['RrRrRrRr', 'rSrSrSrS', 'rSrSrSrS', 'RrRrRrRr'])
    a = s.arm
    for face in 'frbl':
        laid(a, face, [row[:4] for row in courses], 0, 12, 4)
        a.map(face, ['WwWw', 'wXwX', 'xXxX'], y=0)
        a.map(face, ['WwXw', 'XxXx'], y=10)
        a.hline(face, 9, 0, 4, 'p')
    a.map('t', ['WwWw', 'wGgw', 'wgHw', 'WwWw'])
    white = ['WWwWWWwW', 'wwXwwwXw', 'xXxxxXxx', 'WwWWWwWW', 'wXwwwXww', 'XxxxXxxx']
    w = s.waist
    w.shade('case')
    for face in 'fb':
        w.map(face, ['GgHgGgHg', 'WWwWWWwW', 'wwXwwwXw', 'xXxxxXxx', 'WwWWWwWW', 'wXwwwXww'], y=6)
    for face in 'rl':
        w.map(face, ['GgHg', 'WWwW', 'wwXw', 'xXxx', 'WwWW', 'wXww'], y=6)
    w.map('f', ['gGPpGg', 'HgpQgH'], x=1, y=6)
    g = s.leg
    g.shade('case')
    for face in 'frbl':
        laid(g, face, [row[:4] for row in white], 0, 9, 4)
        g.map(face, ['pPpQ', 'DdEd', 'dEdE'], y=9)
    f = s.foot
    f.shade('case')
    for face in 'frbl':
        f.map(face, ['GgHg', 'WwWw', 'XxXx', 'WWwX', 'wwXx', 'xXxx'], y=6)
    f.map('u', ['RrRr', 'rSrS', 'rSrS', 'RrRr'])
    frame(s)


def frame(s):
    """The A-frame on the back. The game hangs the two halves of a pair of wings by the shoulders and leans them apart, so each half is one leg
    and half of the bar, drawn slanted by as much as the lean."""
    wing, lean = s.wing, 0.2618
    for face in 'bf':
        for v in range(20):
            for u in range(10):
                x, y = -(u + 0.5), v + 0.5
                px, py = 5 + x * math.cos(lean) + y * math.sin(lean), -x * math.sin(lean) + y * math.cos(lean)
                leg = (px - 0.3) - (py - 0.6) * 0.40
                tone = None
                if abs(leg) < 1.15:
                    tone = 'D' if leg < -0.35 else 'd' if leg < 0.45 else 'e'
                elif abs(py - 11.6) < 0.95 and -0.6 < px < 5:
                    tone = 'D' if py < 11.3 else 'E'
                if tone and (py < 3.2 or abs(py - 11.6) < 1.5 and abs(leg) < 1.15):
                    tone = {'D': 'P', 'd': 'p', 'e': 'Q'}.get(tone, tone)
                wing.put(face, (9 - u) if face == 'f' else u, v, tone)
    for face in 'rltu':
        wide, high = wing.size(face)
        wing.clear(face, 0, 0, wide, high)


@model('pyramid_cased_helmet', kind='worn', gui=ICON_VIEW)
def gilt_capstone(m):
    """A capstone to wear: a brow of rough stone, courses of gold in to a point and a gap for a face."""
    m.box(1.2, 1.4, 1.2, 14.8, 7.6, 14.8, rough)
    m.box(3.6, 0.8, 0.6, 12.4, 5.2, 2.4, 'black_concrete')
    m.box(0.8, 5.2, 0.8, 15.2, 6.4, 15.2, stone)
    m.box(0.2, 7.6, 0.2, 15.8, 10, 15.8, gilt)
    m.box(1.8, 10, 1.8, 14.2, 12.2, 14.2, gilt)
    m.box(3.4, 12.2, 3.4, 12.6, 14.4, 12.6, gilt)
    m.box(5, 14.4, 5, 11, 16.6, 11, gilt)
    m.box(6.6, 16.6, 6.6, 9.4, 19, 9.4, bright)
    m.box(7.2, 7.4, -0.2, 8.8, 9.8, 0.6, red)


@model('pyramid_cased_chestplate', kind='worn', gui=ICON_VIEW)
def cased_coat(m):
    """A coat of stone courses that go in towards the neck, white at the hem with a broken edge, white shoulders and on its back a wooden A-frame with
    a bronze bob."""
    for i in range(5):
        m.box(3.0 + i * 0.35, 1 + i * 2.5, 4.4 + i * 0.3, 13.0 - i * 0.35, 3.3 + i * 2.5, 11.4 - i * 0.2, stone if i == 0 else rough)
    for x in (3.4, 6.6, 10.6):
        m.box(x, 3.1, 4.2, x + 1.8, 4.6, 5.2, stone)
    for x0, x1 in ((0.2, 3.6), (12.4, 15.8)):
        m.box(x0 + 0.3, 5.6, 5.4, x1 - 0.3, 10.4, 10.6, rough)
        m.box(x0, 10.2, 4.8, x1, 13.6, 11.2, stone)
        m.box(x0 + 0.2, 7.2, 5.2, x1 - 0.2, 8, 10.8, red)
    m.box(7.3, 2.4, 3.9, 8.7, 13.2, 4.8, red)
    m.bar(3.4, 0.6, 8, 15.8, 1.3, 1.3, wood, zc=12.6).bar(12.6, 0.6, 8, 15.8, 1.3, 1.3, wood, zc=12.6)
    m.box(5, 6, 12, 11, 7.2, 13.2, wood)
    m.cone(8, 3.2, 6, 0.3, 1.5, bronze, zc=13.4, steps=3)


@model('pyramid_cased_leggings', kind='worn', gui=ICON_VIEW)
def coursed_kilt(m):
    """A kilt of white casing, wider with each course, under a gilt belt, and legs cased in the same."""
    m.box(3.4, 12.2, 5, 12.6, 14.4, 11, gilt)
    m.box(6.9, 11.8, 4.4, 9.1, 14.8, 5.2, red)
    for i in range(3):
        m.box(3.2 - i * 0.6, 9.9 - i * 2.2, 4.8 - i * 0.4, 12.8 + i * 0.6, 12.0 - i * 2.2, 11.2 + i * 0.4, stone)
        m.box(3.2 - i * 0.6 + 2.6 + i, 9.9 - i * 2.2, 4.5 - i * 0.4, 3.2 - i * 0.6 + 3.1 + i, 12.0 - i * 2.2, 5, rough)
    for x0, x1 in ((3.4, 7.2), (8.8, 12.6)):
        m.box(x0, 0.8, 5.8, x1, 5.6, 10.2, stone)
        m.box(x0 - 0.2, 0.8, 5.6, x1 + 0.2, 1.8, 10.4, red)


@model('pyramid_cased_boots', kind='worn', gui=ICON_VIEW)
def footing_stones(m):
    """Two blocks for the bottom course with the masons' line still on them, and a cased shin on each."""
    for x0, x1 in ((1.4, 7.2), (8.8, 14.6)):
        m.box(x0 - 0.6, 0, 1, x1 + 0.6, 3.6, 13.4, stone)
        m.box(x0 - 0.7, 1.4, 0.9, x1 + 0.7, 2, 13.5, red)
        m.box(x0, 3.6, 3, x1, 5.8, 12.8, stone)
        m.box(x0 + 0.5, 5.8, 6.6, x1 - 0.5, 10.6, 12.4, rough)
        m.box(x0 + 0.2, 9.6, 6.3, x1 - 0.2, 11, 12.7, gilt)


# who walks about there

@humanoid('pyramid_hauler')
def hauler_look(s):
    """A figure laid out of hauling rope: it is wound round and round, a loop goes over one shoulder, there is a knot where a face would be and an end
    hangs down that nobody cut off."""
    s.ramp('rope', ['E4CA98', 'C8A670', 'A07E4C', '6E522E'], 'RrSs')
    s.ramp('dark', ['5A4226', '3E2C18', '261A0E'], 'KkJ')
    s.ramp('chalk', ['FFFFF4', 'E6DEC8'], 'Ww')
    s.cover('rope')
    turn = ['RRSRRS', 'rSrrSr', 'ssssss']

    def wound(x, y):
        # Turn over turn, each two pixels thick with the strands showing, and a dark line where two of them meet.
        return turn[y % 3][(x + y // 3 * 2) % 6]
    for part, high in ((s.body, 12), (s.arm, 12), (s.leg, 12)):
        for face in 'frbl':
            wide = part.size(face)[0]
            for y in range(high):
                for x in range(wide):
                    part.put(face, x, y, wound(x, y))
    for i in range(12):
        for d, ref in ((-1, 's'), (0, 'R'), (1, 'r'), (2, 'S'), (3, 's')):
            if 0 <= i * 8 // 12 + d < 8:
                s.body.put('f', i * 8 // 12 + d, i, ref)
                s.body.put('b', 7 - (i * 8 // 12 + d), i, ref)
    for face in 'frbl':
        s.arm.rect(face, 0, 10, 4, 12, 'w')
        s.leg.rect(face, 0, 10, 4, 12, 'w')
    s.head.shade('rope')
    for face in 'frbl':
        for y in range(8):
            for x in range(8):
                s.head.put(face, x, y, wound(x, y))
    # There is no face. The turns of it part a little in the middle and behind them it is dark.
    s.head.map('f', ['RRSRRSRR', 'rSrrSrrS', 'ssKkkKss', 'RKJJJJKR', 'SkKJJKkS', 'sssKKsss', 'RSRRSRRS', 'SrrSrrSr'])
    k = s.kit
    # The hank it was before somebody made it stand up: a big slack loop over one shoulder, and the end of it down the front.
    k.at(-1.4, 4.7, 0.4, 4.6, 1.4, 1.5, 'C8A670', rot=('z', 14))
    k.at(-5.6, 3.6, 0.4, 5.4, 1.5, 1.5, 'E4CA98', rot=('z', 52))
    k.at(-7.8, -0.8, 0.4, 1.5, 6.4, 1.5, 'C8A670')
    k.at(-6.4, -5.2, 0.4, 4.4, 1.5, 1.5, 'A07E4C', rot=('z', -38))
    k.at(1.6, 5.3, 0.2, 2.6, 2.2, 2.6, 'A07E4C')
    k.at(2.6, -5.4, -4.3, 1.4, 5.0, 1.2, 'C8A670')
    k.at(2.6, -8.4, -4.3, 2.0, 1.2, 1.6, '6E522E')


@humanoid('pyramid_clerk')
def clerk_look(s):
    """Whoever keeps count: white linen to the shins with a red sash over it and rows of tallies down the front, hands red with paint. In place of a
    face there is a smooth white slab with a line down it, and the line hangs from a level that stands on his shoulders."""
    s.ramp('linen', ['FFFFFA', 'EEE8D8', 'CFC6B0', 'A39880'], 'LlMm')
    s.ramp('skin', ['C08A5C', 'A06E44', '7C5232'], 'CcD')
    s.ramp('red', ['DC6A4C', 'B23A26', '7E2416'], 'PpQ')
    s.ramp('gold', ['FFE9A0', 'F0BE48', 'B07C24'], 'GgH')
    s.ramp('ink', ['5A5048', '342C28'], 'Kk')
    s.cover('skin')
    for face in 'frbl':
        wide = s.body.size(face)[0]
        s.body.rect(face, 0, 0, wide, 12, 'l').hline(face, 0, 0, wide, 'g').hline(face, 1, 0, wide, 'H')
        for x in range(1, wide, 3):
            s.body.vline(face, x, 5, 12, 'M')
    for i in range(10):
        for d, ref in ((0, 'P'), (1, 'p'), (2, 'Q')):
            x = 7 - i * 8 // 10 - d
            if 0 <= x < 8:
                s.body.put('f', x, i + 1, ref)
                s.body.put('b', 7 - x, i + 1, ref)
    for x in (1, 2, 3, 5, 6):
        s.body.vline('f', x, 9, 11, 'k')
    for face in 'frbl':
        s.arm.rect(face, 0, 0, 4, 3, 'l').hline(face, 3, 0, 4, 'M').rect(face, 0, 6, 4, 7, 'g').rect(face, 0, 9, 4, 12, 'p').hline(face, 9, 0, 4, 'P')
        s.leg.rect(face, 0, 0, 4, 9, 'l').hline(face, 8, 0, 4, 'p').hline(face, 9, 0, 4, 'M')
        for x in (1, 3):
            s.leg.vline(face, x, 0, 8, 'M')
        s.leg.rect(face, 0, 11, 4, 12, 'H')
    s.head.shade('linen')
    s.head.map('f', ['LLLlLLLl', 'LllklllM', 'LllklllM', 'LllklllM', 'LllkllMM', 'LlgGgllM', 'LllGlllM', 'lMMMMMMm'])
    for face in 'rlb':
        s.head.rect(face, 0, 2, 8, 3, 'M').rect(face, 0, 5, 8, 6, 'M')
    k = s.kit
    for sign in (-1, 1):
        k.at(sign * 3.1, 5.2, -4.8, 1.3, 11.4, 1.3, 'B48A54', rot=('z', sign * 28))
        k.at(sign * 3.1, 5.2, 4.8, 1.3, 11.4, 1.3, '8A6436', rot=('z', sign * 28))
    k.at(0, 10.2, 0, 2.6, 2.2, 11.4, 'B23A26')
    k.at(0, 4.6, -4.8, 7.4, 1.2, 1.2, 'D8B07A')
    k.at(0, 4.6, 4.8, 7.4, 1.2, 1.2, '8A6436')
    k.at(0, 11.8, 0, 1.4, 1.2, 1.4, 'F0BE48', glow=True)


@shell('pyramid_roller', 'spider')
def roller_look(k):
    """A beetle as big as a dog, black going to bronze where it is worn, with white dust in its seams, pushing a ball of chalk that is bigger than its
    head."""
    k.at(0, 11.2, -7, 13, 7, 13, '2E2A36')
    k.at(0, 14.2, -7, 11, 2.4, 11, '3E3848')
    k.at(0, 15.8, -7, 8, 1.4, 8, '564C60')
    k.at(0, 14.4, -7, 0.9, 4.4, 13.6, 'E9E2CE')
    k.at(0, 11.4, 1.2, 10.6, 6, 5, '3E3848')
    k.at(0, 14.4, 1.2, 8, 1.4, 4, '8A6A3C')
    for sx in (-1, 1):
        k.at(sx * 3.4, 15.4, -7, 1.2, 0.8, 9, 'B98A48')
        k.at(sx * 6.7, 10.2, -7, 0.8, 1.2, 12, 'E9E2CE')
        k.at(sx * 4.6, 13, 6.4, 1.6, 1.2, 5, '8A6A3C', rot=('y', sx * 18))
        k.at(sx * 2.4, 12.4, 5, 1.4, 1.4, 1.4, 'F2B62C', glow=True)
    k.at(0, 10.4, 5.4, 8, 5, 4.6, '2E2A36')
    k.at(0, 13.4, 8.2, 5, 1.0, 2.6, 'B98A48')
    for y, r in ((1.6, 3.4), (3.6, 5.2), (6.0, 6.4), (8.8, 6.4), (11.2, 5.2), (13.2, 3.4)):
        for wide, deep, tone in ((r, r * 0.62, 'E3DAC6'), (r * 0.62, r, 'D6CBB2'), (r * 0.86, r * 0.86, 'F1EAD8')):
            k.at(0, y, 15.6, wide * 2, 2.6, deep * 2, tone)
    k.at(1.6, 9.2, 22.1, 2.4, 1.2, 0.4, 'B23A26')


# the light of an evening

def evening():
    """At sunset the light turns gold before it goes, and a little of that comes back at sunrise."""
    def track(*frames):
        return {'keyframes': [{'ticks': t, 'value': '#%06x' % v} for t, v in frames], 'modifier': 'multiply'}
    gold = track((0, 0xFFE2A8), (900, 0xFFFFFF), (10400, 0xFFFFFF), (11500, 0xFFD27A), (12300, 0xFFB24A), (13100, 0xFFFFFF), (23000, 0xFFFFFF), (23500, 0xFFD9A0))
    haze = track((0, 0xFFE8C4), (900, 0xFFFFFF), (10400, 0xFFFFFF), (11500, 0xFFDDA0), (12300, 0xFFC27A), (13100, 0xFFFFFF), (23000, 0xFFFFFF), (23500, 0xFFE2BC))
    data = os.path.join(copykit.DATA, 'civilcraft')
    copykit._json(os.path.join(data, 'timeline', 'pyramid_evening.json'), {'clock': 'minecraft:overworld', 'period_ticks': 24000,
                  'tracks': {'minecraft:visual/sky_light_color': gold, 'minecraft:visual/fog_color': haze, 'minecraft:visual/sky_color': haze}})
    copykit._json(os.path.join(data, 'tags', 'timeline', 'in_pyramid.json'), {'values': ['#minecraft:in_overworld', 'civilcraft:pyramid_evening']})
    c.type['timelines'] = '#civilcraft:in_pyramid'


evening()


import places_pyramid  # noqa: E402

places_pyramid.draw(c)
