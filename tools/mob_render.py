"""
Turns a mob's painted sheets into the picture the game shows. The painter (tools/armor.py) says what goes where and what it is made
of; this lights it and gives it a material, the way somebody would draw it by hand at this size.

  - Every ramp has a name (skin, coat, bone, brass) and a name has a material. Cloth hangs in folds with creases at the elbow and the
    knee, leather is worn pale at the edges, plate has a hard shine, fur lies in strokes, bone is cracked, wood has grain, stone has
    faces and wet things run.
  - Only the plain base coat is drawn again. A line, button or stripe somebody drew stays where it is and gets the light of the part
    it is on. Whatever lies over the coat throws a little shadow on it.
  - The stock face, two bars and a line, becomes a face of that creature's own: eyes with whites, brows, noses, beards, scars and tired
    skin for people, sockets and teeth for the rest, and a glow kept bright in a dark socket. People get ears and hair.
  - Bare ends are finished: hands or claws on an arm that is cloth to the tip, boots or toes on a leg that is cloth to the floor.
  - The boxes of head models and shells get a small baked picture for each side instead of one flat colour.

Everything comes from where a pixel is and the creature's name, so a look painted twice gives the same bytes.
"""
import colorsys
import math
import zlib

import numpy as np
from PIL import Image

STEP = 0.25  # tones are laid in quarter steps of a ramp, so a sheet stays pixel art and never turns into a gradient

MATERIALS = {
    'skin': 'skin body slip sore pink zom husk ghost cr',
    'cloth': 'cloth shirt linen vest smock jersey calico gingham sock cardi canvas sack sheet blanket scarf thread stripe line band rim '
             'white cream grey blue red teal hi hot pink dusk slack trou trouser jeans work apron snow orange sky trim rosette page tag '
             'refl sash tie belt pad cuff collar lining dress skirt towel flag ribbon patch mask hood',
    'coat': 'coat suit jacket cloak robe gown shroud jerkin cape mantle uniform cassock overcoat mackintosh oil dust soot ash floor',
    'leather': 'leather hide strap boot boots glove gloves pack rubber wade saddle bag holster',
    'metal': 'steel iron brass gold lead tin plate hull copper chrome bronze silver mail tank pipe cable barrel verdi gilt wire rivet',
    'fur': 'fur wool hair beard plush grain brush mane fleece feather down',
    'bone': 'bone shell sherd tooth ivory horn antler china porcelain plaster chalk',
    'wood': 'wood bark reed stem root twig cane plank trunk',
    'stone': 'stone brick slate salt sand earth barn rust concrete clay basalt cinder ochre char',
    'paper': 'paper card film net tape wrap rag twine rope cord bandage ticket map news foil string',
    'wet': 'wet sap mud kelp weed rain rime ice glass slime wax ink paint tar fin water gel jelly mir',
    'leaf': 'moss leaf fern grass ivy hedge petal flower lichen',
    'glow': 'lamp lit glow glint eye hazard neon light spark core star sun',
    'fire': 'flame ember fire lava',
    'dark': 'void dark night shade echo end base black shadow',
}
MATERIAL_OF = {name: material for material, names in MATERIALS.items() for name in names.split()}


def seed_of(name, salt=0):
    return zlib.crc32(('%s:%s' % (name, salt)).encode())


def noise(seed, x, y=0):
    return (zlib.crc32(b'%d:%d:%d' % (seed, x, y)) & 0xFFFF) / 65535.0


# Colour

def _lab(rgb):
    c = np.asarray(rgb, dtype=float)[:3] / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = np.cbrt(np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]]) @ c)
    return np.array([0.2104542553 * l[0] + 0.7936177850 * l[1] - 0.0040720468 * l[2], 1.9779984951 * l[0] - 2.4285922050 * l[1] + 0.4505937099 * l[2],
                     0.0259040371 * l[0] + 0.7827717662 * l[1] - 0.8086757660 * l[2]])


def _hex(value):
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(value, str) else value


def _rgb(lab):
    l = lab[0] + 0.3963377774 * lab[1] + 0.2158037573 * lab[2]
    m = lab[0] - 0.1055613458 * lab[1] - 0.0638541728 * lab[2]
    s = lab[0] - 0.0894841775 * lab[1] - 1.2914855480 * lab[2]
    l, m, s = l ** 3, m ** 3, s ** 3
    c = np.array([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                  -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s]).clip(0, 1)
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return tuple(int(v) for v in (c * 255).round().clip(0, 255))


class Ramp:
    """The tones of a material as a line that can be read between its points and a little past both ends."""

    def __init__(self, tones):
        self.points = [_lab(_hex(t)) for t in tones]
        self.cache = {}
        if len(self.points) == 1:
            self.points.append(self.points[0] - np.array([0.1, 0, 0]))
        # Past the light end a tone goes a little warmer and paler, past the dark end a little cooler and richer.
        first, last = self.points[0], self.points[-1]
        lift = max(0.045, min(0.1, abs(first[0] - self.points[1][0]) * 0.8))
        drop = max(0.05, min(0.11, abs(self.points[-2][0] - last[0]) * 0.8))
        self.light = np.array([min(0.99, first[0] + lift), first[1] * 0.86 + 0.002, first[2] * 0.9 + 0.006])
        self.deep = np.array([max(0.04, last[0] - drop), last[1] * 1.02, last[2] - 0.012])

    def gain(self):
        gaps = [abs(a[0] - b[0]) for a, b in zip(self.points, self.points[1:])]
        return max(0.42, min(1.25, 0.088 / max(0.02, sum(gaps) / len(gaps))))

    def at(self, tone):
        tone = round(tone / STEP) * STEP
        if tone not in self.cache:
            top = len(self.points) - 1
            if tone <= 0:
                lab = self.points[0] + (self.light - self.points[0]) * min(1.0, -tone)
            elif tone >= top:
                lab = self.points[-1] + (self.deep - self.points[-1]) * min(1.0, tone - top)
            else:
                i = int(tone)
                lab = self.points[i] + (self.points[i + 1] - self.points[i]) * (tone - i)
            self.cache[tone] = _rgb(lab)
        return self.cache[tone]


# Drawn light. A letter is how far from the middle tone a pixel sits: A and a are lit, b a little, c d e f go down into shadow.

DELTA = {'A': -1.6, 'a': -1.0, 'b': -0.5, '.': 0.0, 'c': 0.5, 'd': 1.0, 'e': 1.5, 'f': 2.0}


def grid(text):
    rows = text.split()
    return [[DELTA[ch] for ch in row] for row in rows]


# Cloth: sleeves, trousers and shirts. The light comes from the upper left of every face.
BODY_FRONT = [grid('ddeeeedd aabb.ccd ab...ccd ab....cd b...d.cd b...dbcd .d..cbcd .db..bcd .cb....d b.b..c.d b.c..ccd ddddddee'),
              grid('ddeeeedd aabbb.cd abb...dd ab...dcd b...dc.d b..dcb.d b..cb..d .d.b..cd .db...cd .cb..c.d bc...ccd ddddddee'),
              grid('ddeeeedd abbb..cd aabb..cd ab.....d b...c..d ..ccdd.d .bbb.ccd bab...cd bb....cd b....c.d c...cc.d ddddddee')]
BODY_BACK = [grid('ddeeeedd aabbbccd abb.d.cd ab..db.d b...db.d b.c.db.d b.db.b.d ..db..cd .cb.db.d b...db.d bc..dbcd ddddddee'),
             grid('ddeeeedd abbbb.cd a......d cccccccd bb..b.cd b..d.c.d b..db.cd ..cb..cd .cb.d..d b...db.d bc..d.cd ddddddee'),
             grid('ddeeeedd aab..ccd ab.cc.cd b.cb.c.d b.b..c.d b.....cd ..c..b.d .cb..b.d .b...c.d b...c..d cc..ccdd ddddddee')]
BODY_SIDE = [grid('ddee bbcd b..c b.cd .c.d c.bd ..cd b..d b.cd .c.d ccde ddee'),
             grid('ddee abcd b.cd ..cd bc.d b..d .cbd ..cd bc.d b.cd ccde ddee')]
LIMB_FRONT = [grid('aabc ab.c b..d b.cd .cdd dcb. abb. b..c b.cd b..d .ccd ddde'),
              grid('aabc a..c b.cd b..d bcd. cb.c ab.d a..d b.cd bc.d .cdd ddde'),
              grid('abbc ab.d a..d b.cd ..dc .d.b dbb. ab.c b..d b.cd c.cd ddde')]
LIMB_OUTER = [grid('Aabb ab.. a..c b..c b.cd cdcb babb a..c b.c. b..c bccd dcde'),
              grid('Aab. a.b. ab.c a..c bc.d .cdc dbab a.b. b..c b.cd c.cd ddde')]
LIMB_BACK = [grid('abbc b..c b.cd ..cd .cdc dc.b bb.c b.cd b..d .c.d cccd ddde'),
             grid('abbc ab.d b..d b.cd c.dc .dcb cb.c b..d b.cd ..cd c.cd ddde')]
LIMB_INNER = [grid('cccd .ccd .cdd .c.d ccdd dc.d ..cd .ccd .c.d .cdd ccdd ddee')]
LEG_FRONT = [grid('cccd b..c ab.c ab.d b.cd .cdc dbbc abb. b..c b.cd .cdc ddde'),
             grid('cccd ab.c a..d ab.d b..d ccd. cbbd abb. ab.c b..d c.dd ddde')]
LEG_OUTER = [grid('bccc ab.. a..c a..c b.cd bcd. cbbb a.bc b..c bc.d .dcd ddde'),
             grid('bccd aab. ab.c a..c b..d .cdc dcbb ab.. a..c b.cd c.cd ddde')]
LEG_BACK = [grid('cccd b.cd b..d b..d ..cd cddc b.cd b..d .c.d ..cd cdcd ddde'),
            grid('cccd b..d b.cd ..cd c.dd .dcb b..c b.cd b..d c.cd .dcd ddde')]
LEG_INNER = [grid('dddd .cdd .cdd .c.d ccdd cddd .cdd .c.d .cdd ccdd cddd ddde')]
# Bare skin: softer, with knuckles at the end of an arm.
SKIN_LIMB = [grid('abbc b..c b..c b..d b.cd c.cc b..c b..c b.cd ..cd bcbc dcdd'), grid('abbc ab.c b..d b..d ..cd cc.c b..d b..c b.cd b.cd cbcb dcdd')]
SKIN_BODY = [grid('ddeeeedd aab.bbcd ab..b.cd ab.cb.cd .ccd.cdd b..c..cd b..c.ccd .b.c..cd b..c.ccd ..cc.ccd c.cdcccd dcddddde')]
# A plate suit: lames with a hard shine down the left.
PLATE_BODY = [grid('cccccccd bAab.cdd bAa..cde baa..cde eddddddf bAab.cdd bAa..cde eddddddf bAab.cdd baa..cde bab.ccde deeeeeef')]
PLATE_SIDE = [grid('cccd aAcd aAce bacd eddf aAcd bace eddf aAcd bace bcde deef')]
PLATE_LIMB = [grid('aAbd aAbd bace eddf bAbd bace eddf aAbd aAbd bAce bace deef'), grid('aAbd bAbe eddf aAbd aAbe bace eddf bAbd bAbe bace bcde deef')]


def _pick(options, seed, salt):
    return options[int(noise(seed, salt, 91) * len(options)) % len(options)]


def _sheet(options, seed, salt, x, y, w, h):
    art = _pick(options, seed, salt)
    return art[min(y * len(art) // h, len(art) - 1)][min(x * len(art[0]) // w, len(art[0]) - 1)]


def cloth(part, side, seed, x, y, w, h, s):
    if part in ('body', 'waist'):
        art = BODY_FRONT if side == 'f' else BODY_BACK if side == 'b' else BODY_SIDE
    elif part in ('leg', 'foot'):
        art = {'f': LEG_FRONT, 'r': LEG_OUTER, 'b': LEG_BACK, 'l': LEG_INNER}[side]
    else:
        art = {'f': LIMB_FRONT, 'r': LIMB_OUTER, 'b': LIMB_BACK, 'l': LIMB_INNER}[side]
    return _sheet(art, seed, hash_side(part, side), x, y, w, h)


def hash_side(part, side):
    return zlib.crc32((part + side).encode()) & 0xFFF


def coat(part, side, seed, x, y, w, h, s):
    """Heavy cloth: long folds that widen to the hem and few creases."""
    base = cloth(part, side, seed, x, y, w, h, s) * 0.55
    phase = noise(seed, 3) * 6.28
    fold = math.sin((s + 0.7 * math.sin(y * 0.55 + phase)) * 1.7 + phase)
    depth = 0.25 + 0.75 * y / max(1, h - 1)
    return base + (0.9 if fold > 0.72 else -0.6 if fold < -0.78 else 0.0) * depth


def leather(part, side, seed, x, y, w, h, s):
    base = cloth(part, side, seed, x, y, w, h, s) * 0.6
    if x == 0 or y == 0:
        base -= 0.5
    n = noise(seed + 5, s, y)
    return base - (1.0 if n > 0.93 else 0) + (0.5 if n < 0.08 else 0)


def metal(part, side, seed, x, y, w, h, s):
    art = PLATE_BODY if w == 8 else PLATE_SIDE if part in ('body', 'waist') else PLATE_LIMB
    n = noise(seed + 9, s, y)
    return _sheet(art, seed, hash_side(part, 'plate'), x, y, w, h) + (0.5 if n < 0.06 else -0.5 if n > 0.95 else 0)


def fur(part, side, seed, x, y, w, h, s):
    """Strokes that lie down and overlap, each column a little out of step with the next."""
    o = int(noise(seed + 21, s) * 5)
    k = (y + o + (s % 2) * 2) % 5
    form = -0.35 if x < w / 3 else 0.45 if x >= w - 1 else 0
    return (-1.0, -0.4, 0.1, 0.5, 1.1)[k] + form + (0.6 if y == h - 1 else 0)


def bone(part, side, seed, x, y, w, h, s):
    """Smooth and pale with a pit here and there, and one crack to a part that wanders down a few rows."""
    form = -0.6 if x == 0 or y == 0 else 0.7 if x == w - 1 else 0.0
    where = seed + hash_side(part, 'crack')
    column, first = int(noise(where, 1) * (2 * w + 6)), 1 + int(noise(where, 2) * 4)
    step = y - first
    if 0 <= step < 6:
        line = column + (0, 0, 1, 1, 2, 1)[step]
        if s == line:
            return form + 1.4
        if s == line - 1:
            return form - 0.5
    return form + (0.8 if noise(seed + 33, s, y) < 0.06 else 0) + (0.6 if y == h - 1 else 0)


def wood(part, side, seed, x, y, w, h, s):
    grain = noise(seed + 41, s)
    wave = 1 if noise(seed + 43, s, y // 3) > 0.7 else 0
    base = -0.6 if grain < 0.3 else 0.8 if grain > 0.72 else 0.1
    knot = (int(noise(seed + 47, 2) * 20), 3 + int(noise(seed + 47, 3) * 6))
    far = abs(s - knot[0]) + abs(y - knot[1])
    return (1.6 if far == 0 else 0.9 if far == 1 else base + wave * 0.5) + (0.5 if y == h - 1 else 0)


def stone(part, side, seed, x, y, w, h, s):
    """Faces two and three pixels across, each lit on its upper left, with a crack or two between them."""
    row = y // 3
    shift = int(noise(seed + 51, row) * 3)
    cell = (s + shift) // 3
    tone = (noise(seed + 53, cell, row) - 0.5) * 1.6
    ix, iy = (s + shift) % 3, y % 3
    edge = -0.5 if iy == 0 and ix < 2 else 0.6 if iy == 2 or ix == 2 else 0
    return tone + edge + (1.0 if noise(seed + 57, cell, row) > 0.8 and ix == iy else 0)


def paper(part, side, seed, x, y, w, h, s):
    line = 0.6 if y % 3 == 2 and noise(seed + 61, s, y) > 0.25 else 0.0
    form = -0.4 if x == 0 or y == 0 else 0.6 if x == w - 1 or y == h - 1 else 0
    fold = -0.5 if x + y == w + 1 else 0
    return line + form + fold


def wet(part, side, seed, x, y, w, h, s):
    """Runs: every column a drip of its own length, shining on its left and dark at its foot."""
    length = 3 + int(noise(seed + 71, s) * (h - 2))
    form = -0.4 if x <= w // 4 else 0.5 if x == w - 1 else 0
    if y == length:
        return 1.3 + form
    if y == length - 1:
        return -0.9 + form
    n = noise(seed + 73, s, y)
    return form + (-1.4 if n > 0.955 else 0) + (0.4 if y > length else 0)


def leaf(part, side, seed, x, y, w, h, s):
    cx, cy = (s + (y // 2) % 2) // 2, y // 2
    tone = (noise(seed + 81, cx, cy) - 0.5) * 1.8
    corner = (s + (y // 2) % 2) % 2 + y % 2
    return tone + (-0.6 if corner == 0 else 0.7 if corner == 2 else 0)


def glow(part, side, seed, x, y, w, h, s):
    """Brightest in the middle, falling off toward the edges and the foot, with a few motes in it."""
    far = max(abs(x - (w - 1) / 2) / (w / 2), abs(y - h * 0.4) / (h * 0.6))
    n = noise(seed + 91, s, y)
    return 1.5 * far - 0.7 + (-0.7 if n > 0.94 else 0.4 if n < 0.08 else 0)


def fire(part, side, seed, x, y, w, h, s):
    """Tongues: pale at the foot of each, darker toward its tip and dark between two of them."""
    tongue = 2 + int(noise(seed + 101, s // 2) * 5) + (s % 2)
    k = (y + int(noise(seed + 103, s // 2) * 7)) % (tongue + 3)
    if k == 0:
        return 1.4
    return 1.0 - 2.4 * k / (tongue + 3) + (0.4 if s % 2 else 0)


def dark(part, side, seed, x, y, w, h, s):
    n = noise(seed + 95, s, y)
    return cloth(part, side, seed, x, y, w, h, s) * 0.7 + (-1.4 if n > 0.975 else 0)


def skin(part, side, seed, x, y, w, h, s):
    if part in ('body', 'waist'):
        return _sheet(SKIN_BODY if side == 'f' else BODY_BACK if side == 'b' else BODY_SIDE, seed, hash_side(part, side), x, y, w, h) * (0.9 if side == 'f' else 0.6)
    return _sheet(SKIN_LIMB, seed, hash_side(part, side), x, y, w, h)


LIGHT = {'skin': skin, 'cloth': cloth, 'coat': coat, 'leather': leather, 'metal': metal, 'fur': fur, 'bone': bone, 'wood': wood, 'stone': stone,
         'paper': paper, 'wet': wet, 'leaf': leaf, 'glow': glow, 'fire': fire, 'dark': dark}
# How far each face of a box sits from the light. Backs are only a little darker: the game puts its own light on top.
SIDE = {'t': -0.6, 'r': 0.0, 'f': 0.0, 'l': 0.4, 'b': 0.4, 'u': 1.4}


def material(ramp, tones):
    if ramp in MATERIAL_OF:
        return MATERIAL_OF[ramp]
    for name, kind in MATERIAL_OF.items():
        if len(name) > 3 and name in ramp:
            return kind
    return 'cloth'


# Heads

HEAD_FRONT = grid('bbbbbbcc bb....cc b......c b......c b.....cd ......cd c....ccd dcccccde')
HEAD_SIDE = grid('bbbbbb.c bbb....c .b.....c .......c ......cc .....ccd c...ccdd dddcddde')
HEAD_BACK = grid('bbbbbb.c bab....c .bb...cc ......cc .....ccd c..cc.cd .dddddcd dccccdde')
HEAD_TOP = grid('abbbbbbc bb....cc b..a...c b.a....c b......c b.....cc b....ccd cccccddd')
EAR = {(3, 3): -1.0, (4, 3): -0.5, (3, 4): -0.5, (4, 4): 1.0, (3, 5): 0.5, (4, 5): 1.0}

# People. h lit skin, s and d shaded skin, w the white of an eye, p its pupil, b a brow, m a mouth, r and R hair on the face,
# q stubble, k cloth or glass over the skin, t teeth. A dot leaves the skin as it is.
PEOPLE = {
    'clerk': '........ .bb..bb. .d....d. .wp..pw. .ss..ss. ..hnns.. ..mmmm.. ...ss...',
    'moustache': '........ .bb..bb. .s....s. .wp..pw. ..hnnh.. .rrnsrr. .rRmmRr. ...hh...',
    'beard': '........ .bb..bb. .s....s. .wp..pw. r.hnnh.r rr.ss.rr rRmmmmRr RrrrrrrR',
    'old': '..ssss.. b......b .bb..bb. .wp..pw. s.d..d.s ..hnns.. .smmmms. ..s..s..',
    'young': '........ ........ .bb..bb. .wp..pw. ..hhhh.. ...ns... ..mmmm.. ........',
    'scar': '......d. .bb..bd. .s....hd .wp..pw. ..hnnh.d ...ns... .mmmmm.. ..ss....',
    'goatee': '........ .bb..bb. .s....s. .pw..wp. ..hnnh.. ...ns... ..mmmm.. ..rRRr..',
    'wide': '.b....b. ........ .ww..ww. .wp..pw. .s.hh.s. ...ns... ...mm... ........',
    'squint': '........ .bb..bb. .dd..dd. .pp..pp. .shnnhs. ...ss... .mmmmmm. ..ssss..',
    'patch': 'k....... .kb..bb. .kkk..s. .kkkkpw. .kkhnh.k ...nss.. ..mmmm.. ...ss...',
    'grin': '........ .bb..bb. ........ .wp..pw. s..nn..s sm.ss.ms .mttttm. ..mmmm..',
    'stubble': '........ .bb..bb. .s....s. .wp..pw. ..hnnh.. .q.ss.q. .qmmmmq. .qqqqqq.',
    'sad': '........ ..b..b.. .b....b. .wp..pw. .d....d. ..hnns.. ..mmmm.. .m....m.',
    'glasses': '........ .bb..bb. kkkkkkkk kwpkkpwk kkkhhkkk ...ns... ..mmmm.. ........',
    'chops': '........ .bb..bb. r.s..s.r rwp..pwr rr.nn.rr rrr..rrr .r.mm.r. ........',
    'worn': '.ss.sss. .bb..bb. .d....d. .wp..pw. dd.hh.dd s..ns..s ..mmmm.. .s.dd.s.',
}
# People with big eyes. o is a hole.
STARES = {
    'hollow': '........ .bb..bb. .s....s. .oo..oo. .ow..wo. .shnns.. ..mmmm.. ...ss...',
    'startled': '........ b.b..b.b ........ .ww..ww. .wp..pw. .shnnhs. ...mm... ...ss...',
    'goggles': '........ .ss..ss. kkkkkkkk kookkook kowkkwok kkk..kkk ..mmmm.. ...ss...',
    'sleepless': '........ .bb..bb. .dd..dd. .wp..pw. .dd..dd. s.hnns.s ..mmmm.. ..s..s..',
    'tearful': '..s..s.. ..b..b.. .b....b. .op..po. .ow..wo. .hhnnhh. ...mm... ..m..m..',
}
# Everything else. k is a socket, e the eye itself, d and s folds of the hide, t teeth, h a lit ridge.
CREATURES = {
    'hollow': '..s..s.. .dd..dd. dkkddkkd dkekkekd .dkddkd. ..dssd.. .kd.dkd. ..kkkk..',
    'teeth': '.s....s. hd....dh .kk..kk. .ke..ek. .hd..dh. kkkkkkkk ktktktkt .kkkkkk.',
    'slits': '..d..d.. hd.hh.dh kkd..dkk .ek..ke. ..hddh.. ..d..d.. .kkkkkk. ks....sk',
    'wide': 'hh.hh.hh kkk..kkk kek..kek kkk..kkk .d....d. ...dd... ..kkkk.. ..tkkt..',
    'sunken': '.hhhhhh. .dddddd. dkkkkkkd dkekkekd ddkddkdd .s.dd.s. .d.kk.d. ..dkkd..',
    'grim': '..hhhh.. hdd..ddh .kkd.kkd .ekd.ekd .d..d..d ..h..h.. dkkkkkkd .tdttdt.',
}
GLOWS = {
    'lamps': '........ .dkkkkd. .kkddkk. .ee..ee. .kd..dk. ..h..h.. ..s..s.. ..dddd..',
    'coals': '.s....s. dkk..kkd .kkd.dkk .ee..ee. ..kd.dk. ...dd... .kkkkkk. ..dssd..',
    'stare': '..h..h.. .kkkkkk. .kkkkkk. .eekkee. .kkkkkk. ..dkkd.. ...ss... ..d..d..',
}
HAIR = ['2A2220', '3E2A1E', '5C3E26', '7A5430', '8C8478', 'C4BEB4', '7C3A20', 'A08458', '1E1E26', '4A4440']
IRIS = ['3A2A1C', '2E4A6A', '3C5A38', '4A4A52', '241C18', '5A4020']


def is_person(tones):
    r, g, b = tones[len(tones) // 2][:3]
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return 0.015 <= h <= 0.13 and 0.05 <= s <= 0.62 and v >= 0.42


def bright(rgb):
    r, g, b = (c / 255 for c in rgb[:3])
    return 0.3 * r + 0.59 * g + 0.11 * b > 0.58 or max(r, g, b) > 0.9 and max(r, g, b) - min(r, g, b) > 0.45


class Render:
    """Draws one suit again. suit is a tools/armor.py Suit that has been painted."""

    def __init__(self, suit, name):
        self.suit, self.name, self.seed = suit, name, seed_of(name)
        self.ramps = {key: Ramp(tones) for key, tones in suit.ramps.items()}
        self.kinds = {key: material(key, tones) for key, tones in suit.ramps.items()}
        # A ramp whose tones lie far apart is lit in smaller steps, so every creature is shaded about as strongly as the next.
        self.gain = {key: ramp.gain() for key, ramp in self.ramps.items()}
        # Pixels of the plain coat the finishing touches have taken over: (sheet, row, column).
        self.taken = set()
        suit.locks = {}

    def plain(self, part, face, x, y):
        w, h = part.size(face)
        if not (0 <= x < w and 0 <= y < h):
            return None
        where = part._where(face, x, y)
        return None if (id(part.sheet), where) in self.taken else part.sheet.plain.get(where)

    def lay(self, part, face, x, y, rgb):
        r, c = part._where(face, x, y)
        part.sheet.px[r, c] = tuple(int(v) for v in rgb[:3]) + (255,)
        self.taken.add((id(part.sheet), (r, c)))

    def run(self):
        s = self.suit
        where = lambda x, y: s.head._where('f', x, y)  # noqa: E731
        s.drawn_face = {(x, y) for x in range(8) for y in range(2, 8) if s.head.sheet.px[where(x, y)][3] and where(x, y) not in s.head.sheet.plain}
        self.stock = self.stock_face()
        self.ends()
        for part in (s.body, s.arm, s.foot, s.waist, s.leg):
            self.limb(part)
        self.headwork(s.head, True)
        self.headwork(s.hat, False)
        if self.stock:
            self.face()
        self.hair()
        return s

    # The body

    def limb(self, part):
        for face in 'rflbtu':
            w, h = part.size(face)
            for y in range(h):
                for x in range(w):
                    where = part._where(face, x, y)
                    if (id(part.sheet), where) in self.taken or not part.sheet.px[where][3]:
                        continue
                    coat_of = part.sheet.plain.get(where)
                    if coat_of:
                        ramp, mid = coat_of
                        light = self.tone(part, face, ramp, x, y, w, h) + self.shadow(part, face, x, y)
                        part.sheet.px[where] = self.ramps[ramp].at(mid + (SIDE[face] + light) * self.gain[ramp]) + (255,)
                    else:
                        self.drawn(part, face, x, y, w, h, where)

    def tone(self, part, face, ramp, x, y, w, h):
        kind = self.kinds[ramp]
        if face in 'tu':
            return (-0.5 if x == 0 or y == 0 else 0.5 if x == w - 1 or y == h - 1 else 0) + (0.4 if noise(self.seed + 3, x, y) > 0.8 else 0)
        return LIGHT[kind](part.name, face, self.seed, x, y, w, h, part.strip[face] + x)

    def shadow(self, part, face, x, y):
        """What lies over the coat throws a shadow on it: most under a strap or a collar, a little to the right of one."""
        out = 0.0
        here = part._where(face, x, y)
        for dx, dy, amount in ((0, -1, 0.9), (-1, 0, 0.4)):
            if part.solid(face, x + dx, y + dy):
                there = part._where(face, x + dx, y + dy)
                if there not in part.sheet.plain and part.sheet.ink.get(there, (None,))[0] != part.sheet.plain[here][0]:
                    out = max(out, amount)
        return out

    def drawn(self, part, face, x, y, w, h, where):
        """A pixel somebody placed keeps its colour and takes the light of the part it lies on."""
        ramp, tone = part.sheet.ink.get(where, (None, None))
        if ramp is None or self.kinds.get(ramp) == 'glow':
            return
        round_ = -0.5 if x == 0 else 0.5 if x == w - 1 else 0.0
        grain = noise(self.seed + 17, part.strip.get(face, 0) + x, y)
        speck = 0.5 if grain < 0.1 else -0.5 if grain > 0.93 else 0.0
        part.sheet.px[where] = self.ramps[ramp].at(tone + (round_ + speck + SIDE[face] * 0.5) * self.gain[ramp]) + (255,)

    # Hands, claws, boots and toes

    def ends(self):
        s = self.suit
        body = s.skin_ramp = 'skin' if 'skin' in s.ramps else None
        person = body and is_person(s.ramps['skin'])
        covered = lambda part, rows: all(self.plain(part, f, x, y) for f in 'rflb' for x in range(part.size(f)[0]) for y in rows)
        kind = lambda part: self.kinds[self.plain(part, 'f', 1, part.h - 1)[0]]
        if covered(s.arm, (9, 10, 11)):
            k = kind(s.arm)
            if person and k in ('cloth', 'coat', 'leather', 'dark', 'paper'):
                self.hand(self.ramps['skin'], len(s.ramps['skin']))
            elif k in ('fur', 'skin', 'wet', 'leaf', 'dark'):
                self.claws(s.arm)
        # The boot sheet lies over the leg sheet, so what is seen of a leg is the outer of the two.
        leg = s.foot if s.foot.solid('f', 1, 11) else s.leg
        if covered(leg, (8, 9, 10, 11)):
            k = kind(leg)
            if k in ('cloth', 'coat', 'leather', 'dark', 'paper'):
                self.boots(leg)
            elif k in ('fur', 'skin', 'wet', 'leaf'):
                self.claws(leg)

    def hand(self, ramp, count):
        arm = self.suit.arm
        cuff, mid = self.plain(arm, 'f', 1, 9)
        for face in 'rflb':
            side = SIDE[face] * 0.7
            for x in range(4):
                self.lay(arm, face, x, 9, self.ramps[cuff].at(mid + side + (-1.0 if x < 2 else -0.5 if x == 2 else 0.5)))
                round_ = -0.5 if x == 0 else 0.5 if x == 3 else 0
                self.lay(arm, face, x, 10, ramp.at(count // 2 - 0.5 + side + round_))
                self.lay(arm, face, x, 11, ramp.at(count // 2 + 0.5 + side + round_ + (0.5 if x % 2 else 0)))
        for y in range(4):
            for x in range(4):
                self.lay(arm, 'u', x, y, ramp.at(count // 2 + 1.5))

    def claws(self, part):
        """Two or three pale points at the foot of the front, dark between them."""
        ramp, mid = self.plain(part, 'f', 1, 11)
        pale = Ramp(['F0E6CE', 'C8B896', '8C7A5C'])
        for face, spots in (('f', (0, 2)), ('r', (1, 3)), ('l', (1, 3)), ('b', ())):
            for x in range(4):
                self.lay(part, face, x, 11, pale.at(0.5 + SIDE[face]) if x in spots else self.ramps[ramp].at(mid + 1.5 + SIDE[face]))

    def boots(self, leg):
        """Three rows of boot: a lit cuff, the upper and a sole."""
        tones = self.suit.ramps[self.plain(leg, 'f', 1, 11)[0]]
        dark_leg = sum(tones[len(tones) // 2][:3]) < 200
        options = ['58483C', '4E4038', '665648', '4A4C54', '5A4240'] if dark_leg else ['3A302A', '483A2E', '2E2C32', '4A3230', '38342C']
        base = options[int(noise(self.seed, 77) * len(options)) % len(options)]
        ramp = box_ramp(base)
        for face in 'rflb':
            side = SIDE[face] * 0.8
            for x in range(4):
                round_ = -0.5 if x == 0 else 0.5 if x == 3 else 0
                self.lay(leg, face, x, 9, ramp.at(1.0 + side + round_))
                self.lay(leg, face, x, 10, ramp.at((2.0 if face != 'f' or x in (0, 3) else 0.5 if x == 1 else 2.5) + side + round_))
                self.lay(leg, face, x, 11, ramp.at(5.0 + side * 0.5))
        for y in range(4):
            for x in range(4):
                self.lay(leg, 'u', x, y, ramp.at(5.0))

    # The head

    def headwork(self, part, bare):
        for face in 'rflbtu':
            art = HEAD_FRONT if face == 'f' else HEAD_TOP if face in 'tu' else HEAD_BACK if face == 'b' else HEAD_SIDE
            for y in range(8):
                for x in range(8):
                    where = part._where(face, x, y)
                    if (id(part.sheet), where) in self.taken or not part.sheet.px[where][3]:
                        continue
                    coat_of = part.sheet.plain.get(where)
                    if not coat_of:
                        if bare and face != 'f' or not bare:
                            self.drawn(part, face, x, y, 8, 8, where)
                        continue
                    ramp, mid = coat_of
                    kind = self.kinds[ramp]
                    light = art[y][x]
                    if kind in ('fur', 'bone', 'wood', 'stone', 'paper', 'wet', 'leaf', 'metal') and face not in 'tu':
                        light = light * 0.5 + self.on_head(kind, face, x, y) * (0.45 if face == 'f' else 0.8)
                    elif kind in ('cloth', 'coat', 'leather', 'dark') and face != 'f':
                        light += (0.5 if noise(self.seed + 7, x // 2 + 9 * 'rflbtu'.index(face), y // 3) > 0.7 else 0)
                    if bare and kind == 'skin' and face in 'rl' and (x if face == 'r' else 7 - x, y) in EAR:
                        light = EAR[(x if face == 'r' else 7 - x, y)]
                    if y < 7 and face not in 'tu':
                        light += self.shadow(part, face, x, y) * 0.7
                    part.sheet.px[where] = self.ramps[ramp].at(mid + (SIDE[face] * 0.7 + light) * self.gain[ramp]) + (255,)

    def on_head(self, kind, face, x, y):
        if kind == 'metal':
            return (-0.6, -1.4, -0.6, 0.0, 0.0, 0.4, 0.9, 1.1)[x] + (1.0 if y in (2, 7) else 0)
        return LIGHT[kind]('head', face, self.seed, x, y, 8, 8, 'rflb'.index(face) * 8 + x)

    def stock_face(self):
        """The eyes and mouth of a stock face, two bars or two squares of one colour and a line, or None when somebody drew a face by
        hand. A cap or a fringe painted over the brow does not count."""
        head, ink = self.suit.head, {}
        for y in range(3, 8):
            for x in range(8):
                where = head._where('f', x, y)
                if head.sheet.px[where][3] and where not in head.sheet.plain:
                    ink[(x, y)] = tuple(int(v) for v in head.sheet.px[where][:3])
        bars = {(x, 3) for x in (1, 2, 5, 6)}
        squares = bars | {(x, 4) for x in (1, 2, 5, 6)}
        eyes = squares if squares <= set(ink) else bars
        if not eyes <= set(ink) or len({ink[e] for e in eyes}) != 1:
            return None
        mouth = set(ink) - eyes
        if len({y for _, y in mouth}) > 1 or any(not 2 <= x <= 5 or y < 5 for x, y in mouth):
            return None
        base = head.sheet.plain.get(head._where('f', 3, 3))
        if not base:
            return None
        for x, y in ink:
            head.sheet.plain[head._where('f', x, y)] = base
        return {'eye': ink[(1, 3)], 'ramp': base[0], 'mid': base[1], 'wide': eyes == squares}

    def face(self):
        head, ramp, mid = self.suit.head, self.ramps[self.stock['ramp']], self.stock['mid']
        tones = self.suit.ramps[self.stock['ramp']]
        eye, person = self.stock['eye'], is_person(tones)
        shining = bright(eye) and not bright(tones[len(tones) // 2])
        book = GLOWS if shining else (STARES if self.stock['wide'] else PEOPLE) if person else CREATURES
        # The choice goes round the book by the whole roster, so neighbours on a list do not share a face.
        names = sorted(book)
        art = book[names[seed_of(self.name, 'face') % len(names)]].split()
        hair = self.hair_ramp()
        iris = _hex(IRIS[int(noise(self.seed, 5) * len(IRIS)) % len(IRIS)]) if person else eye
        cover = Ramp(['5A5A62', '33333A', '1C1C22'])
        socket = ramp.at(len(tones) - 1 + 1.0)
        paint = {'h': ramp.at(mid - 1.0), 'n': ramp.at(mid - 0.5), 's': ramp.at(mid + 1.0), 'd': ramp.at(mid + 1.5), 'm': ramp.at(mid + 2.5),
                 'w': (236, 232, 222), 'p': iris, 'b': hair.at(3.0), 'r': hair.at(2.0), 'R': hair.at(3.0), 't': (232, 224, 200),
                 'k': cover.at(1.0) if person else socket, 'o': socket, 'e': eye,
                 'q': tuple((np.array(ramp.at(mid + 0.5)) * 0.72 + np.array(hair.at(3.0)) * 0.28).astype(int))}
        if not person and not shining:
            # A dark eye in a dark socket is a hole. It gets a point of light in the colour of the creature.
            paint['e'] = ramp.at(-1.0) if not bright(eye) else eye
        for y, row in enumerate(art):
            for x, ch in enumerate(row):
                if ch != '.' and self.plain(head, 'f', x, y):
                    self.lay(head, 'f', x, y, paint[ch])
                    if ch in 'rRb' and y != 7 or ch == 'k' and person:
                        self.suit.locks[('f', x, y)] = paint[ch]

    def hair_ramp(self):
        return box_ramp(HAIR[seed_of(self.name, 'hair') % len(HAIR)])

    def hair(self):
        """Hair for a person whose head was left bare: round the sides and the back, over the top unless they have lost it."""
        s = self.suit
        if 'skin' not in s.ramps or not is_person(s.ramps['skin']) or not self.stock:
            return
        ramp = self.hair_ramp()
        style = ('short', 'short', 'long', 'thin', 'cropped', 'long')[seed_of(self.name, 'cut') % 6]
        deep = {'short': 3, 'long': 7, 'thin': 5, 'cropped': 2}[style]
        top = {'short': 0, 'long': 0, 'thin': 2, 'cropped': 0}[style]
        for face in 'rlb':
            for y in range(top, 8):
                for x in range(8):
                    back = x if face == 'r' else 7 - x if face == 'l' else 0
                    low = deep + (2 if face == 'b' or back < 3 else 0) + (1 if face != 'b' and back == 6 and style != 'cropped' else 0)
                    low -= 1 if noise(self.seed + 23, x + 8 * 'rlb'.index(face)) > 0.6 else 0
                    if y > low or face != 'b' and (back, y) in EAR and style != 'long' or face != 'b' and back == 7 and y > 2:
                        continue
                    self.strand(face, x, y, ramp)
        if style != 'thin':
            for y in range(8):
                for x in range(8):
                    self.strand('t', x, y, ramp)
            for x in range(8):
                if style != 'cropped' or x in (0, 7):
                    self.strand('f', x, 0, ramp)
            for x in (0, 7):
                self.strand('f', x, 1, ramp)

    def strand(self, face, x, y, ramp):
        head = self.suit.head
        base = self.plain(head, face, x, y)
        if base and base[0] == 'skin':
            # Hair hangs in locks: a column keeps its tone and darkens where one lock ends over the next.
            lock = 8 * 'rlbtf'.index(face) + x
            tone = (1.2, 2.2, 1.7, 2.8)[int(noise(self.seed + 29, lock) * 4) % 4]
            end = (y + int(noise(self.seed + 31, lock // 2) * 5)) % 5
            rgb = ramp.at(tone + (1.0 if end == 4 else -0.5 if end == 0 else 0) + (0.4 if face == 'b' else 0))
            self.lay(head, face, x, y, rgb)
            self.suit.locks[(face, x, y)] = rgb


# The boxes of head models and shells

class Baker:
    """A sheet of small pictures, one for each side of every box, laid out shelf by shelf."""

    def __init__(self, width, first_row=0):
        self.width, self.first_row = width, first_row
        self.patches, self.x, self.y, self.shelf = [], 0, first_row, 0

    def room(self, w, h):
        if self.x + w > self.width:
            self.x, self.y, self.shelf = 0, self.y + self.shelf, 0
        spot = (self.x, self.y)
        self.x += w
        self.shelf = max(self.shelf, h)
        return spot

    def add(self, picture):
        h, w = picture.shape[:2]
        x, y = self.room(w, h)
        self.patches.append((x, y, picture))
        return x, y, w, h

    def height(self):
        return self.y + self.shelf


FACE_LIGHT = {'up': -0.8, 'north': 0.0, 'south': 0.25, 'east': 0.15, 'west': 0.35, 'down': 1.2}


def bake(tone, w, h, side, seed, glowing):
    """The picture of one side of a box: a lit edge along the top and left, a dark one along the bottom and right and a little grain."""
    import armor
    w, h = max(1, min(32, math.ceil(w - 0.25))), max(1, min(32, math.ceil(h - 0.25)))
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., 3] = 255
    if glowing:
        ramp = Ramp(armor.make_ramp(tone, 3))
        for y in range(h):
            for x in range(w):
                edge = min(x, y, w - 1 - x, h - 1 - y)
                out[y, x, :3] = ramp.at(1.0 if edge == 0 and min(w, h) > 2 else 0.5 if edge <= 1 and min(w, h) > 4 else 0.0) if min(w, h) > 2 else tone
        return out
    ramp = box_ramp(tone)
    for y in range(h):
        for x in range(w):
            t = 2.0 + FACE_LIGHT[side]
            if h > 1:
                t += -0.7 if y == 0 else 0.7 if y == h - 1 else 0
            if w > 2:
                t += -0.4 if x == 0 else 0.4 if x == w - 1 else 0
            if w > 2 and h > 2:
                n = noise(seed + 7, x, y)
                t += 0.45 if n < 0.09 else -0.4 if n > 0.95 else 0
            if h > 3 and w > 5 and 0 < y < h - 1 and noise(seed + 11, x) > 0.72:
                t += 0.4  # a dent or a fold that runs down the side
            out[y, x, :3] = ramp.at(t)
    return out


def box_ramp(tone):
    """Five close tones round one colour. They keep its hue: the painter's own ramps turn near blacks purple in the light."""
    lab = _lab(_hex(tone))
    step = 0.05 + 0.03 * lab[0]
    tones = []
    for k in range(-2, 3):
        light = max(0.05, min(0.985, lab[0] - k * step))
        tones.append(_rgb(np.array([light, lab[1] * (1 + 0.04 * k), lab[2] * (1 + 0.04 * k) - 0.004 * k])))
    return Ramp(tones)


SIZES = {'north': (0, 1), 'south': (0, 1), 'east': (2, 1), 'west': (2, 1), 'up': (0, 2), 'down': (0, 2)}


def bake_kit(kit, name, width=64, first_row=0):
    """A picture for every side of every box of a kit. Returns the pictures by (box, side), where each lies and the height they need."""
    baker, where, pictures = Baker(width, first_row), {}, {}
    order = []
    for i, (lo, hi, tone, glowing, _) in enumerate(kit.boxes):
        size = [hi[k] - lo[k] for k in range(3)]
        for side, (a, b) in SIZES.items():
            picture = bake(tone, size[a], size[b], side, seed_of(name, i), glowing)
            pictures[(i, side)] = picture
            order.append((i, side))
    # Tall ones first, so the shelves fill up.
    for key in sorted(order, key=lambda k: (-pictures[k].shape[0], -pictures[k].shape[1], k)):
        where[key] = baker.add(pictures[key])
    height = 16
    while height < baker.height():
        height *= 2
    return pictures, where, baker, height


def lay_out(sheet, baker):
    for x, y, picture in baker.patches:
        sheet.paste(Image.fromarray(picture, 'RGBA'), (x, y))
    return sheet
