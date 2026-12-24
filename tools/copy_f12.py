"""F12, The First Flight. One flight feather came down over a mountain pass and the void built the place it was falling to: a grey winter beach
combed like the feather and a machine of struts, wire and cloth that is always just leaving the ground. The world is cold and silver. The machine
is the one warm thing in it, pale cloth and honey coloured spruce, and nothing in the whole place quite touches down."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f12')
c.world(sky=0x9DB0BF, fog=0xC8D0D4, clouds=0xE4E9EC, cloud_height=276, sun_at=71, daylight=0.93, stars=0.0, sunlight=0xF3F3EC, light=0x565F68, fog_start=170, fog_end=800,
        particle='white_ash', chance=0.0035)
c.biome('rail_flat', grass=0xA8A88A, foliage=0x9C9A7C, water=0x5E7884, sky=0x9DB0BF, fog=0xCCD3D6, temp=0.3)
c.biome('combed_dunes', grass=0xB0AC86, foliage=0xA29C78, water=0x5E7884, sky=0x9AAEBE, fog=0xC8CFD2, temp=0.3)
c.biome('great_dune', grass=0xB0AC86, foliage=0xA29C78, water=0x5E7884, sky=0x94AABC, fog=0xCAD0D2, particle='white_ash', chance=0.008, temp=0.3)
c.biome('high_faces', grass=0xA8A88A, foliage=0x9C9A7C, water=0x5E7884, sky=0x9AAEBE, fog=0xC6CCD0, temp=0.3)
c.biome('grey_surf', grass=0xA8A88A, foliage=0x9C9A7C, water=0x4E6A78, sky=0x98ACBC, fog=0xBEC9CF, temp=0.3)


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


SAND = (0x9A9488, 0xA7A194, 0xB3ADA0, 0xBEB9AC, 0xCAC5B8)
PALE = (0xCFC9BA, 0xDBD5C7, 0xE5E0D3, 0xEDE9DE, 0xF5F2EA)
DARK = (0x47464C, 0x54535A, 0x626168, 0x727077, 0x838087)
SHADE = (0x5F6570, 0x69707B, 0x747B86, 0x7F8690, 0x8B919A)
WET = (0x6C6A66, 0x787570, 0x84817B, 0x908D86, 0xA3A19A)
PAN = (0x7C766A, 0x8C8578, 0x9B9485, 0xAAA393, 0xB9B2A2)
CLOTH = (0xCFC5AE, 0xDDD4C0, 0xE8E1CF, 0xF1EBDC, 0xF9F5EA)
COVERT = (0xB3AA97, 0xC1B8A5, 0xCEC6B4, 0xD9D2C2, 0xE4DED0)
SLATE = (0x4C525C, 0x585F6A, 0x656C77, 0x727984, 0x828993)


def sand(x, y, n):
    # Ripples lie across the wind, close together, each with a light back and a shaded foot.
    wave = math.sin((x + 1.3 * math.sin((y + 2) / 16 * math.tau) + 0.5 * math.sin(y / 8 * math.tau)) / 16 * math.tau * 4)
    return of(SAND, 0.46 + wave * 0.22 + (n - 0.5) * 0.5)


def pale(x, y, n):
    # What the wind leaves when it has taken everything else: ground shell, packed hard, with a grain that runs one way.
    grain = math.sin((y + 0.7 * math.sin(x / 16 * math.tau)) / 16 * math.tau * 3)
    if (x, y) in ((4, 11), (5, 11), (12, 3)):
        return rgb(0xFFFDF6)
    return of(PALE, 0.5 + grain * 0.14 + (n - 0.5) * 0.5)


def black(x, y, n):
    # The heavy sand that stays behind in streaks, black with a spark of light in it.
    if (x * 7 + y * 11) % 61 == 5:
        return rgb(0xC8C6CE)
    wave = math.sin((x + 1.2 * math.sin(y / 16 * math.tau)) / 16 * math.tau * 3)
    return of(DARK, 0.4 + wave * 0.18 + (n - 0.5) * 0.6)


def shade(x, y, n):
    # The same ripples where no sun has ever been.
    wave = math.sin((x + 1.3 * math.sin((y + 2) / 16 * math.tau) + 0.5 * math.sin(y / 8 * math.tau)) / 16 * math.tau * 4)
    return of(SHADE, 0.44 + wave * 0.16 + (n - 0.5) * 0.45)


def wet(x, y, n):
    # The sea was here a moment ago. The sky lies in what it left.
    shine = abs((y + 2 * math.sin(x / 16 * math.tau)) % 16 - 6) < 1.1 or abs((y + 2 * math.sin(x / 16 * math.tau)) % 16 - 13) < 0.6
    return of(WET, 0.34 + (n - 0.5) * 0.5 + (0.42 if shine and n > 0.36 else 0))


def pan(x, y, n):
    # Old sand gone to stone, bed upon bed, with a row of small shells in it.
    bed = (y + int(1.3 * math.sin((x + 5) / 16 * math.tau))) % 6
    if (x, y) in ((3, 8), (4, 8), (3, 9), (11, 3), (12, 3), (12, 4), (8, 13)):
        return rgb(0xDCD6C8)
    return of(PAN, 0.12 + n * 0.25 if bed == 5 else 0.34 + n * 0.5 + (0.12 if bed == 0 else 0))


INK = (0x17386C, 0x1C427C, 0x224C8C, 0x2A589C, 0x3464AA)
CHALK = (0xC6D4E4, 0xD8E2EE, 0xE6EDF5, 0xF2F6FA, 0xFFFFFF)


def plan(x, y, n):
    # The paper drawings are made on: blue, with the squares it is ruled in and the soft grain of something that has been folded.
    if x == 0 or y == 0:
        return of(INK, 0.86 + (n - 0.5) * 0.2)
    return of(INK, 0.4 + (n - 0.5) * 0.7)


def chalk(x, y, n):
    # A line on it from so close that it is all there is to see. The squares show through.
    return of(CHALK, (0.28 if x == 0 or y == 0 else 0.72) + (n - 0.5) * 0.5)


def barbs(tone, light):
    # Cloth that is not woven: barb beside barb, each with a light side and a thin line where it ends.
    def paint(x, y, n):
        k = (y + int(0.9 * math.sin((x + 3) / 16 * math.tau) + 0.5)) % 4
        return of(tone, light + (n - 0.5) * 0.36 + (0.2, 0.1, 0.0, -0.24)[k])
    return paint


face('flight_sand', sand)
face('flight_shaft', pale)
face('flight_black_sand', black)
face('flight_shade', shade)
face('flight_wet', wet)
face('flight_pan', pan)
face('flight_vane', barbs(CLOTH, 0.62))
face('flight_covert', barbs(COVERT, 0.56))
face('flight_tip', barbs(SLATE, 0.5))
face('flight_plan', plan)
face('flight_line', chalk)


# the blocks that are no cube

def strands(tone, turn=6):
    """Rope along its own length: strands laid over each other, with the light on the back of each."""
    im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            k = (x + y) % turn
            im.putpixel((x, y), rgb(tone[(0, 2, 3, 4, 3, 1)[k * 6 // turn]]) + (255,))
    return im


def drawn(tone):
    """Wire: a dark line with one bright edge."""
    im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            im.putpixel((x, y), rgb(tone[(y + x // 5) % len(tone)]) + (255,))
    return im


def bar(half, longs, end, rotation=None):
    """A square bar through the middle of a block along x, as long as it has to be to go from one corner to another when it is turned."""
    reach = longs / 2
    sides = {'up': [0, 0, 16, end], 'down': [0, 4, 16, 4 + end], 'north': [0, 8, 16, 8 + end], 'south': [0, 12, 16, 12 + end]}
    one = {'from': [8 - reach, 8 - half, 8 - half], 'to': [8 + reach, 8 + half, 8 + half], 'faces': {side: {'uv': uv, 'texture': '#0'} for side, uv in sides.items()}}
    if rotation:
        one['rotation'] = {'origin': [8, 8, 8], **rotation}
    return one


def lines(name, half, end):
    """A line one way through a block and corner to corner, both across a face and through the whole of it."""
    look = {'0': 'civilcraft:block/' + name, 'particle': 'civilcraft:block/' + name}
    # Turned up by the angle of a corner over a face, or over the whole block. It climbs to the east, or to the south east.
    # The game turns round x first, then y and then z.
    models = {'_level': bar(half, 16, end), '': bar(half, 16 * math.sqrt(2) + 0.02, end, {'axis': 'z', 'angle': 45}),
              '_corner': bar(half, 16 * math.sqrt(3) + 0.02, end, {'x': 0.0, 'y': -math.degrees(math.asin(1 / math.sqrt(3))), 'z': 45.0})}
    up = {'from': [8 - half, 0, 8 - half], 'to': [8 + half, 16, 8 + half], 'faces': {side: {'uv': [0, 0, 16, end], 'texture': '#0', 'rotation': 90} for side in ('north', 'south', 'east', 'west')}}
    models['_up'] = up
    return {name + part: {'ambientocclusion': False, 'textures': look, 'elements': [one]} for part, one in models.items()}


def halves(names, tops):
    """Half a block of something, the lower half and for some the upper."""
    out = {}
    for name in names:
        t = 'civilcraft:block/' + name
        out[name + '_slab'] = {'parent': 'minecraft:block/slab', 'textures': {'bottom': t, 'top': t, 'side': t}}
        if name in tops:
            out[name + '_slab_top'] = {'parent': 'minecraft:block/slab_top', 'textures': {'bottom': t, 'top': t, 'side': t}}
    return out


def blown(count, long):
    """Sand that streams: thin lines the length of the picture, each beginning and ending somewhere, with nothing in between."""
    r = copykit.rng('blown', count)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    rows = r.sample(range(16), min(16, count))
    for y in rows:
        at, run = r.randrange(16), int((5 + 11 * r.random()) * long)
        for i in range(run):
            tone = 1 if i < 2 or i > run - 3 else r.choice((2, 3, 3, 4))
            im.putpixel(((at + i) % 16, y), rgb(PALE[tone - 1] if tone > 3 else SAND[tone]) + (255,))
    return im


def wisps():
    """Two sheets of it at different heights and one that stands on edge, all along the wind, which is north."""
    out = {}
    for name, sheets in (('flight_wisp', ((3, 0), (7.5, 5), (11, 10))), ('flight_wisp_thin', ((6, 3), (9.5, 9)))):
        t = 'civilcraft:block/' + name
        parts = []
        for h, shift in sheets:
            uv = [shift, 0, shift + 16 if shift == 0 else 16, 16 if shift == 0 else 16 - shift]
            parts.append({'from': [0, h, 0], 'to': [16, h, 16], 'shade': False, 'faces': {'up': {'uv': [0, 0, 16, 16], 'texture': '#0', 'rotation': 90}, 'down': {'uv': [0, 16, 16, 0], 'texture': '#0', 'rotation': 90}}})
        parts.append({'from': [8, 0, 0], 'to': [8, 16, 16], 'shade': False, 'faces': {'east': {'uv': [0, 0, 16, 16], 'texture': '#0'}, 'west': {'uv': [16, 0, 0, 16], 'texture': '#0'}}})
        out[name] = {'ambientocclusion': False, 'textures': {'0': t, 'particle': 'civilcraft:block/flight_sand'}, 'elements': parts}
    return out


def shaped():
    cloth = ['flight_vane', 'flight_covert', 'flight_tip']
    wood, tie = '#0', '#1'
    look = {'0': 'minecraft:block/stripped_spruce_log', '1': 'civilcraft:block/flight_rope', 'particle': 'minecraft:block/stripped_spruce_log'}

    def box(x0, y0, z0, x1, y1, z1, texture):
        faces = {}
        for side in ('north', 'south', 'up', 'down', 'east', 'west'):
            a, b = ((x1 - x0), (y1 - y0)) if side in ('north', 'south') else ((x1 - x0), (z1 - z0)) if side in ('up', 'down') else ((z1 - z0), (y1 - y0))
            faces[side] = {'uv': [0, 0, min(16, a), min(16, b)], 'texture': texture}
        return {'from': [x0, y0, z0], 'to': [x1, y1, z1], 'faces': faces}
    grip = {'textures': look, 'elements': [box(0, 6.4, 6.4, 16, 9.6, 9.6, wood), box(3, 6, 6, 13, 10, 10, tie)]}
    post = {'textures': look, 'elements': [box(6.4, 0, 6.4, 9.6, 16, 9.6, wood), box(6, 13.4, 6, 10, 15.4, 10, tie)]}
    c.shape(['flight_wire', 'flight_rope', 'flight_grip', 'flight_blade', 'flight_wisp'] + [name + '_slab' for name in cloth + ['flight_sand', 'flight_shaft']],
            {**lines('flight_wire', 0.8, 1.6), **lines('flight_rope', 2.1, 4), **wisps(), **halves(cloth + ['flight_sand', 'flight_shaft'], cloth), 'flight_grip': grip, 'flight_grip_up': post},
            {'flight_wire': drawn((0x2E3034, 0x3C3F45, 0x565A62, 0x3C3F45)), 'flight_rope': strands((0x6A563C, 0x8A7250, 0xA98F66, 0xC4AA7E, 0xD8C29A)), 'flight_wisp': blown(11, 1.0), 'flight_wisp_thin': blown(4, 0.8)})


shaped()

# what is dug up, eaten and left behind

c.ore('flight_barbsilver', 0xC8D4DE, 'leaf', 'flakes', 'leaf', host='flight_pan')
c.ore('flight_quillstone', 0x7FA8C4, 'shard', 'curl', 'rod', host='flight_pan')
c.ore('flight_liftcopper', 0xE08A58, 'ring', 'twins', 'disc', host='flight_pan')
c.ore('flight_spar_gold', 0xF0C050, 'bar', 'shards', 'ingot', host='flight_pan')

c.icon('flight_held_breath', 0xD6DEE4, [
    '................',
    '.....kkkkk......',
    '...kk11w11kk....',
    '..k11ww11112k...',
    '..k1w11kkk112k..',
    '.k1w1kk222k12k..',
    '.k11k2211k2k23k.',
    '.k1k21w11k2k23k.',
    '.k1k21wk1k2k23k.',
    '.k1k22kkk22k3k..',
    '.k12k22222k33k..',
    '..k122kkkk33k...',
    '..k3222333k3kk..',
    '...kk33333kk23k.',
    '.....kkkkk.k33k.',
    '............kk..'], k=0x5A6672, w=0xFFFFFF)
c.icon('flight_dropped_egg', 0xEADBC0, [
    '................',
    '......kkkk......',
    '.....k1112k.....',
    '....k1w1122k....',
    '...k1ww11223k...',
    '...k1w111223k...',
    '..k1111112233k..',
    '..k1111c12233k..',
    '..k111c1c2233k..',
    '..k12c122c233k..',
    '...k1222223k3k..',
    '...k2222333k....',
    '....kk3333k.....',
    '......kkkk......',
    '...ssssssssss...',
    '................'], k=0x7A6444, w=0xFFFFFF, c=0x8A7048, s=0x8E8A82)
c.icon('flight_station_biscuit', 0xD8B27A, [
    '................',
    '................',
    '....kkkkkkkk....',
    '..kk11111112kk..',
    '..k111o11o112k..',
    '.k11111111112k..',
    '.k1o11kkk1o122k.',
    '.k1111k1k11122k.',
    '.k1111kkk11223k.',
    '.k1o111111o223k.',
    '..k1111112223k..',
    '..k211o12o233k..',
    '..kk22222333kk..',
    '....kkkkkkkk....',
    '................',
    '................'], k=0x7A5630, o=0x9A7244)

vane = c.mat('cf12_vane', 'feather', 0xF2ECDC)
covert = c.mat('cf12_covert', 'feather', 0xC8BFAC)
dark = c.mat('cf12_dark', 'feather', 0x3E4756)
grey = c.mat('cf12_grey', 'feather', 0x98A2AE)
linen = c.mat('cf12_linen', 'cloth', 0xEFE6D2)
quill = c.mat('cf12_quill', 'clay', 0xF6EFDC)
spruce = c.mat('cf12_spruce', 'wood', 0xB88E58)
ash = c.mat('cf12_ash', 'wood', 0xD8B880)
walnut = c.mat('cf12_walnut', 'wood', 0x7A5434)
steel = c.mat('cf12_steel', 'metal', 0xC4CED8)
bright = c.mat('cf12_bright', 'metal', 0xF2F6FA)
iron = c.mat('cf12_iron', 'metal', 0x5E646E)
brass = c.mat('cf12_brass', 'metal', 0xE2B04C)
copper = c.mat('cf12_copper', 'metal', 0xD88A58)
cord = c.mat('cf12_cord', 'wrap', 0xC8B084)
wire = c.mat('cf12_wire', 'metal', 0x4A4E56)
ink = c.mat('cf12_ink', 'enamel', 0x2C2E36)
face_white = c.mat('cf12_face', 'enamel', 0xFAF6EA)
red = c.mat('cf12_red', 'enamel', 0xC0432E)
gull = c.mat('cf12_gull', 'enamel', 0xF0B838)
wool = c.mat('cf12_wool', 'cloth', 0xB03C2C)


@model('flight_long_feather', grip=(8, 1), motion='polearm')
def long_feather(m):
    """A flight feather as long as a man: a bare quill bound with cord where the hands go, a narrow vane in front and a wide one behind, every barb
    leaning up with a bright edge, dark towards the tip, and one place where the barbs have come apart."""
    m.rod(8, -16, -9, 1.5, quill).rod(8, -9, 5, 1.8, quill).rod(8, 5, 18, 1.4, quill).rod(8.1, 18, 27, 1.0, quill)
    m.cone(8, -16.0, -13.4, 0.35, 0.8, quill, steps=2)
    for y in (-7.4, -5.8, -4.2, -2.6, -1.0, 0.6, 2.2):
        m.rod(8, y, y + 1.2, 2.5, cord)
    rows = 13
    for i in range(rows):
        t = i / (rows - 1)
        y = 5.4 + 20.6 * t
        wide = (3.0 + 3.4 * math.sin(math.pi * min(1, 0.18 + t * 0.82))) * (1.0 if t < 0.8 else 1.0 - (t - 0.8) * 2.2)
        thin = wide * 0.5
        tex = covert if t < 0.12 else vane if t < 0.56 else grey if t < 0.7 else dark
        gap = i == 6
        if not gap:
            m.bar(8.3, y, 8.3 + wide, y + wide * 0.95, 1.9, 0.9, tex)
            m.bar(8.3 + wide * 0.93, y + wide * 0.88, 8.3 + wide + 0.4, y + wide * 0.95 + 0.4, 1.2, 0.5, bright)
        else:
            m.bar(8.3, y + 0.5, 8.3 + wide * 0.9, y + wide * 1.25, 1.1, 0.8, tex)
        m.bar(7.7, y + 0.3, 7.7 - thin, y + 0.3 + thin * 1.5, 1.7, 0.9, tex)
        m.bar(7.7 - thin * 0.95, y + 0.3 + thin * 1.42, 7.7 - thin - 0.3, y + 0.3 + thin * 1.5 + 0.45, 1.0, 0.5, bright)
    m.bar(8.0, 25.4, 9.4, 30.6, 2.0, 0.9, dark).bar(8.6, 28, 9.6, 31.8, 1.2, 0.6, bright)
    # Down from the foot of the vane, loose and curled.
    for sx, y in ((1, 3.6), (-1, 4.2), (1, 5.0)):
        m.path([(8 + sx * 0.7, y), (8 + sx * 2.2, y + 0.4), (8 + sx * 3.0, y - 0.8)], 0.6, 0.8, vane)


@model('flight_one_blade', grip=(8, -3), motion='greatsword')
def one_blade(m):
    """One blade of a propeller with half of its hub still on: three boards glued one over the other so that the edges show as lines, twisted along its
    length, wide past the middle and round at the end, and the last third covered in doped linen under a sheath of brass."""
    haft(m, -12, -2, 2.1, walnut, cord, [(-10.6, -3)], cap=iron)
    m.rod(8, -2, 1.6, 5.2, iron, depth=4.6).rod(8, -1.2, 0.8, 6.2, brass, depth=3.4)
    m.box(7.1, -1.3, 4.8, 8.9, 0.9, 11.2, steel)
    steps = 15
    for i in range(steps):
        t = i / (steps - 1)
        y0, y1 = 1.6 + 1.94 * i, 1.6 + 1.94 * (i + 1) + 0.1
        half = 1.25 + 2.25 * math.sin(math.pi * min(1.0, (0.08 + 0.9 * t) ** 1.35)) if t < 0.95 else 1.7
        turn = ('y', 58 - 50 * t ** 0.75, (8, y0, 8))
        cloth = t > 0.66
        for k, tex in enumerate((linen, linen, linen) if cloth else (spruce, ash, walnut)):
            z = 8 - 0.72 + 0.48 * k
            m.box(8 - half + 0.3 * abs(k - 1), y0, z, 8 + half - 0.3 * abs(k - 1), y1, z + 0.5, tex, turn=turn)
        if t > 0.5:
            m.box(8 + half - 0.5, y0, 7.45, 8 + half + 0.25, y1, 8.55, brass, turn=turn)
        if 0.62 < t < 0.7:
            m.box(8 - half - 0.12, y0 + 0.3, 7.1, 8 + half + 0.12, y0 + 1.5, 8.9, red, turn=turn)
    m.box(6.7, 30.6, 7.5, 9.3, 31.6, 8.5, brass)


@model('flight_peg_mallet', grip=(8, 0), motion='hammer')
def peg_mallet(m):
    """A mallet turned from one lump of ash, as big as a bucket, with an iron hoop at each end that has crept up from the blows, and a tent peg with
    its rope pushed through the binding on the handle."""
    haft(m, -11, 14, 2.0, spruce, cord, [(-9.4, -2)], cap=iron)
    m.rod(8, 12.4, 14, 3.4, iron)
    for w, h in ((9.4, 6.0), (6.0, 9.4), (8.2, 8.2)):
        m.box(-1.0, 19.6 - h / 2, 8 - w / 2, 17.0, 19.6 + h / 2, 8 + w / 2, ash)
    for x in (0.6, 13.6):
        for w, h in ((10.2, 6.6), (6.6, 10.2), (8.9, 8.9)):
            m.box(x, 19.6 - h / 2, 8 - w / 2, x + 1.8, 19.6 + h / 2, 8 + w / 2, iron)
    for x0, x1 in ((-1.9, -1.0), (17.0, 17.9)):
        m.box(x0, 16.8, 5.2, x1, 22.4, 10.8, spruce)
    m.box(7.0, 23.9, 7.0, 9.0, 25.6, 9.0, spruce)
    m.box(6.2, 14.4, 6.2, 9.8, 15.4, 9.8, brass)
    # The peg, and what is still tied to it.
    m.bar(10.4, 3.4, 12.6, 12.2, 1.6, 1.6, ash)
    m.spike(10.3, 3.6, 9.6, 0.6, 1.6, walnut, depth=1.4, steps=3)
    m.ring(12.2, 10.6, 1.5, 0.7, 2.4, cord, segs=8)
    m.path([(12.8, 9.4), (14.2, 6.0), (13.6, 2.2), (14.8, -1.6)], 0.7, 0.7, cord)


@model('flight_rib_bow', kind='bow', grip=(3.2, 8))
def rib_bow(m):
    """Two ribs out of a wing, bent forward and back like a gull's, with pale cloth still stretched along them in barbs, a strut between them at the
    grip and wire for a string."""
    for s in (1, -1):
        def up(y):
            return 8 + s * y
        points = [(3.4, 2.2), (5.4, 6.2), (8.6, 9.0), (9.8, 13.2), (8.2, 18.6)]
        m.path([(x, up(y)) for x, y in points], 1.9, 1.9, spruce, taper=0.55)
        m.path([(x - 1.0, up(y)) for x, y in points[:-1]], 0.7, 2.3, ash)
        for i, (x, y, long) in enumerate(((4.0, 4.0, 3.0), (5.4, 6.0, 3.8), (7.0, 7.8, 4.3), (8.6, 9.6, 4.4), (9.2, 11.6, 4.0), (9.0, 13.6, 3.3), (8.7, 15.4, 2.5))):
            m.bar(x - 0.4, up(y), x - 0.4 - long * 0.78, up(y + long * 0.72), 1.7, 0.7, vane if i < 5 else dark)
        m.gem(8.4, up(18.9), 1.5, 1.5, brass)
        m.box(2.0, min(up(2.0), up(3.2)), 6.7, 5.0, max(up(2.0), up(3.2)), 9.3, brass)
    m.slab(2.2, 5.8, 4.4, 10.2, 2.4, cord)
    m.slab(8.05, -10.6, 8.35, 26.6, 0.35, wire)


@model('flight_cup_staff', grip=(8, -1), motion='staff')
def cup_staff(m):
    """An instrument for counting the wind on a pole of spruce: a brass box with a white dial and a red hand, a spindle out of the top of it and four
    copper cups on a cross, all of them open the same way round."""
    m.rod(8, -15, 13, 1.8, spruce).rod(8, -16, -14.4, 2.5, iron)
    for y in (-5, -3.4, -1.8, -0.2, 1.4):
        m.rod(8, y, y + 1.2, 2.5, cord)
    m.box(5.0, 13, 5.6, 11.0, 19.6, 10.4, brass)
    m.box(4.6, 12.6, 5.2, 11.4, 13.6, 10.8, walnut).box(4.6, 19.0, 5.2, 11.4, 20.0, 10.8, walnut)
    m.box(5.6, 14.0, 10.3, 10.4, 18.6, 10.8, face_white)
    m.bar(8, 16.3, 9.4, 17.8, 0.5, 0.3, red, zc=11.0)
    m.box(7.75, 16.05, 10.8, 8.25, 16.55, 11.2, ink)
    m.rod(8, 20, 24.6, 1.1, steel).rod(8, 24.2, 25.8, 2.2, brass)
    m.box(-0.8, 24.6, 7.6, 16.8, 25.4, 8.4, steel).box(7.6, 24.6, -0.8, 8.4, 25.4, 16.8, steel)
    for cx, cz, open_ in ((-2.6, 8, 'z+'), (18.6, 8, 'z-'), (8, -2.6, 'x-'), (8, 18.6, 'x+')):
        along = 'x' if open_[0] == 'x' else 'z'
        sign = 1 if open_[1] == '+' else -1
        for k, (r, d0, d1) in enumerate(((1.3, 1.9, 2.5), (2.2, 0.9, 1.9), (2.8, -0.9, 0.9))):
            a, b = -sign * d0, -sign * d1
            if along == 'z':
                m.box(cx - r, 25 - r, cz + a, cx + r, 25 + r, cz + b, copper)
            else:
                m.box(cx + a, 25 - r, cz - r, cx + b, 25 + r, cz + r, copper)
        rim = sign * 0.95
        if along == 'z':
            m.box(cx - 2.1, 22.9, cz + rim - 0.1, cx + 2.1, 27.1, cz + rim + 0.15, ink)
        else:
            m.box(cx + rim - 0.1, 22.9, cz - 2.1, cx + rim + 0.15, 27.1, cz + 2.1, ink)


@model('flight_beak_pick', grip=(8, 0))
def beak_pick(m):
    """A pick with a gull's beak for a head: a long yellow curve that comes down to a hook, a red spot under it, a pale round skull behind and a
    short grey tail to balance it."""
    haft(m, -7, 15, 1.9, spruce, cord, [(-5.4, 1.4)], cap=iron)
    m.box(5.4, 14.6, 5.4, 10.6, 19.8, 10.6, face_white).box(6.0, 13.8, 6.0, 10.0, 20.6, 10.0, face_white)
    m.box(9.0, 17.0, 5.1, 10.2, 18.2, 10.9, ink)
    m.path([(10.4, 17.2), (14.6, 17.4), (18.4, 16.0), (20.4, 12.8), (20.0, 10.4)], 3.2, 2.8, gull, taper=0.35)
    m.path([(10.4, 15.0), (14.4, 14.9), (17.4, 13.6)], 1.7, 2.3, gull, taper=0.6)
    m.box(15.4, 12.8, 6.7, 17.0, 14.2, 9.3, red)
    m.path([(5.6, 17.4), (1.8, 16.8), (-1.4, 14.6)], 3.0, 2.2, grey, taper=0.5)
    m.path([(5.6, 19.0), (2.4, 19.0), (-0.8, 17.4)], 1.7, 1.6, dark, taper=0.6)
    m.mirror_x()


@model('flight_spar_hatchet', grip=(8, 0))
def spar_hatchet(m):
    """A small side axe with a wide thin blade on a very long straight haft, and three curls of spruce shaving that have caught on it."""
    m.rod(8, -9, 20, 1.8, spruce).rod(8, -10, -8.6, 2.5, walnut)
    for y in (-6.6, -5.0, -3.4, -1.8, -0.2):
        m.rod(8, y, y + 1.2, 2.4, cord)
    m.box(6.2, 15.6, 6.4, 9.8, 20.4, 9.6, iron)
    m.box(9.8, 15.4, 7.0, 13.0, 20.8, 9.0, iron)
    m.box(12.6, 13.0, 7.3, 15.2, 22.0, 8.7, steel)
    m.box(15.0, 11.6, 7.6, 16.6, 22.8, 8.4, bright)
    m.box(4.8, 16.8, 6.8, 6.2, 19.4, 9.2, steel)
    m.rod(8, 20.4, 21.6, 2.4, ash)
    for cx, cy, r in ((5.4, 12.2, 1.6), (10.4, 11.0, 1.3), (6.0, 8.4, 1.1)):
        m.arc(cx, cy, r, 20, 330, 0.5, 1.5, ash, segs=7)
    m.mirror_x()


@model('flight_runner_shovel', grip=(8, 0))
def runner_shovel(m):
    """A shovel made of a landing runner: a long narrow blade of ash that curls up at the end like the front of a sledge, shod with iron, with two wires
    crossed over it where it was braced."""
    haft(m, -8, 12, 1.9, spruce, cord, [(-6.4, 0.8)], cap=walnut)
    m.box(4.4, 11.4, 7.0, 11.6, 13.4, 9.2, walnut)
    m.box(4.8, 13.4, 7.5, 11.2, 24.0, 8.7, ash)
    m.box(4.4, 13.4, 7.2, 5.4, 24.0, 9.6, spruce).box(10.6, 13.4, 7.2, 11.6, 24.0, 9.6, spruce)
    m.lean(24.0, 8.1, 27.6, 9.4, 4.6, 11.4, 1.2, ash)
    m.lean(27.4, 9.3, 29.8, 12.4, 4.8, 11.2, 1.2, ash)
    m.lean(29.6, 12.2, 29.8, 14.6, 5.0, 11.0, 1.2, iron)
    m.box(4.2, 22.6, 7.0, 11.8, 24.2, 7.8, iron)
    m.bar(5.0, 14.2, 11.0, 21.8, 0.4, 0.4, wire, zc=9.4).bar(11.0, 14.2, 5.0, 21.8, 0.4, 0.4, wire, zc=9.4)
    m.box(7.4, 17.4, 9.0, 8.6, 18.6, 9.8, brass)


@model('flight_dune_comb', grip=(8, 0))
def dune_comb(m):
    """A rake with a pale head as wide as a man's chest and eleven thin teeth, worn down at one side, that are set in a line like barbs."""
    haft(m, -8, 19, 1.8, spruce, cord, [(-6.4, 0.6)], cap=iron)
    m.bar(8, 15, 3.6, 21.4, 1.0, 1.0, ash).bar(8, 15, 12.4, 21.4, 1.0, 1.0, ash)
    m.box(-3.0, 21.0, 6.6, 19.0, 23.6, 9.4, ash)
    m.box(-3.6, 20.6, 6.4, -2.2, 24.0, 9.6, brass).box(18.2, 20.6, 6.4, 19.6, 24.0, 9.6, brass)
    for i in range(11):
        x = -1.6 + 1.92 * i
        m.box(x - 0.35, 21.6, 9.2, x + 0.35, 22.4, 14.6 - 0.24 * i, quill if i % 2 else vane)


@model('flight_kite_line', grip=(8, -1), scale=0.75)
def kite_line(m):
    """A stick with a wooden drum of line on it, and where a hook would be a box kite no bigger than a hand, two boxes of cloth on four sticks."""
    m.path([(8, -7), (8, 7), (8.3, 17), (9.4, 27), (10.4, 31)], 1.6, 1.6, spruce, taper=0.55)
    m.rod(8, -5.4, 0.6, 2.3, cord).rod(8, -8, -7, 2.4, brass)
    m.box(6.0, 2.0, 5.6, 10.0, 6.4, 10.4, cord)
    m.box(5.4, 1.4, 5.0, 10.6, 2.2, 11.0, walnut).box(5.4, 6.2, 5.0, 10.6, 7.0, 11.0, walnut)
    m.bar(10.4, 2.4, 12.6, 2.4, 0.8, 0.8, brass)
    m.path([(10.4, 30.8), (13.0, 25), (13.8, 19.4)], 0.35, 0.35, cord)
    for y0, y1 in ((8.6, 12.0), (15.4, 18.8)):
        m.box(11.2, y0, 5.4, 11.7, y1, 10.6, vane).box(16.1, y0, 5.4, 16.6, y1, 10.6, vane)
        m.box(11.2, y0, 5.2, 16.6, y1, 5.7, covert).box(11.2, y0, 10.3, 16.6, y1, 10.8, covert)
    for x in (11.2, 16.0):
        for z in (5.2, 10.2):
            m.box(x, 8.0, z, x + 0.6, 19.4, z + 0.6, spruce)
    m.path([(13.8, 8.2), (14.8, 5.6), (13.4, 3.0), (14.6, 0.6)], 0.8, 0.3, wool)


@model('flight_trim_tab', kind='block')
def trim_tab(m):
    """A strip of tin on a hinge at the end of a scrap of wing. It has been bent up a little by somebody's thumb, and a bit of red yarn is tied to it."""
    m.box(1.2, 5.2, 4.2, 9.4, 7.0, 12.2, vane)
    m.box(1.2, 4.6, 4.2, 3.0, 7.6, 12.2, spruce)
    for z in (5.0, 7.4, 9.8):
        m.box(1.0, 7.0, z, 9.4, 7.5, z + 1.0, covert)
    m.box(9.2, 5.3, 3.8, 10.4, 6.9, 12.6, brass)
    m.bar(10.2, 6.1, 15.2, 8.6, 0.8, 8.0, steel)
    m.bar(14.6, 8.2, 15.6, 9.6, 0.8, 8.0, bright)
    m.path([(13.4, 8.4), (13.8, 11.0), (12.6, 13.0), (13.8, 15.0)], 0.7, 0.7, wool)
    m.box(12.6, 7.6, 7.4, 14.2, 8.6, 8.6, wool)


@model('flight_ground_peg', kind='block')
def ground_peg(m):
    """A peg of ash knocked half into a square of sand and leaning back against its rope, with an iron cap split by the mallet."""
    m.box(2.4, 0, 2.4, 13.6, 2.0, 13.6, covert).box(3.6, 2.0, 3.6, 12.4, 3.2, 12.4, covert)
    m.bar(9.4, 1.6, 6.2, 12.6, 2.6, 2.6, ash)
    m.bar(6.4, 11.8, 5.8, 14.2, 3.4, 3.4, iron)
    m.bar(6.9, 9.2, 6.6, 10.6, 3.4, 3.4, cord)
    m.path([(7.8, 9.8), (11.4, 7.6), (15.2, 6.6)], 0.9, 0.9, cord)
    m.box(14.6, 5.8, 7.2, 15.8, 7.4, 8.8, brass)


@model('flight_stopwatch', kind='block')
def stopwatch(m):
    """A silver stopwatch as thick as a biscuit: a crown to press, a ring to hang it by, a white dial with twelve marks, and one red hand that points at
    the last of them."""
    for w, h in ((11.6, 7.0), (7.0, 11.6), (9.8, 9.8)):
        m.box(8 - w / 2, 7 - h / 2, 6.6, 8 + w / 2, 7 + h / 2, 9.6, steel)
    for w, h in ((10.0, 6.0), (6.0, 10.0), (8.4, 8.4)):
        m.box(8 - w / 2, 7 - h / 2, 6.2, 8 + w / 2, 7 + h / 2, 6.7, face_white)
    for i in range(12):
        a = math.tau * i / 12
        r = 4.0
        long = 0.55 if i % 3 else 0.9
        m.box(8 + r * math.sin(a) - 0.3, 7 + r * math.cos(a) - long / 2, 6.05, 8 + r * math.sin(a) + 0.3, 7 + r * math.cos(a) + long / 2, 6.25, ink)
    m.bar(8, 7, 8, 10.6, 0.6, 0.3, red, zc=5.9)
    m.box(7.5, 6.5, 5.6, 8.5, 7.5, 6.2, brass)
    m.rod(8, 12.6, 14.2, 2.2, steel).rod(8, 14.0, 15.2, 3.0, bright)
    m.ring(8, 15.6, 1.7, 0.6, 0.7, brass, segs=8)


# the box kite armour

@armor('flight_box_kite')
def box_kite(s):
    """Somebody who has strapped a flying machine to himself: pale cloth vaned like a feather over struts of spruce, wire crossed over the chest with a
    ring in the middle, a fan of grey barbs over the eyes, a length of rail down the back and on it two planes one over the other."""
    s.ramp('vane', ['FFFBEE', 'F0E8D4', 'D8CDB4', 'B4A88E'], 'VvWw')
    s.ramp('strut', ['D8AE72', 'B48A50', '8A6436', '5E4222'], 'SsTt')
    s.ramp('barb', ['C8D0D8', '98A2AE', '6A7480', '464E5A'], 'BbCc')
    s.ramp('wire', ['8A9098', '4A4E56', '2C2E36'], 'IiJ')
    s.ramp('brass', ['FFE6A0', 'E2B04C', 'A67A26'], 'GgH')
    s.ramp('wool', ['D86A54', 'B03C2C', '7A2418'], 'PpQ')
    # The fan: seven barbs over the brow, the middle one the longest.
    s.crest = [('barb', 7.2, 9.6, -0.9, 8.8, 25.2, 0.5), ('barb', 5.2, 9.8, -0.8, 6.8, 23.2, 0.4), ('barb', 9.2, 9.8, -0.8, 10.8, 23.2, 0.4),
               ('barb', 3.2, 10.0, -0.7, 4.8, 20.4, 0.3), ('barb', 11.2, 10.0, -0.7, 12.8, 20.4, 0.3), ('barb', 1.2, 10.2, -0.6, 2.8, 17.0, 0.2), ('barb', 13.2, 10.2, -0.6, 14.8, 17.0, 0.2)]

    def vaned(part, face, x0, y0, x1, y1, flip=False):
        # Barbs lean down and out from the middle, two pixels each, with a shaded line under every one.
        wide = x1 - x0
        for y in range(y0, y1):
            for x in range(x0, x1):
                k = (y * 2 + ((x - x0) if not flip else (wide - 1 - (x - x0)))) % 6
                part.put(face, x, y, 'VVvvWw'[k])

    h = s.head
    h.shade('vane')
    for face in 'frbl':
        vaned(h, face, 0, 0, 8, 8, face in 'rb')
        h.hline(face, 0, 0, 8, 'S').hline(face, 1, 0, 8, 'T')
    # The visor is barbs side by side with a gap to look through.
    h.map('f', ['SSsGgsSS', 'TBbHHbBT', 'BbCBBCbB', 'bCcbbcCb', 'C......C', 'cb....bc', 'vC....Cv', 'WvCccCvW'])
    for face in 'rl':
        h.map(face, ['SsSsSsSs', 'TtTtTtTB', '______bC', '______Cc'])
        h.map(face, ['iIiIiIiI'], y=6)
    h.map('t', ['BbCbbCbB', 'SsVvvVsS', 'SsVvvVsS', 'SsWvvWsS', 'SsWvvWsS', 'SsVvvVsS', 'SsVvvVsS', 'TtTTTTtT'])
    b = s.body
    for face, wide in (('f', 8), ('b', 8), ('r', 4), ('l', 4)):
        vaned(b, face, 0, 0, wide, 12, face == 'b')
    b.vline('f', 0, 0, 12, 's').vline('f', 7, 0, 12, 'T')
    b.hline('f', 0, 0, 8, 'S').hline('f', 6, 0, 8, 'T').hline('f', 11, 0, 8, 's')
    # Wire from corner to corner in both halves, with a brass ring where it crosses.
    for i in range(6):
        for x in {round(i * 7 / 5)}:
            b.put('f', x, i, 'i').put('f', 7 - x, i, 'i')
            b.put('f', x, i + 6, 'i').put('f', 7 - x, i + 6, 'i')
    b.map('f', ['GG', 'GH'], x=3, y=2)
    b.map('f', ['gG', 'Hg'], x=3, y=8)
    # The rail: two boards and an iron strap, with a sleeper every so often.
    b.rect('b', 2, 0, 6, 12, 's').vline('b', 2, 0, 12, 'S').vline('b', 5, 0, 12, 't')
    b.rect('b', 3, 0, 5, 12, 'i').vline('b', 3, 0, 12, 'I')
    for y in (1, 6, 11):
        b.hline('b', y, 0, 8, 'T')
        b.hline('b', y, 3, 5, 'I')
    for face in 'rl':
        b.hline(face, 0, 0, 4, 'S').hline(face, 6, 0, 4, 'T')
        for i in range(4):
            b.put(face, i, i + 1, 'i').put(face, 3 - i, i + 7, 'i')
    a = s.arm
    for face in 'frbl':
        vaned(a, face, 0, 0, 4, 12, face in 'rb')
        a.map(face, ['SsSs', 'BbBb', 'CcCc'], y=0)
        a.hline(face, 5, 0, 4, 'S').hline(face, 6, 0, 4, 'T')
        a.map(face, ['pPpp', 'QpQp'], y=8)
        a.map(face, ['TtTt', 'IiIi'], y=10)
    a.map('t', ['SsSs', 'sGgT', 'sgHT', 'TtTt'])
    w = s.waist
    w.shade('strut')
    for face in 'fb':
        w.map(face, ['SsSsSsSs', 'iIiIiIiI', 'VvWVvWVv', 'vWwvWwvW', 'WwVWwVWw', 'TtTtTtTt'], y=6)
    for face in 'rl':
        w.map(face, ['SsSs', 'iIiI', 'VvWV', 'vWwv', 'WwVW', 'TtTt'], y=6)
    w.map('f', ['GGg', 'GHg', 'ggH'], x=2, y=6)
    g = s.leg
    g.shade('vane')
    for face in 'frbl':
        vaned(g, face, 0, 0, 4, 9, face in 'rb')
        for i in range(4):
            g.put(face, i, 1 + i, 'i').put(face, 3 - i, 5 + i, 'i')
        g.map(face, ['SsSs', 'TtTt', 'tTtT'], y=9)
    f = s.foot
    f.shade('strut')
    for face in 'frbl':
        f.map(face, ['IiIi', 'SsSs', 'sTsT', 'TtTt', 'SSss', 'iIJi'], y=6)
    f.map('u', ['SssT', 'IiiJ', 'IiiJ', 'SssT'])
    planes(s)


def planes(s):
    """Two planes across the back, one over the other. The game hangs the halves of a pair of wings from the shoulders and leans them apart, so each half
    is drawn slanted by as much and the planes come out level."""
    wing, lean = s.wing, 0.13
    for face in 'bf':
        for v in range(20):
            for u in range(10):
                x, y = -(u + 0.5), v + 0.5
                px, py = 5 + x * math.cos(lean) + y * math.sin(lean), -x * math.sin(lean) + y * math.cos(lean)
                tone = None
                for top in (2.2, 11.6):
                    if top <= py < top + 5.4:
                        k = int(py - top + 0.55 * abs(px)) % 3
                        tone = 'BbC'[k] if px < -3.6 else 'VvW'[k]
                        if py - top < 1.0:
                            tone = 'S'
                        elif py - top > 4.5:
                            tone = 'C' if px < -3.6 else 'w'
                if tone is None and 7.4 <= py < 11.8:
                    along = (py - 7.4) / 4.4
                    if abs(px + 2.6) < 0.62 or abs(px - 2.8) < 0.62:
                        tone = 's' if px > 0 else 'T'
                    elif abs(px - (2.8 - 5.4 * along)) < 0.42 or abs(px - (-2.6 + 5.4 * along)) < 0.42:
                        tone = 'i'
                wing.put(face, (9 - u) if face == 'f' else u, v, tone)
    for face in 'rltu':
        wide, high = wing.size(face)
        wing.clear(face, 0, 0, wide, high)


@model('flight_box_kite_helmet', kind='worn', gui=ICON_VIEW)
def barb_visor(m):
    """A cap of pale cloth over a frame of spruce with a fan of grey barbs standing up from the brow."""
    m.box(1.4, 1.6, 1.6, 14.6, 10.4, 14.4, vane)
    m.box(1.0, 9.2, 1.2, 15.0, 11.0, 14.8, spruce)
    m.box(3.4, 1.0, 0.8, 12.6, 5.6, 2.2, ink)
    m.box(1.0, 5.6, 0.8, 15.0, 7.4, 2.4, grey).box(1.0, 1.4, 0.8, 3.6, 5.8, 2.4, grey).box(12.4, 1.4, 0.8, 15.0, 5.8, 2.4, grey)
    for i, (x, high) in enumerate(((8, 21.4), (5.6, 19.6), (10.4, 19.6), (3.4, 17.0), (12.6, 17.0), (1.4, 13.8), (14.6, 13.8))):
        lean = (x - 8) * 0.42
        m.bar(x, 7.4, x + lean, high, 2.0, 0.9, grey if i % 2 else dark, zc=0.9)
        m.bar(x + lean * 0.7, 7.4 + (high - 7.4) * 0.72, x + lean, high + 0.5, 1.2, 0.6, bright, zc=0.7)
    m.box(7.0, 7.2, 0.0, 9.0, 9.2, 0.9, brass)


@model('flight_box_kite_chestplate', kind='worn', gui=ICON_VIEW)
def strutted_planes(m):
    """A coat of cloth in two boxes with wire crossed over each, two planes over the shoulders with struts between them and a length of rail behind."""
    m.box(3.4, 1.0, 5.2, 12.6, 12.6, 10.8, vane)
    for y in (0.8, 6.2, 11.6):
        m.box(3.0, y, 4.8, 13.0, y + 1.2, 11.2, spruce)
    for y0, y1 in ((2.0, 6.2), (7.4, 11.6)):
        m.bar(3.8, y0, 12.2, y1, 0.5, 0.5, wire, zc=4.9).bar(12.2, y0, 3.8, y1, 0.5, 0.5, wire, zc=4.9)
        m.box(7.2, (y0 + y1) / 2 - 0.8, 4.4, 8.8, (y0 + y1) / 2 + 0.8, 5.0, brass)
    for x0, x1 in ((-0.6, 3.4), (12.6, 16.6)):
        m.box(x0, 12.0, 4.6, x1, 13.0, 11.6, vane).box(x0, 8.4, 4.6, x1, 9.4, 11.6, covert)
        for z in (5.2, 10.2):
            m.rod((x0 + x1) / 2, 9.4, 12.0, 0.7, spruce, zc=z)
        m.box(x0, 11.8, 4.2, x1, 13.2, 5.0, spruce)
    m.box(6.4, 0.4, 11.2, 9.6, 15.0, 12.4, ash).box(7.4, 0.4, 12.3, 8.6, 15.0, 12.9, iron)


@model('flight_box_kite_leggings', kind='worn', gui=ICON_VIEW)
def braced_breeches(m):
    """Wide breeches of pale cloth under a belt of spruce, with wire crossed down each leg and a strut round each knee."""
    m.box(3.2, 12.0, 5.0, 12.8, 14.6, 11.0, spruce)
    m.box(6.8, 11.8, 4.4, 9.2, 14.8, 5.2, brass)
    for x0, x1 in ((3.0, 7.6), (8.4, 13.0)):
        m.box(x0, 5.4, 5.2, x1, 12.0, 10.8, vane)
        m.box(x0 + 0.4, 0.8, 5.8, x1 - 0.4, 5.4, 10.2, covert)
        m.box(x0 - 0.2, 4.6, 5.0, x1 + 0.2, 5.8, 11.0, spruce)
        m.bar(x0 + 0.2, 6.0, x1 - 0.2, 11.6, 0.5, 0.5, wire, zc=5.0).bar(x1 - 0.2, 6.0, x0 + 0.2, 11.6, 0.5, 0.5, wire, zc=5.0)
        m.box(x0 + 0.2, 0.6, 5.6, x1 - 0.2, 1.6, 10.4, walnut)


@model('flight_box_kite_boots', kind='worn', gui=ICON_VIEW)
def runner_boots(m):
    """Boots of brown leather that stand on runners: a long board under each, turned up in front like a sledge, with a strut at heel and toe."""
    for x0, x1 in ((1.6, 7.0), (9.0, 14.4)):
        m.box(x0 + 0.5, 3.6, 5.8, x1 - 0.5, 11.0, 12.2, walnut)
        m.box(x0 + 0.3, 3.4, 2.8, x1 - 0.3, 6.6, 12.4, walnut)
        m.box(x0 + 0.2, 9.8, 5.4, x1 - 0.2, 11.4, 12.6, wool)
        for z in (3.6, 10.6):
            m.box(x0 + 0.6, 1.6, z, x0 + 1.4, 3.6, z + 0.9, spruce).box(x1 - 1.4, 1.6, z, x1 - 0.6, 3.6, z + 0.9, spruce)
        m.box(x0, 0.6, 0.6, x1, 1.7, 14.6, ash)
        m.lean(1.1, 0.9, 3.6, -1.2, x0, x1, 1.1, ash)
        m.box(x0, 0.0, 0.6, x1, 0.7, 14.6, iron)


# who runs about there

class Facing:
    """A kit whose front is -Z, as the front of everything else here is."""

    def __init__(self, kit):
        self.kit = kit

    def at(self, cx, cy, cz, sx, sy, sz, tone, glow=False, rot=None):
        if rot and rot[0] in 'xy':
            rot = (rot[0], -rot[1])
        self.kit.at(cx, cy, -cz, sx, sy, sz, tone, glow=glow, rot=rot)


@humanoid('flight_tryer')
def tryer_look(s):
    """Somebody who means it: a brown leather coat done up to the chin, a red scarf, a cap with flaps and round goggles in place of a face. His wings are
    no part of him. They are strapped on."""
    s.ramp('coat', ['B08858', '8A6238', '644424', '402A16'], 'LlMm')
    s.ramp('cap', ['9A7248', '74502C', '4C321A'], 'KkJ')
    s.ramp('wool', ['E0705A', 'B83E2C', '7E2618'], 'PpQ')
    s.ramp('strap', ['F0E4C6', 'CDBE9A', '9A8C6C'], 'SsT')
    s.ramp('brass', ['FFE6A0', 'E0AE48', 'A07424'], 'GgH')
    s.ramp('glass', ['E8F6FF', '9CC4D8', '4C7488', '24404E'], 'NnOo')
    s.ramp('tweed', ['A8A290', '7E7868', '585446'], 'UuV')
    s.cover('coat')
    b = s.body
    for face in 'frbl':
        wide = b.size(face)[0]
        b.rect(face, 0, 0, wide, 12, 'l')
        b.hline(face, 11, 0, wide, 'm').hline(face, 0, 0, wide, 'P').hline(face, 1, 0, wide, 'Q')
    b.vline('f', 4, 2, 12, 'm').vline('f', 3, 2, 12, 'L')
    for y in (3, 5, 7, 9):
        b.put('f', 4, y, 'G')
    # The harness: over both shoulders and round under the arms.
    for i in range(2, 11):
        b.put('f', 1, i, 's').put('f', 6, i, 's').put('b', 1 + i // 2, i, 's').put('b', 6 - i // 2, i, 's')
    for face in 'frbl':
        b.hline(face, 6, 0, b.size(face)[0], 'S').hline(face, 7, 0, b.size(face)[0], 'T')
    b.map('f', ['Gg', 'gH'], x=3, y=6)
    b.map('f', ['pPQ', 'pQ_', 'P__'], x=5, y=1)
    a = s.arm
    for face in 'frbl':
        a.rect(face, 0, 0, 4, 12, 'l').vline(face, 3, 0, 12, 'M')
        for y in (2, 6):
            a.hline(face, y, 0, 4, 'S').hline(face, y + 1, 0, 4, 'T')
        a.rect(face, 0, 9, 4, 12, 'K').hline(face, 9, 0, 4, 'J')
    g = s.leg
    for face in 'frbl':
        for y in range(8):
            for x in range(4):
                g.put(face, x, y, 'UuuV'[(x + y) % 4])
        g.rect(face, 0, 8, 4, 12, 'k').hline(face, 8, 0, 4, 'J').hline(face, 11, 0, 4, 'm')
    s.head.shade('cap')
    s.head.map('f', ['KkkkkkkJ', 'kKkkkkJk', 'gGGggGGH', 'GNnGGNnG', 'GnOggnOg', 'HggHHggH', 'kPPPPPPJ', 'pPQPPQPp'])
    for face in 'rlb':
        s.head.rect(face, 0, 0, 8, 8, 'k').hline(face, 3, 0, 8, 'J').hline(face, 4, 0, 8, 'T').rect(face, 0, 6, 8, 8, 'p')
    k = Facing(s.kit)
    for sign in (-1, 1):
        k.at(sign * 2.0, 0.4, -4.7, 3.0, 3.0, 1.0, 'E0AE48')
        k.at(sign * 2.0, 0.4, -5.2, 2.0, 2.0, 0.6, 'A8D4E4', glow=True)
        k.at(sign * 4.6, -1.0, 0.6, 1.0, 5.4, 3.6, '74502C')
    k.at(0, 4.6, -1.2, 8.8, 1.2, 9.6, '5A3C20')
    k.at(0, 4.4, -5.4, 7.0, 0.8, 1.8, '74502C')
    # Two ends of the scarf. They are always blown back.
    k.at(2.6, -3.4, 6.6, 2.0, 1.0, 5.4, 'B83E2C', rot=('x', 12))
    k.at(1.0, -4.2, 6.2, 1.8, 1.0, 4.4, 'E0705A', rot=('x', -8))


@shell('flight_tryer', 'biped')
def tryer_wings(kit):
    """A pair of wings that go straight out from the shoulders: two planes each, with struts and wire between them, and the ends dark."""
    k = Facing(kit)
    for sx in (-1, 1):
        for y, tone, under in ((25.6, 'F0E8D4', 'D8CDB4'), (17.6, 'E6DCC4', 'C8BCA0')):
            k.at(sx * 13.2, y, 1.6, 17.6, 0.8, 6.4, tone)
            k.at(sx * 13.2, y - 0.6, 1.6, 17.0, 0.5, 5.8, under)
            k.at(sx * 13.2, y + 0.1, -1.8, 18.0, 1.2, 1.2, '9A7040')
            k.at(sx * 22.6, y, 2.2, 2.4, 0.8, 5.0, '5C6674')
            for i in range(5):
                k.at(sx * (6.8 + i * 3.4), y + 0.1, 5.4, 2.4, 0.6, 2.4, 'F8F2E2' if i % 2 else 'CFC4AA')
        for x in (7.2, 14.0, 20.6):
            k.at(sx * x, 21.6, -1.6, 0.9, 7.4, 0.9, 'B48A50')
            k.at(sx * x, 21.6, 4.0, 0.7, 7.4, 0.7, '8A6436')
        for x in (10.6, 17.3):
            k.at(sx * x, 21.6, -1.6, 0.35, 9.6, 0.35, '3C3F45', rot=('z', 43))
            k.at(sx * x, 21.6, -1.6, 0.35, 9.6, 0.35, '3C3F45', rot=('z', -43))


@humanoid('flight_ballast')
def ballast_look(s):
    """Bags of sand, filled, tied and piled up until somebody could have been standing there. They hang over each other at every joint, and where one
    has split a thin line of sand runs out of it."""
    s.ramp('sack', ['D8C096', 'B69A6C', '907648', '665030'], 'RrSs')
    s.ramp('twine', ['8A6A40', '5A4226', '3A2A16'], 'TtU')
    s.ramp('sand', ['F2EDE0', 'D2CCBE', 'A8A294'], 'Aab')
    s.ramp('hole', ['3A3026', '1C160E'], 'Hh')
    s.cover('sack')

    def bags(part, face, high, lay, shift=0):
        wide = part.size(face)[0]
        for y in range(high):
            row = (y + shift) % lay
            for x in range(wide):
                weave = (x + y) % 2
                tone = 'R' if row == 0 else 's' if row == lay - 1 else ('r', 'S')[weave] if row > lay // 2 else ('R', 'r')[weave]
                part.put(face, x, y, tone)
    for part, high, lay, shift in ((s.body, 12, 4, 0), (s.arm, 12, 4, 2), (s.leg, 12, 6, 0)):
        for face in 'frbl':
            bags(part, face, high, lay, shift)
    for y in (3, 7, 11):
        for face in 'fb':
            s.body.put(face, (y * 3) % 8, y, 'T').put(face, (y * 3 + 1) % 8, y, 't')
    s.body.vline('f', 5, 5, 12, 'a').put('f', 5, 5, 'h').put('f', 6, 5, 'H').put('f', 5, 9, 'A')
    for face in 'frbl':
        s.arm.hline(face, 5, 0, 4, 't').hline(face, 9, 0, 4, 'T')
        s.leg.hline(face, 5, 0, 4, 't')
    s.head.shade('sack')
    for face in 'frbl':
        bags(s.head, face, 8, 8)
        s.head.hline(face, 7, 0, 8, 't')
    # A seam for a mouth and two places where the cloth is worn through.
    s.head.map('f', ['RrRrRrRr', 'rRrRrRrR', 'rHhRrHhr', 'RhhrRhhR', 'rSrRrSrS', 'STtTtTtS', 'sSsSsSsS', 'tUtUtUtU'])
    k = Facing(s.kit)
    k.at(0, 5.6, 0, 9.6, 3.2, 9.6, 'B69A6C')
    k.at(0, 7.8, 0, 6.6, 1.6, 6.6, 'D8C096')
    k.at(0, 9.4, 0, 2.6, 2.4, 2.6, '907648')
    k.at(0, 8.9, 0, 3.4, 0.9, 3.4, '5A4226')
    k.at(0, 11.2, 0, 4.4, 1.6, 4.4, 'D8C096')
    for sx in (-1, 1):
        # The two over the shoulders are the biggest.
        k.at(sx * 7.6, -4.6, 0, 7.6, 4.6, 8.6, 'C4A878', rot=('z', sx * -12))
        k.at(sx * 7.2, -2.4, 0, 5.6, 1.2, 6.6, 'E0CAA2', rot=('z', sx * -12))
        k.at(sx * 11.4, -5.2, 0, 1.4, 2.0, 2.0, '5A4226')


@humanoid('flight_timekeeper')
def timekeeper_look(s):
    """A tall man in a long black coat with a high white collar and a bowler hat. Where his face should be there is the dial of a stopwatch, lit from
    behind, and the hand on it goes round."""
    s.ramp('coat', ['4A4C58', '32343E', '20222A', '121318'], 'KkJj')
    s.ramp('shirt', ['FFFFFF', 'E8E8E4', 'BFC0BE'], 'WwX')
    s.ramp('grey', ['8C8E98', '686A74', '4A4C56'], 'GgH')
    s.ramp('silver', ['F4F8FA', 'C4CED6', '8C98A2'], 'SsT')
    s.ramp('red', ['F06A50', 'C0382A', '801E16'], 'PpQ')
    s.cover('coat')
    b = s.body
    for face in 'frbl':
        wide = b.size(face)[0]
        b.rect(face, 0, 0, wide, 12, 'k').hline(face, 11, 0, wide, 'j')
    b.map('f', ['KwWWWWwK', 'kKwWWwKk', 'kkKwwKkk', 'kkGggGkk', 'kkGggHkk', 'kkKggHkk', 'kkkGHkkk', 'kkkKJkkk'])
    # The chain of a watch, from one pocket to the other.
    b.map('f', ['S____S', '_s__s_', '__sT__'], x=1, y=7)
    b.vline('b', 4, 4, 12, 'j')
    a = s.arm
    for face in 'frbl':
        a.rect(face, 0, 0, 4, 12, 'k').vline(face, 3, 0, 9, 'J').hline(face, 8, 0, 4, 'w').hline(face, 9, 0, 4, 'X').rect(face, 0, 10, 4, 12, 'W')
    g = s.leg
    for face in 'frbl':
        g.rect(face, 0, 0, 4, 7, 'k').hline(face, 6, 0, 4, 'j').rect(face, 0, 7, 4, 11, 'g').hline(face, 11, 0, 4, 'j')
        g.vline(face, 1, 7, 11, 'G')
    s.head.shade('coat')
    s.head.map('f', ['jJJJJJJj', 'JTsSSsTJ', 'JsWWpWsJ', 'JSWWpWSJ', 'JSWWQWSJ', 'JsWWWWsJ', 'JTsSSsTJ', 'WWWWWWWW'])
    for face in 'rlb':
        s.head.rect(face, 0, 0, 8, 7, 'J').hline(face, 7, 0, 8, 'W').hline(face, 6, 0, 8, 'X')
    k = Facing(s.kit)
    # The dial stands out from where a face would be.
    for w, h in ((8.4, 5.2), (5.2, 8.4), (7.2, 7.2)):
        k.at(0, 0.3, -4.7, w, h, 1.2, '8C98A2')
    for w, h in ((7.0, 4.4), (4.4, 7.0), (6.0, 6.0)):
        k.at(0, 0.3, -5.4, w, h, 0.4, 'FFFBEC', glow=True)
    for x, y in ((0, 2.9), (2.6, 0.3), (0, -2.3), (-2.6, 0.3)):
        k.at(x, 0.3 + (y - 0.3), -5.7, 0.7, 0.7, 0.3, '2C2E36')
    k.at(0.6, 1.3, -5.8, 0.6, 2.6, 0.3, 'C0382A', rot=('z', -24))
    k.at(0, 4.9, -4.7, 1.8, 1.4, 1.4, 'C4CED6')
    # The hat.
    k.at(0, 4.9, 0, 11.6, 0.9, 11.6, '16171C')
    k.at(0, 6.6, 0, 8.6, 2.8, 8.6, '20222A')
    k.at(0, 8.4, 0, 7.2, 1.4, 7.2, '20222A')
    k.at(0, 5.7, 0, 8.9, 0.9, 8.9, '686A74')
    # A high collar, open in front.
    for sx in (-1, 1):
        k.at(sx * 4.8, -3.8, -1.2, 1.0, 3.2, 7.0, 'FFFFFF', rot=('z', sx * 9))


@shell('flight_moult', 'vex')
def moult_look(kit):
    """Feathers that go round in the shape of a bird that is not there: long ones out to both sides, a fan behind, small ones where a breast would be,
    and in the middle of it nothing."""
    import random
    r = random.Random(12)
    k = Facing(kit)
    for sx in (-1, 1):
        for i in range(6):
            x = 4.4 + i * 2.9
            y = 9.6 + 2.4 * math.sin(i * 0.8) - (i > 3) * 1.6 * (i - 3)
            tone = ('F6F0E0', 'E4DAC4', 'F6F0E0', 'D8D2C4', '8E98A6', '5C6674')[i]
            k.at(sx * x, y, 0.8 + i * 0.5, 1.7, 0.5, 8.2 - i * 0.55, tone, rot=('y', sx * (14 + i * 8)))
            k.at(sx * x, y + 0.35, 0.8 + i * 0.5, 0.4, 0.4, 7.4 - i * 0.55, 'FFFDF4', rot=('y', sx * (14 + i * 8)))
        k.at(sx * 6.6, 11.6, -2.4, 7.6, 0.6, 2.2, 'CFC4AA', rot=('z', sx * 10))
        k.at(sx * 1.6, 13.4, -6.4, 0.8, 0.8, 0.8, '2C2E36')
    for i in range(5):
        a = (i - 2) * 17
        k.at((i - 2) * 1.9, 8.4 + 0.5 * abs(i - 2), 9.6 - 0.5 * abs(i - 2), 1.7, 0.5, 7.4, '5C6674' if i in (0, 4) else 'E4DAC4', rot=('y', a))
    for i in range(16):
        a, h = i * 2.4, 5.6 + 0.42 * i
        k.at(3.3 * math.cos(a), h, -0.6 + 3.5 * math.sin(a), 1.5, 2.6, 0.5, r.choice(('FFFBEE', 'F0E8D4', 'D8CDB4', 'C8D0D8')), rot=('y', -math.degrees(a) + 60))
    for i in range(7):
        a = i * math.tau / 7
        k.at(1.9 * math.cos(a), 13.4 + 0.3 * (i % 3), -4.4 + 1.8 * math.sin(a), 1.3, 1.9, 0.5, r.choice(('FFFBEE', 'F0E8D4', 'C8D0D8')), rot=('y', -math.degrees(a)))
    k.at(0, 13.0, -7.8, 1.2, 1.0, 2.6, 'E2A83A')


import places_flight  # noqa: E402

places_flight.draw(c)
