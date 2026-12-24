"""Java models in three dimensions for the Bedrock pack: items in the hand, helmets and creatures' heads on the head, odd shaped blocks.

Bedrock draws a held item flat unless the pack has an attachable for it: a geometry, its texture and an animation that puts it into
the hand. A Java model has all three. Its boxes become cubes (Bedrock's x runs the other way), the textures it uses go side by side
onto one sheet, and what its "display" says about each hand and the head becomes the animation. The bone an item hangs on is named by
the binding, so one attachable serves both hands.

Where the numbers of place() come from: Java turns a held item by -90 degrees and sets its middle 10 pixels down the arm and 2 in
front of it, and puts one on a head 4 pixels over the neck at 0.625 of its size. Bedrock counts from 24 pixels under the bone.
"""

import hashlib
import json

import numpy as np
from PIL import Image

NS = 'civilcraft'
HANDS = ('firstperson_righthand', 'firstperson_lefthand', 'thirdperson_righthand', 'thirdperson_lefthand')
# Pulled in from the edge of a texture, so the neighbour on the sheet never bleeds into a face.
INSET = 0.04
# The materials of every item in the hand lie on one sheet this wide. One picture for all of them instead of two thousand.
SHARED, MATERIALS, TILE = 1024, 'item/mat/', 32
# How many shapes go into one file.
BATCH = 100
SLOT = "c.item_slot == '%s' && %sc.is_first_person"


def tidy(value):
    value = round(float(value), 4)
    return int(value) if value == int(value) else value


def tidied(values):
    return [tidy(v) for v in values]


def compact(data):
    return json.dumps(data, separators=(',', ':')).encode('utf-8')


def digest(data):
    return hashlib.sha1(data).hexdigest()[:10]


def power(n):
    out = 16
    while out < n:
        out *= 2
    return out


def sheet(images, square=False):
    """Every texture of a model side by side, and where each begins. A block's sheet has to be square."""
    offsets, x = {}, 0
    for ref, image in images.items():
        offsets[ref] = (x, image.width, image.height)
        x += image.width
    width, height = power(x), power(max(image.height for image in images.values()))
    if square:
        width = height = max(width, height)
    out = Image.new('RGBA', (width, height))
    for ref, image in images.items():
        out.paste(image, (offsets[ref][0], 0))
    return out, offsets


def common_sheet(images):
    """The sheet of all materials: rows of tiles, the larger pictures first so nothing is left between them."""
    offsets, x, y, tall = {}, 0, 0, 0
    for ref, image in sorted(images.items(), key=lambda kv: (-kv[1].height, kv[0])):
        side = max(TILE, image.width, image.height)
        if x + side > SHARED:
            x, y, tall = 0, y + tall, 0
        offsets[ref] = (x, y, image)
        x, tall = x + side, max(tall, side)
    out = Image.new('RGBA', (SHARED, power(y + tall)))
    for x, y, image in offsets.values():
        out.paste(image, (x, y))
    return out, {ref: (x, image.width, image.height, y) for ref, (x, y, image) in offsets.items()}


def face_uv(uv, name, place):
    """A face's piece of the sheet. The top and the bottom are seen the other way up in Bedrock, so they are read from the far corner."""
    x0, width, height, y0 = (*place, 0)[:4]
    a = [uv[0] * width / 16 + x0, uv[1] * height / 16 + y0, uv[2] * width / 16 + x0, uv[3] * height / 16 + y0]
    for i in (0, 1):
        span = a[i + 2] - a[i]
        if abs(span) > 4 * INSET:
            step = INSET if span > 0 else -INSET
            a[i] += step
            a[i + 2] -= step
    if name in ('up', 'down'):
        a = [a[2], a[3], a[0], a[1]]
    return {'uv': tidied(a[:2]), 'uv_size': tidied((a[2] - a[0], a[3] - a[1]))}


def cubes(elements, textures, offsets, resolve, default_uv):
    out = []
    for element in elements:
        low, high = element['from'], element['to']
        cube = {'origin': tidied((8 - high[0], low[1], low[2] - 8)), 'size': tidied(high[i] - low[i] for i in range(3))}
        turn = element.get('rotation')
        if turn and 'axis' in turn and turn['angle']:
            pivot = turn['origin']
            angle = turn['angle']
            cube['pivot'] = tidied((8 - pivot[0], pivot[1], pivot[2] - 8))
            cube['rotation'] = tidied({'x': (-angle, 0, 0), 'y': (0, -angle, 0), 'z': (0, 0, angle)}[turn['axis']])
        faces = {}
        for name, face in element.get('faces', {}).items():
            ref = resolve(textures, face['texture'])
            if ref in offsets:
                faces[name] = face_uv(face.get('uv') or default_uv(element, name), name, offsets[ref])
        if faces:
            cube['uv'] = faces
            out.append(cube)
    return out


def used(elements, textures, resolve):
    out = []
    for element in elements:
        for face in element.get('faces', {}).values():
            ref = resolve(textures, face['texture'])
            if ref and ref not in out:
                out.append(ref)
    return out


def place(show, slot):
    """What Java's display says about a slot, as the animation of the four bones."""
    turn, move, size = show.get('rotation', [0, 0, 0]), show.get('translation', [0, 0, 0]), show.get('scale', [1, 1, 1])
    if slot.endswith('lefthand'):
        # Java mirrors what is written for the left hand.
        turn, move = (turn[0], -turn[1], -turn[2]), (-move[0], move[1], move[2])
    if slot == 'head':
        outer = {'position': [0, 20, 0]}
        move, size = [m * 0.625 for m in move], [s * 0.625 for s in size]
    elif slot.startswith('third'):
        outer = {'rotation': [90, 0, 0], 'position': [0, 13, -3]}
    else:
        outer = {'rotation': [90, 60, -40], 'position': [4, 10, 4], 'scale': 1.5}
        move = (move[0], move[1], -move[2])
    return {'loop': True, 'bones': {
        'item': outer,
        'item_x': {'rotation': tidied((-turn[0], 0, 0)), 'position': tidied((-move[0], move[1], move[2])), 'scale': tidied(size)},
        'item_y': {'rotation': tidied((0, -turn[1], 0))},
        'item_z': {'rotation': tidied((0, 0, turn[2]))}}}


class Builder:
    """Collects geometries, sheets and animations, each once however many items share it."""

    def __init__(self, assets, resolve, default_uv, png):
        self.assets, self.resolve, self.default_uv, self.png = assets, resolve, default_uv, png
        self.files = {}
        self.sheets = {}
        self.shapes = {}
        self.moves = {'animation.%s.unseen' % NS: {'loop': True, 'override_previous_animation': True, 'bones': {'item': {'scale': 0}}}}
        prefix = 'assets/%s/textures/%s' % (NS, MATERIALS)
        refs = ['%s:%s' % (NS, name[len(prefix) - len(MATERIALS):-4]) for name in sorted(assets.names) if name.startswith(prefix) and name.endswith('.png')]
        self.common, self.tiles = common_sheet({ref: assets.image(ref) for ref in refs})

    def pictures(self, elements, textures):
        out = {}
        for ref in used(elements, textures, self.resolve):
            image = self.assets.image(ref)
            if image is None:
                return None
            out[ref] = image
        return out

    def texture(self, image, folder):
        if id(image) not in self.sheets:
            data = self.png(image)
            path = '%s/%s' % (folder, digest(data))
            self.files[path + '.png'] = data
            # The picture is kept with its path, or its id could be handed to the next one.
            self.sheets[id(image)] = path, image
        return self.sheets[id(image)][0]

    def geometry(self, image, boxes, kind):
        bones = [{'name': 'item', 'binding': "c.item_slot == 'head' ? 'head' : q.item_slot_to_bone_name(c.item_slot)", 'pivot': [0, 8, 0]},
                 {'name': 'item_x', 'parent': 'item', 'pivot': [0, 8, 0]},
                 {'name': 'item_y', 'parent': 'item_x', 'pivot': [0, 8, 0]},
                 {'name': 'item_z', 'parent': 'item_y', 'pivot': [0, 8, 0], 'cubes': boxes}] if kind == 'item' \
            else [{'name': 'block', 'pivot': [0, 0, 0], 'cubes': boxes}]
        body = {'description': {'identifier': '', 'texture_width': image.width, 'texture_height': image.height, 'visible_bounds_width': 4,
                                'visible_bounds_height': 4.5, 'visible_bounds_offset': [0, 0.75, 0]}, 'bones': bones}
        name = 'geometry.%s.%s_%s' % (NS, kind, digest(compact(body)))
        body['description']['identifier'] = name
        self.shapes[name] = body
        return name

    def animation(self, show, slot):
        body = place(show, slot)
        name = 'animation.%s.%s' % (NS, digest(compact(body)))
        self.moves[name] = body
        return name

    def finished(self):
        """Everything collected, as files of the pack."""
        for kind, folder in (('item', 'entity'), ('block', 'blocks')):
            names = sorted(name for name in self.shapes if name.startswith('geometry.%s.%s_' % (NS, kind)))
            for i in range(0, len(names), BATCH):
                self.files['models/%s/%s_%s_%d.geo.json' % (folder, NS, kind, i // BATCH)] = compact(
                    {'format_version': '1.16.0', 'minecraft:geometry': [self.shapes[name] for name in names[i:i + BATCH]]})
        self.files['animations/%s_items.animation.json' % NS] = compact({'format_version': '1.8.0', 'animations': dict(sorted(self.moves.items()))})
        return self.files

    def attachable(self, identifier, model, slots, setup=None):
        """The attachable of an item for the hands, the head or both. None when a texture is missing."""
        pictures = self.pictures(model['elements'], model['textures'])
        if not pictures:
            return False
        image, offsets = (self.common, self.tiles) if all(ref in self.tiles for ref in pictures) else sheet(pictures)
        texture = self.texture(image, 'textures/%s/models' % NS)
        clear = any(((alpha := np.asarray(picture)[..., 3]) > 0).any() and ((alpha > 0) & (alpha < 255)).any() for picture in pictures.values())
        geometry = self.geometry(image, cubes(model['elements'], model['textures'], offsets, self.resolve, self.default_uv), 'item')
        display = model['display']
        animations, animate = {}, []
        where = {'firstperson_righthand': SLOT % ('main_hand', ''), 'firstperson_lefthand': SLOT % ('off_hand', ''),
                 'thirdperson_righthand': SLOT % ('main_hand', '!'), 'thirdperson_lefthand': SLOT % ('off_hand', '!'),
                 'head': SLOT % ('head', '!')}
        for slot in slots:
            animations[slot] = self.animation(display.get(slot, {}), slot)
            animate.append({slot: where[slot]})
        # Nobody sees the hat they are wearing from the inside.
        animations['unseen'] = 'animation.%s.unseen' % NS
        animate.append({'unseen': SLOT % ('head', '')})
        see = 'entity_alphablend' if clear else 'entity_alphatest'
        scripts = {'animate': animate}
        if setup:
            scripts['parent_setup'] = setup
        self.files['attachables/cc/%s.json' % identifier.split(':', 1)[1]] = compact({
            'format_version': '1.10.0',
            'minecraft:attachable': {'description': {
                'identifier': identifier,
                'materials': {'default': see, 'enchanted': 'entity_alphatest_glint'},
                'textures': {'default': texture, 'enchanted': 'textures/misc/enchanted_item_glint'},
                'geometry': {'default': geometry},
                'animations': animations,
                'scripts': scripts,
                'render_controllers': ['controller.render.item_default']}}})
        return True


TURNED = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north', 'up': 'up', 'down': 'down'}
TIPPED = {'up': 'north', 'north': 'down', 'down': 'south', 'south': 'up', 'east': 'east', 'west': 'west'}


def about_y(p):
    """A point after a quarter turn to the right, seen from above, about the middle of the block."""
    return [16 - p[2], p[1], p[0]]


def about_x(p):
    """A point after the quarter turn a block state calls x=90: what was on top looks north."""
    return [p[0], p[2], 16 - p[1]]


def turned(element, step, faces, axes):
    a, b = step(element['from']), step(element['to'])
    out = {'from': [min(u, v) for u, v in zip(a, b)], 'to': [max(u, v) for u, v in zip(a, b)],
           'faces': {faces[name]: {k: v for k, v in face.items() if k != 'uv' or name not in ('up', 'down')} for name, face in element['faces'].items()}}
    turn = element.get('rotation')
    if turn and 'axis' in turn:
        axis, sign = axes[turn['axis']]
        out['rotation'] = {'origin': step(turn['origin']), 'axis': axis, 'angle': turn['angle'] * sign}
    return out


def oriented(elements, x, y):
    """The elements of a block after the turns its state asks for, in quarters: first x, then y."""
    for _ in range(x // 90 % 4):
        elements = [turned(e, about_x, TIPPED, {'x': ('x', 1), 'y': ('z', -1), 'z': ('y', 1)}) for e in elements]
    for _ in range(y // 90 % 4):
        elements = [turned(e, about_y, TURNED, {'x': ('z', 1), 'y': ('y', 1), 'z': ('x', -1)}) for e in elements]
    return elements
