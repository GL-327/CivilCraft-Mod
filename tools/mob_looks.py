"""Paints the looks of the custom mobs: worn skins, head models, wolf bodies and the shells that ride on a mob.

A vanilla client draws a custom mob from a resource pack and data components alone, so a look is built from four pieces (see
com.civilcraft.mobs.look.MobLook for what the client really draws):

  suit    two 64x32 sheets worn as armour by zombie, skeleton and piglin bodies, painted with the armour painter (tools/armor.py)
  head    a head model in place of the suit's helmet, boxes in head space: x to the wearer's left, y up, z forward, origin at the
          middle of the head, the head itself 8 wide
  wolf    a wolf body sheet, painted on the wolf's own box layout
  cat     a cat's whole skin and the cat variant that names it, painted on the cat's own box layout
  shell   one model riding on the mob: x to the mob's left, y up from its feet, z forward, origin at the middle of its floor,
          one unit is one pixel of the mob (a sixteenth of a block). The model may reach 24 pixels to each side and from -16 up to 32
          above the lift, a number of pixels the shell is raised by (the same in blocks goes in Looks.java as raised())

Families are in tools/mob_looks_<family>.py; each look is one decorated function.

    python tools/mob_looks.py                  writes every look into src/main/resources/assets/civilcraft
    python tools/mob_looks.py --only NAME      limits to names that contain NAME
    python tools/mob_looks.py --preview DIR    also draws each look on a stand-in body and contact sheets mob_looks_NN.png into DIR
    python tools/mob_looks.py --check          reports looks that share a picture
"""

import argparse
import glob
import importlib
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import armor  # noqa: E402
import mob_render  # noqa: E402
import mob_skins  # noqa: E402
import mob_builds  # noqa: E402

ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'civilcraft')
SUITS, WOLVES, CATS, SHELLS = {}, {}, {}, {}
# Heads with something that is meant to hang in the air over them.
FLOATS = {'almost_gap', 'almost_glimmer', 'hourkeeper'}
HEAD_UNIT = 1.6  # model units per pixel of the head: a head item is drawn at 0.625 of a block per 16 units


def humanoid(name):
    """Registers a suit. The function gets a MobSuit: the armour painter's Suit with a head kit, s.kit."""
    def wrap(paint):
        if name in SUITS:
            raise ValueError('two suits named ' + name)
        SUITS[name] = paint
        return paint
    return wrap


def wolf(name):
    def wrap(paint):
        WOLVES[name] = paint
        return paint
    return wrap


def cat(name):
    def wrap(paint):
        CATS[name] = paint
        return paint
    return wrap


def shell(name, base='biped', lift=0, zoom=1):
    """Registers a shell. base picks the stand-in body for the preview. The function gets a Kit."""
    def wrap(paint):
        SHELLS[name] = (paint, base, lift, zoom)
        return paint
    return wrap


def colour(value):
    return armor.rgb(value)


class Kit:
    """Boxes of flat colour. A box is x0, y0, z0, x1, y1, z1 in pixels; rot=('z', 20) turns it about its own middle."""

    def __init__(self, head, lift=0):
        self.head = head
        self.lift = lift
        self.boxes = []
        # For a kit made out of another one: which of its boxes each of these was.
        self.names = None

    def used(self):
        return bool(self.boxes)

    def box(self, x0, y0, z0, x1, y1, z1, tone, glow=False, rot=None):
        lo = (min(x0, x1), min(y0, y1), min(z0, z1))
        hi = (max(x0, x1), max(y0, y1), max(z0, z1))
        self.boxes.append((lo, hi, colour(tone), glow, rot))
        return self

    def at(self, cx, cy, cz, sx, sy, sz, tone, glow=False, rot=None):
        """A box by its middle and its sizes."""
        return self.box(cx - sx / 2, cy - sy / 2, cz - sz / 2, cx + sx / 2, cy + sy / 2, cz + sz / 2, tone, glow, rot)

    def cone(self, cx, y0, y1, cz, r0, r1, tone, steps=4, glow=False):
        """A square taper, wide at y0 and narrow at y1, as stacked boxes; either end may be the wide one."""
        for i in range(steps):
            a, b = y0 + (y1 - y0) * i / steps, y0 + (y1 - y0) * (i + 1) / steps
            r = r0 + (r1 - r0) * (i + 0.5) / steps
            self.box(cx - r, min(a, b), cz - r, cx + r, max(a, b), cz + r, tone, glow)
        return self

    def spike(self, cx, cy, cz, length, width, tone, axis='y', sign=1, steps=3, glow=False):
        """A thorn from a wide base at (cx, cy, cz) to a point, along an axis, as stacked boxes."""
        for i in range(steps):
            w = width * (1 - i / steps)
            a, b = length * i / steps * sign, length * (i + 1) / steps * sign
            lo, hi = min(a, b), max(a, b)
            if axis == 'y':
                self.box(cx - w / 2, cy + lo, cz - w / 2, cx + w / 2, cy + hi, cz + w / 2, tone, glow)
            elif axis == 'z':
                self.box(cx - w / 2, cy - w / 2, cz + lo, cx + w / 2, cy + w / 2, cz + hi, tone, glow)
            else:
                self.box(cx + lo, cy - w / 2, cz - w / 2, cx + hi, cy + w / 2, cz + w / 2, tone, glow)
        return self

    def ring(self, cy, radius, height, thick, tone, segs=8, glow=False, cx=0, cz=0):
        """A ring of beams about the vertical axis."""
        length = 2 * radius * math.tan(math.pi / segs) + thick
        for i in range(segs):
            a = 2 * math.pi * i / segs
            x, z = cx + radius * math.cos(a), cz + radius * math.sin(a)
            self.at(x, cy, z, thick, height, length, tone, glow, rot=('y', -math.degrees(a)))
        return self

    def beam(self, x0, y0, x1, y1, z, thick, tone, glow=False, depth=None):
        """A straight bar from one point to another in the plane at depth z, as a turned box. The ends are padded by half the thickness so two
        beams that meet at a point have no gap."""
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) + thick
        angle = -math.degrees(math.atan2(dx, dy))
        return self.at((x0 + x1) / 2, (y0 + y1) / 2, z, thick, length, depth or thick, tone, glow, rot=('z', angle) if abs(angle) > 0.01 else None)

    def mirrored(self, x0, y0, z0, x1, y1, z1, tone, glow=False, rot=None):
        """The box and its twin across the middle (x turned over). A roll is turned over with it."""
        self.box(x0, y0, z0, x1, y1, z1, tone, glow, rot)
        flipped = None if rot is None else (rot[0], -rot[1] if rot[0] in 'zy' else rot[1])
        return self.box(-x0, y0, z0, -x1, y1, z1, tone, glow, flipped)

    def palette(self):
        tones = []
        for _, _, tone, _, _ in self.boxes:
            if tone not in tones:
                tones.append(tone)
        return tones

    def corners(self, box):
        """The eight corners of a box in kit space, after its own turn."""
        lo, hi, _, _, rot = box
        mid = [(lo[i] + hi[i]) / 2 for i in range(3)]
        points = []
        for x in (lo[0], hi[0]):
            for y in (lo[1], hi[1]):
                for z in (lo[2], hi[2]):
                    points.append(np.array([x - mid[0], y - mid[1], z - mid[2]], dtype=float))
        if rot:
            a = math.radians(rot[1])
            c, s = math.cos(a), math.sin(a)
            m = {'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[rot[0]]
            points = [np.array(m) @ p for p in points]
        return [p + np.array(mid) for p in points]

    def settled(self, name, face=()):
        """The kit for a head of the true size: whatever hovers over it comes down until it rests on it. Boxes that touch move as one.
        A look whose text says that something floats keeps it in the air (FLOATS). The boxed head is a pixel bigger all round and
        buried what lies closer than that, so a box in there that would cover the face somebody drew is left out. face is where it is
        drawn, as pixels of the head's front."""
        def covers(box):
            points = np.array(self.corners(box))
            lo, hi = points.min(axis=0), points.max(axis=0)
            if not face or not 4.0 < hi[2] <= 5.05 or hi[0] > 5.05 or lo[0] < -5.05:
                return False
            over = [1 for x, y in face if lo[0] <= x - 3.5 <= hi[0] and lo[1] <= 3.5 - y <= hi[1]]
            return len(over) >= 0.35 * len(face)
        shown = [i for i, box in enumerate(self.boxes) if not covers(box)]
        out = Kit(True, self.lift)
        out.names = shown
        if name in FLOATS:
            out.boxes = [self.boxes[i] for i in shown]
            return out
        spans = []
        for box in (self.boxes[i] for i in shown):
            points = np.array(self.corners(box))
            spans.append((points.min(axis=0), points.max(axis=0)))
        head = (np.array([-4.0, -4.0, -4.0]), np.array([4.0, 4.0, 4.0]))
        near = lambda a, b, gap=0.3: all(a[0][k] <= b[1][k] + gap and b[0][k] <= a[1][k] + gap for k in range(3))
        left, groups = set(range(len(spans))), []
        while left:
            group, todo = set(), [left.pop()]
            while todo:
                i = todo.pop()
                group.add(i)
                touching = {j for j in left if near(spans[i], spans[j])}
                left -= touching
                todo += touching
            groups.append(group)
        drop = {}
        for group in groups:
            low = min(spans[i][0][1] for i in group)
            over = any(spans[i][0][0] < 4 and spans[i][1][0] > -4 and spans[i][0][2] < 4 and spans[i][1][2] > -4 for i in group)
            fall = low - 3.8 if low > 4.3 and over and not any(near(spans[i], head) for i in group) else 0
            drop.update({i: fall for i in group})
        for i, (lo, hi, tone, glow, rot) in enumerate(self.boxes[k] for k in shown):
            down = drop[i]
            out.boxes.append(((lo[0], lo[1] - down, lo[2]), (hi[0], hi[1] - down, hi[2]), tone, glow, rot))
        return out

    def check(self, name):
        for box in self.boxes:
            # The game reads the box before its turn and refuses the whole model when that leaves the range, so both are looked at.
            for p in self.corners(box) + ([] if self.head else [np.array(box[0]), np.array(box[1])]):
                if self.head:
                    ok = all(abs(v) * HEAD_UNIT < 24 for v in p)
                else:
                    ok = abs(p[0]) <= 24 and abs(p[2]) <= 24 and -16 <= p[1] - self.lift <= 32
                if not ok:
                    raise ValueError('%s: a box leaves the model: %s' % (name, p))

    # Model JSON

    def to_model(self, p):
        """A kit point as a point in model units."""
        if self.head:
            return [8 - p[0] * HEAD_UNIT, 8 + p[1] * HEAD_UNIT, 8 - p[2] * HEAD_UNIT]
        return [8 + p[0], p[1] - self.lift, 8 + p[2]]

    def elements(self, uv_of):
        """The boxes as model elements. uv_of(box, side) is where the picture of that side lies on the sheet."""
        out = []
        for i, box in enumerate(self.boxes):
            lo, hi, tone, glow, rot = box
            a, b = self.to_model(lo), self.to_model(hi)
            frm = [min(a[i], b[i]) for i in range(3)]
            to = [max(a[i], b[i]) for i in range(3)]
            element = {'from': [round(v, 4) for v in frm], 'to': [round(v, 4) for v in to],
                       'faces': {d: {'uv': uv_of(self.names[i] if self.names else i, d), 'texture': '#0'} for d in ('north', 'south', 'east', 'west', 'up', 'down')}}
            if rot and rot[1]:
                angle = rot[1]
                if self.head and rot[0] in 'xz':
                    angle = -angle
                element['rotation'] = {'angle': angle, 'axis': rot[0], 'origin': [round((frm[i] + to[i]) / 2, 4) for i in range(3)]}
            if glow:
                element['light_emission'] = 15
            out.append(element)
        return out

    # Preview quads, in the stand-in's space: front is -Z and the wearer's right is +X

    def quads(self, offset=(0, 0, 0), scale=1.0, name=''):
        out = []
        # The corners of a face, the way it looks, the side of the model it is and which way its picture lies: across, then down.
        faces = [((0, 1, 3, 2), (-1, 0, 0), 'east', 2, 1), ((4, 6, 7, 5), (1, 0, 0), 'west', 2, 1), ((0, 4, 5, 1), (0, -1, 0), 'down', 0, 2),
                 ((2, 3, 7, 6), (0, 1, 0), 'up', 0, 2), ((0, 2, 6, 4), (0, 0, -1), 'south', 0, 1), ((1, 5, 7, 3), (0, 0, 1), 'north', 0, 1)]
        pictures = mob_render.bake_kit(self, name)[0]
        for i, box in enumerate(self.boxes):
            pts = self.corners(box)
            for idx, normal, side, across, down in faces:
                tex = pictures[(i, side)].astype(np.float32)
                bit = lambda corner, axis: (corner >> (2 - axis)) & 1
                uv = np.array([[bit(k, across) * tex.shape[1], (1 - bit(k, down)) * tex.shape[0]] for k in idx], dtype=float)
                corner = np.array([[-pts[i][0], pts[i][1], -pts[i][2]] for i in idx], dtype=float) * scale + np.array(offset)
                n = np.array([-normal[0], normal[1], -normal[2]], dtype=float)
                if box[4]:
                    n = self._turn(box[4], normal)
                    n = np.array([-n[0], n[1], -n[2]], dtype=float)
                out.append((corner, uv, tex, n))
        return out

    @staticmethod
    def _turn(rot, v):
        a = math.radians(rot[1])
        c, s = math.cos(a), math.sin(a)
        m = {'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[rot[0]]
        return np.array(m) @ np.array(v, dtype=float)


class MobSuit(armor.Suit):
    """The armour painter's suit plus a head kit."""

    def __init__(self, name):
        super().__init__(name)
        self.kit = Kit(head=True)
        self.laid = {}

    def face(self, ramp='skin', ink=None, brow=True, nose=True, mouth='flat', pupil=None):
        """A face on the head's front: brows, eyes with a white and a pupil looking inward, a nose with a lit bridge and a shadow under it, a
        mouth. ramp is the skin ramp, light to dark; ink is the colour of pupils and brows if it is not the darkest skin tone."""
        h = self.head
        light, mid, dark = ramp + ':0', ramp + ':1', ramp + ':2'
        ink = ink or dark
        if brow:
            h.hline('f', 2, 1, 3, ink).hline('f', 2, 5, 7, ink)
        h.dots('f', 'FFFFFF' if pupil is None else pupil, (1, 3), (6, 3))
        h.dots('f', ink, (2, 3), (5, 3))
        if nose:
            h.dots('f', light, (3, 4), (4, 3)).dots('f', mid, (4, 4), (3, 5)).dots('f', dark, (4, 5))
        if mouth == 'flat':
            h.hline('f', 6, 2, 6, dark).hline('f', 7, 3, 5, mid)
        elif mouth == 'frown':
            h.hline('f', 6, 3, 5, dark).dots('f', dark, (2, 7), (5, 7))
        elif mouth == 'smile':
            h.hline('f', 7, 3, 5, dark).dots('f', dark, (2, 6), (5, 6))
        return self

    def cover(self, ramp, tone=None):
        """Lays one shaded ramp on every part of the body. The hat is left clear."""
        for part in (self.head, self.body, self.arm, self.foot, self.waist, self.leg):
            part.shade(ramp, tone)
        self.laid = {(part.name, face, x, y): tuple(part.sheet.px[part._where(face, x, y)]) for part, face, x, y in self.shins()}
        return self

    def shins(self):
        for part in (self.leg, self.foot):
            for face in 'rflbtu':
                w, h = part.size(face)
                for y in range(h):
                    for x in range(w):
                        yield part, face, x, y

    def show_legs(self):
        """The boot sheet lies over the whole leg. Where cover() laid it and nobody painted it since, it takes what was painted on the leg."""
        if not self.laid:
            return
        for part, face, x, y in self.shins():
            if part is not self.leg:
                continue
            leg, foot = part._where(face, x, y), self.foot._where(face, x, y)
            painted = tuple(part.sheet.px[leg])
            if painted == self.laid[part.name, face, x, y] or tuple(self.foot.sheet.px[foot]) != self.laid[self.foot.name, face, x, y]:
                continue
            self.foot.sheet.px[foot] = painted
            for mine, theirs in ((self.foot.sheet.ink, part.sheet.ink), (self.foot.sheet.plain, part.sheet.plain)):
                mine.pop(foot, None)
                if leg in theirs:
                    mine[foot] = theirs[leg]


def _save(image, *path):
    full = os.path.join(ASSETS, *path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    # A sheet kept in tools/mob_art wins over the one painted here.
    painted = os.path.join(HERE, 'mob_art', *path)
    if os.path.isfile(painted):
        shutil.copyfile(painted, full)
        return
    image.save(full, optimize=True)


def _text(data, *path):
    full = os.path.join(ASSETS, *path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', newline='\n') as f:
        f.write(json.dumps(data, indent=2) + '\n')


def _item(name):
    _text({'model': {'type': 'minecraft:model', 'model': 'civilcraft:item/mob/' + name}}, 'items', 'mob', name + '.json')


def _equipment(name, layers):
    _text({'layers': {layer: [{'texture': 'civilcraft:mob/' + name}] for layer in layers}}, 'equipment', 'mob', name + '.json')


def head_model(name, first, kit, face=()):
    """The head model: the sheet's head and hat as two boxes a pixel and a pixel and a half bigger than the wearer's head, then the kit."""
    _, where, baker, height = mob_render.bake_kit(kit, name, 64, 16)
    height = max(32, height)
    tex = Image.new('RGBA', (64, height), (0, 0, 0, 0))
    tex.paste(first.crop((0, 0, 64, 16)), (0, 0))
    mob_render.lay_out(tex, baker)

    def uv_px(u0, v0, u1, v1):
        return [u0 * 16 / 64, v0 * 16 / height, u1 * 16 / 64, v1 * 16 / height]

    def uv_of(i, side):
        x, y, w, h = where[(i, side)]
        return uv_px(x, y, x + w, y + h)

    def cube(ox, grow):
        lo, hi = 8 - 4 * HEAD_UNIT - grow, 8 + 4 * HEAD_UNIT + grow
        faces = {'north': (ox + 8, 8), 'east': (ox, 8), 'west': (ox + 16, 8), 'south': (ox + 24, 8), 'up': (ox + 8, 0), 'down': (ox + 16, 0)}
        return {'from': [lo] * 3, 'to': [hi] * 3,
                'faces': {d: {'uv': uv_px(u, v, u + 8, v + 8), 'texture': '#0'} for d, (u, v) in faces.items()}}

    elements = [cube(0, 1.6)]
    if first.crop((32, 0, 64, 16)).getbbox():
        elements.append(cube(32, 2.4))
    elements += kit.elements(uv_of)
    texture = 'civilcraft:item/mob/%s_head' % name
    _text({'textures': {'0': texture, 'particle': texture}, 'elements': elements}, 'models', 'item', 'mob', name + '_head.json')
    _save(tex, 'textures', 'item', 'mob', name + '_head.png')
    _item(name + '_head')
    # A player shaped body has a head of its own, so it only wears what is on it: the hat, the horns, the mask.
    worn = kit.settled(name, face)
    hat = [dict(element, faces=dict(element['faces'])) for element in worn.elements(uv_of)]
    _text({'textures': {'0': texture, 'particle': texture}, 'elements': hat}, 'models', 'item', 'mob', name + '_hat.json')
    _item(name + '_hat')


def shell_model(name, kit):
    _, where, baker, height = mob_render.bake_kit(kit, name, 64)
    tex = mob_render.lay_out(Image.new('RGBA', (64, height), (0, 0, 0, 0)), baker)
    texture = 'civilcraft:item/mob/%s_shell' % name

    def uv_of(i, side):
        x, y, w, h = where[(i, side)]
        return [x * 16 / 64, y * 16 / height, (x + w) * 16 / 64, (y + h) * 16 / height]

    elements = kit.elements(uv_of)
    _text({'textures': {'0': texture, 'particle': texture}, 'elements': elements}, 'models', 'item', 'mob', name + '_shell.json')
    _save(tex, 'textures', 'item', 'mob', name + '_shell.png')
    _item(name + '_shell')


def build_suit(name):
    s = MobSuit(name)
    SUITS[name](s)
    s.show_legs()
    mob_render.Render(s, name).run()
    first, second = s.images()
    _save(first, 'textures', 'entity', 'equipment', 'humanoid', 'mob', name + '.png')
    _save(second, 'textures', 'entity', 'equipment', 'humanoid_leggings', 'mob', name + '.png')
    _equipment(name, ('humanoid', 'humanoid_leggings'))
    mob_skins.write(name, s)
    if s.kit.used():
        s.kit.check(name)
        head_model(name, first, s.kit, s.drawn_face)
    return s, first, second


def build_wolf(name):
    s = WolfSuit(name)
    WOLVES[name](s)
    image = s.sheet.image()
    _save(image, 'textures', 'entity', 'equipment', 'wolf_body', 'mob', name + '.png')
    _equipment(name, ('wolf_body',))
    return s, image


class WolfSuit(armor.Suit):
    """The wolf's own box layout on one 64x32 sheet. Faces are the armour painter's: r f l b t u."""

    def __init__(self, name):
        super().__init__(name)
        self.sheet = self.first
        self.first = self.second = self.third = None
        sheet = self.sheet
        P = armor.Part
        self.head = P(self, 'head', sheet, 0, 0, 6, 4, 6)
        self.nose = P(self, 'nose', sheet, 0, 10, 3, 4, 3)
        self.ear = P(self, 'ear', sheet, 16, 14, 2, 1, 2)
        self.body = P(self, 'body', sheet, 18, 14, 6, 6, 9)
        self.mane = P(self, 'mane', sheet, 21, 0, 8, 7, 6)
        self.leg = P(self, 'leg', sheet, 0, 18, 2, 2, 8)
        self.tail = P(self, 'tail', sheet, 9, 18, 2, 2, 8)

    def cover(self, ramp, tone=None):
        for part in (self.head, self.nose, self.ear, self.body, self.mane, self.leg, self.tail):
            part.shade(ramp, tone)
        return self


class CatSuit(armor.Suit):
    """The cat's own box layout on one 64x32 sheet, saved at twice that size so small things such as an eye can be finer. The body lies
    along its height: its b face is the back, f the belly, t the chest and u the rump. Row 0 of a side is by the head."""

    def __init__(self, name):
        super().__init__(name)
        self.sheet = self.first
        self.first = self.second = self.third = None
        sheet = self.sheet
        P = armor.Part
        self.head = P(self, 'head', sheet, 0, 0, 5, 5, 4)
        self.nose = P(self, 'nose', sheet, 0, 24, 3, 2, 2)
        self.ears = [P(self, 'ear', sheet, 0, 10, 1, 2, 1), P(self, 'ear', sheet, 6, 10, 1, 2, 1)]
        self.body = P(self, 'body', sheet, 20, 0, 4, 6, 16)
        self.tail = P(self, 'tail', sheet, 0, 15, 1, 1, 8)
        self.tip = P(self, 'tip', sheet, 4, 15, 1, 1, 8)
        self.hind = P(self, 'hind', sheet, 8, 13, 2, 2, 6)
        self.fore = P(self, 'fore', sheet, 40, 0, 2, 2, 10)
        self.parts = [self.head, self.nose, *self.ears, self.body, self.tail, self.tip, self.hind, self.fore]
        self.grout, self.marks = None, []

    def cover(self, ramp, tone=None):
        for part in self.parts:
            part.shade(ramp, tone)
        return self

    def mosaic(self, dark, light):
        """Lays the whole animal in small square tiles with grout between: dark is the grout round light tiles, light round dark ones."""
        self.grout = (colour(dark), colour(light))
        return self

    def mark(self, part, face, rows, colours, x=0, y=0):
        """Draws a small picture at the fine size, over the tiles. x and y count half pixels from the face's corner."""
        ox, oy, _, _ = part.faces[face]
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != '.':
                    self.marks.append((ox * 2 + x + dx, oy * 2 + y + dy, colour(colours[ch])))
        return self

    def image(self):
        px = np.asarray(self.sheet.image().convert('RGBA')).repeat(2, 0).repeat(2, 1).astype(float)
        if self.grout:
            roll = np.random.default_rng(int.from_bytes(self.name.encode(), 'little') % 2 ** 32)
            for part in self.parts:
                for x, y, w, h in part.faces.values():
                    face = px[y * 2:(y + h) * 2, x * 2:(x + w) * 2]
                    for ty in range(0, h * 2, 4):
                        for tx in range(0, w * 2, 4):
                            tile = face[ty:ty + 4, tx:tx + 4, :3]
                            tile[:] = tile.mean(axis=(0, 1)) * (0.86 + 0.3 * roll.random())
                            line = np.array(self.grout[0] if tile.mean() > 120 else self.grout[1], float)
                            tile[0, 0] *= 1.16
                            if tile.shape[0] == 4:
                                tile[3] = tile[3] * 0.35 + line * 0.65
                            if tile.shape[1] == 4:
                                tile[:, 3] = tile[:, 3] * 0.35 + line * 0.65
        for x, y, tone in self.marks:
            px[y, x] = (*tone[:3], 255)
        return Image.fromarray(px.clip(0, 255).astype(np.uint8), 'RGBA')


def build_cat(name):
    s = CatSuit(name)
    CATS[name](s)
    image = s.image()
    _save(image, 'textures', 'entity', 'cat', 'mob', name + '.png')
    path = os.path.join(ROOT, 'src', 'main', 'resources', 'data', 'civilcraft', 'cat_variant', name + '.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        # No conditions, so no cat of the world's own is ever born with it.
        json.dump({'asset_id': 'civilcraft:entity/cat/mob/' + name, 'baby_asset_id': 'civilcraft:entity/cat/mob/' + name, 'spawn_conditions': []}, f, indent=2)
        f.write('\n')
    return s, image


def build_shell(name):
    paint, base, lift, zoom = SHELLS[name]
    kit = Kit(head=False, lift=lift)
    paint(kit)
    kit.check(name)
    shell_model(name, kit)
    return kit, base


# Stand-in bodies for the preview: boxes in the preview space (x to the right, y up, z toward the back), grey.
GREY = (120, 126, 134)
STAND = {
    'biped': [(-4, 12, -2, 4, 24, 2), (-4, 24, -4, 4, 32, 4), (-8, 12, -2, -4, 24, 2), (4, 12, -2, 8, 24, 2), (-4, 0, -2, 0, 12, 2), (0, 0, -2, 4, 12, 2)],
    'spider': [(-5, 5, -4, 5, 13, 6), (-4, 5, -12, 4, 13, -4), (-16, 7, -6, 16, 9, 6)],
    'slime': [(-12, 0, -12, 12, 24, 12)],
    'slime2': [(-8, 0, -8, 8, 16, 8)],
    # The goat's true boxes (GoatModel): two body boxes, the head as a stair down to the snout, horns and ears, four legs.
    'goat': [(-4.5, 6, -7, 4.5, 17, 9), (-5.5, 6, -8, 5.5, 20, 3), (-2.5, 17, -11, 2.5, 22, -8), (-2.5, 13, -14, 2.5, 20, -11),
             (-2.5, 11, -16, 2.5, 16, -14), (-3, 19, -10, -1, 26, -8), (1, 19, -10, 3, 26, -8), (-6, 19, -10, -3, 21, -9), (3, 19, -10, 6, 21, -9),
             (-4, 0, -6, -1, 10, -3), (1, 0, -6, 4, 10, -3), (-4, 0, 4, -1, 6, 7), (1, 0, 4, 4, 6, 7)],
    'blaze': [(-4, 8, -4, 4, 16, 4), (-2, 16, -2, 2, 24, 2), (-8, 0, -1, 8, 6, 1)],
    'ghast': [(-32, 0, -32, 32, 64, 32)],
    'hoglin': [(-6, 8, -9, 6, 22, 9), (-5, 12, -17, 5, 22, -9), (-6, 0, -9, -3, 8, -5), (3, 0, -9, 6, 8, -5), (-6, 0, 5, -3, 8, 9), (3, 0, 5, 6, 8, 9)],
    # EndermanModel: head 38 to 46, body 27 to 39, arms hanging to 9, legs 30 long.
    'enderman': [(-4, 38, -4, 4, 46, 4), (-4, 27, -2, 4, 39, 2), (-7, 9, -1, -5, 39, 1), (5, 9, -1, 7, 39, 1), (-3, 0, -1, -1, 30, 1), (1, 0, -1, 3, 30, 1)],
    'golem': [(-9, 13, -6, 9, 29, 6), (-4, 29, -6, 4, 39, 2), (-13, 6, -3, -9, 31, 3), (9, 6, -3, 13, 31, 3), (-8, 0, -4, -2, 13, 4), (2, 0, -4, 8, 13, 4)],
    'guardian': [(-6, 0, -6, 6, 12, 6)],
    'silverfish': [(-2, 0, -6, 2, 4, 6)],
    'bear': [(-7, 8, -10, 7, 22, 10), (-4, 14, -17, 4, 24, -10), (-6, 0, -9, -2, 8, -5), (2, 0, -9, 6, 8, -5), (-6, 0, 5, -2, 8, 9), (2, 0, 5, 6, 8, 9)],
    'wolf': [(-3, 6, -4, 3, 14, 6), (-3, 8, -10, 3, 14, -4)],
    'parrot': [(-1.5, 0, -2, 1.5, 7, 2)],
    'vex': [(-1.5, 3, -1, 1.5, 8, 1), (-2.5, 8, -2.5, 2.5, 13, 2.5)],
    'ravager': [(-8, 12, -10, 8, 28, 10), (-5, 18, -18, 5, 30, -10), (-8, 0, -9, -4, 12, -5), (4, 0, -9, 8, 12, -5), (-8, 0, 5, -4, 12, 9), (4, 0, 5, 8, 12, 9)],
}


def _stand_quads(kind):
    out = []
    for x0, y0, z0, x1, y1, z1 in STAND[kind]:
        tex = np.zeros((1, 1, 4), dtype=np.float32)
        tex[0, 0] = GREY + (255,)
        for idx, normal in (((0, 1, 3, 2), (-1, 0, 0)), ((4, 6, 7, 5), (1, 0, 0)), ((0, 4, 5, 1), (0, -1, 0)), ((2, 3, 7, 6), (0, 1, 0)),
                            ((0, 2, 6, 4), (0, 0, -1)), ((1, 5, 7, 3), (0, 0, 1))):
            pts = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
            out.append((np.array([pts[i] for i in idx], dtype=float), np.array([[0.5, 0.5]] * 4), tex, np.array(normal, dtype=float)))
    return out


def _draw(quads, turns=(180, 142, 0), size=300, centre=None, span=None):
    import preview
    if centre is None:
        pts = np.concatenate([q[0] for q in quads])
        lo, hi = pts.min(axis=0), pts.max(axis=0)
        centre = tuple((lo + hi) / 2)
        span = max(hi[1] - lo[1], hi[0] - lo[0], hi[2] - lo[2]) * 1.12
    keep = int(size * 0.62)
    both = Image.new('RGBA', (keep * len(turns), size), (0, 0, 0, 0))
    for n, turn in enumerate(turns):
        matrix = preview.rot('x', 12) @ preview.rot('y', turn)
        view = preview.render(quads, matrix, size=size, scale=size / span, center=centre, samples=1, dim=0.8)
        both.alpha_composite(view.crop(((size - keep) // 2, 0, (size + keep) // 2, size)), (n * keep, 0))
    return both


def preview_suit(s, first, second, name):
    build = mob_builds.of(name, SUITS[name], s)
    quads = mob_skins.body(mob_skins.skin(name, s, build['slim']), build['slim'])
    if s.kit.used():
        quads += s.kit.settled(name, s.drawn_face).quads(offset=(0, 28, 0), name=name)
    if name in SHELLS:
        # A suit that also wears a shell is drawn with it, the shell at the mob's size.
        quads += build_shell(name)[0].quads(scale=SHELLS[name][3], name=name)
    return _draw(quads, turns=(180, 142, 90, 0) if name in SHELLS else (180, 142, 0))


def preview_wolf(s, image):
    """The sheet itself, enlarged: a wolf's boxes are laid on it in a way no flat picture of the animal shows better."""
    return armor.flat_sheets(image, image, zoom=5).crop((0, 0, 64 * 5, 32 * 5))


def preview_shell(kit, base, zoom, name=''):
    quads = _stand_quads(base) + kit.quads(scale=zoom, name=name)
    return _draw(quads, turns=(180, 142, 90, 0))


def duplicates():
    """Pairs of looks whose pictures match: the same pixels, or the same cut-out with nearly the same light and shade."""
    pictures = {}
    for path in glob.glob(os.path.join(ASSETS, 'textures', '**', 'mob', '*.png'), recursive=True):
        pictures[os.path.relpath(path, ASSETS).replace(os.sep, '/')] = np.asarray(Image.open(path).convert('RGBA'))
    names = sorted(pictures)
    found = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a.rsplit('/', 1)[0] != b.rsplit('/', 1)[0] or pictures[a].shape != pictures[b].shape:
                continue
            pa, pb = pictures[a], pictures[b]
            if np.array_equal(pa, pb):
                found.append((a, b, 'identical'))
                continue
            ma, mb = pa[..., 3] > 0, pb[..., 3] > 0
            if not np.array_equal(ma, mb) or ma.sum() < 40:
                continue
            la = pa[..., :3].astype(float).mean(axis=2)[ma]
            lb = pb[..., :3].astype(float).mean(axis=2)[mb]
            if (np.abs(la - lb) < 6).mean() > 0.9:
                found.append((a, b, 'twin'))
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--only')
    parser.add_argument('--preview', metavar='DIR')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for path in sorted(glob.glob(os.path.join(HERE, 'mob_looks_*.py'))):
        importlib.import_module(os.path.splitext(os.path.basename(path))[0])
    want = lambda n: not args.only or args.only in n  # noqa: E731
    tiles, labels = [], []
    for name in sorted(SUITS):
        if want(name):
            s, first, second = build_suit(name)
            if args.preview:
                tiles.append(preview_suit(s, first, second, name))
                labels.append(name)
    for name in sorted(WOLVES):
        if want(name):
            s, image = build_wolf(name)
            if args.preview:
                tiles.append(preview_wolf(s, image))
                labels.append(name)
    for name in sorted(CATS):
        if want(name):
            s, image = build_cat(name)
            if args.preview:
                tiles.append(image.resize((image.width * 3, image.height * 3), Image.NEAREST))
                labels.append(name)
    for name in sorted(SHELLS):
        if want(name):
            kit, base = build_shell(name)
            if args.preview:
                tiles.append(preview_shell(kit, base, SHELLS[name][3], name))
                labels.append(name)
    if not args.only:
        mob_builds.write({name: mob_builds.of(name, paint) for name, paint in SUITS.items()})
    print('%d suits, %d wolves, %d cats, %d shells' % (len(SUITS), len(WOLVES), len(CATS), len(SHELLS)))
    if args.preview and tiles:
        import preview
        os.makedirs(args.preview, exist_ok=True)
        for start in range(0, len(tiles), 12):
            path = os.path.join(args.preview, 'mob_looks_%02d.png' % (start // 12))
            preview.sheet(tiles[start:start + 12], 3, labels[start:start + 12]).save(path)
            print(path)
    if args.check:
        found = duplicates()
        for a, b, why in found:
            print('%s: %s and %s' % (why, a, b))
        sys.exit(1 if found else 0)


if __name__ == '__main__':
    import mob_looks  # the specs import this module by name, so run that one and not a second copy
    mob_looks.main()
