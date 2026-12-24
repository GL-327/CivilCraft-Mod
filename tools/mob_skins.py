"""
Player skins for the custom mobs, built from their painted sheets, for the mannequin bodies (com.civilcraft.mobs.look.MobBody).

A skin is the game's 64x64 player skin: an opaque base and an outer layer that stands a little off the body. The base comes from
the mob's sheets (head, body and arms from the body sheet, legs from the legs sheet, the left limbs mirrored from the right).
The outer layer gives it depth: the hat, the boots, and the hems, cuffs, collars and belts doubled out from the base. The light
and the cloth are already in the sheets (tools/mob_render.py).

Written with every look by tools/mob_looks.py.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), 'src', 'main', 'resources', 'assets', 'civilcraft')
OUT = os.path.join(ASSETS, 'textures', 'entity', 'mob_skin')


def faces(u, v, w, h, d):
    """The six faces of a box laid out the game's way, name -> (x, y, width, height)."""
    return {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'right': (u, v + d, d, h), 'front': (u + d, v + d, w, h),
            'left': (u + d + w, v + d, d, h), 'back': (u + d + w + d, v + d, w, h)}


# (base, outer) corners of each part in the skin, and its box size.
PARTS = {
    'head': ((0, 0), (32, 0), (8, 8, 8)),
    'body': ((16, 16), (16, 32), (8, 12, 4)),
    'arm_r': ((40, 16), (40, 32), (4, 12, 4)),
    'arm_l': ((32, 48), (48, 48), (4, 12, 4)),
    'leg_r': ((0, 16), (0, 32), (4, 12, 4)),
    'leg_l': ((16, 48), (0, 48), (4, 12, 4)),
}


def box(img, corner, size):
    w, h, d = size
    return {k: img[y:y + hh, x:x + ww].copy() for k, (x, y, ww, hh) in faces(corner[0], corner[1], w, h, d).items()}


def put(img, corner, size, parts):
    w, h, d = size
    for k, (x, y, ww, hh) in faces(corner[0], corner[1], w, h, d).items():
        img[y:y + hh, x:x + ww] = parts[k]


def mirror(parts):
    """The other side of the body: right and left swap and every face is flipped."""
    f = {k: v[:, ::-1].copy() for k, v in parts.items()}
    f['right'], f['left'] = f['left'], f['right']
    return f


def solid(face, fallback):
    """A base face has no holes: a clear pixel takes the colour of the nearest painted one in its row or column."""
    out = face.copy()
    shown = out[..., 3] > 0
    if not shown.any():
        out[...] = fallback
        return out
    h, w = shown.shape
    ys, xs = np.nonzero(shown)
    for y in range(h):
        for x in range(w):
            if not shown[y, x]:
                i = np.argmin((ys - y) ** 2 + (xs - x) ** 2)
                out[y, x] = out[ys[i], xs[i]]
    out[..., 3] = 255
    return out


def lifted(face):
    """The outer layer stands off the body, so it catches a touch more light than what is under it."""
    out = face.astype(np.float64)
    out[..., :3] = 255 - (255 - out[..., :3]) * 0.965
    return out.round().clip(0, 255).astype(np.uint8)


def band(parts, rows_top, rows_bottom):
    """The outer layer: the top and bottom rows of the four sides doubled out, the rest clear."""
    out = {k: np.zeros_like(v) for k, v in parts.items()}
    for k in ('front', 'back', 'right', 'left'):
        v = parts[k]
        if rows_top:
            out[k][:rows_top] = v[:rows_top]
        if rows_bottom:
            out[k][-rows_bottom:] = v[-rows_bottom:]
    return out


def over(base, top):
    """top laid over base where top is painted."""
    out = base.copy()
    m = top[..., 3] > 0
    out[m] = top[m]
    return out


def narrow(parts):
    """The arm of a slim body: three pixels across and still four deep. One of the two middle columns goes."""
    out = {k: v for k, v in parts.items()}
    for k in ('front', 'back', 'top', 'bottom'):
        out[k] = np.delete(parts[k], 2, axis=1)
    return out


def hair(suit):
    """The locks and whiskers the painter laid on the head, for the layer that stands off it."""
    out = {k: np.zeros((8, 8, 4), np.uint8) for k in ('top', 'bottom', 'right', 'front', 'left', 'back')}
    for (face, x, y), rgb in getattr(suit, 'locks', {}).items():
        out[{'t': 'top', 'r': 'right', 'f': 'front', 'l': 'left', 'b': 'back'}[face]][y, x] = tuple(int(v) for v in rgb[:3]) + (255,)
    return out


def body(img, slim, grow=0.25):
    """Quads of a player in a skin, both layers, for the pictures. Front is -Z and the wearer's right is +X."""
    import armor
    tex = np.asarray(img, dtype=np.float32)
    w = 3 if slim else 4
    quads = []
    for x, y, z, sw, sh, sd, base, outer, out in (
            (-4, 24, -4, 8, 8, 8, (0, 0), (32, 0), 0.5), (-4, 12, -2, 8, 12, 4, (16, 16), (16, 32), grow),
            (4, 12, -2, w, 12, 4, (40, 16), (40, 32), grow), (-4 - w, 12, -2, w, 12, 4, (32, 48), (48, 48), grow),
            (0, 0, -2, 4, 12, 4, (0, 16), (0, 32), grow), (-4, 0, -2, 4, 12, 4, (16, 48), (0, 48), grow)):
        quads += armor._box(tex, x, y, z, sw, sh, sd, *base)
        quads += armor._box(tex, x, y, z, sw, sh, sd, *outer, out)
    return quads


def skin(name, suit=None, slim=False):
    body = np.asarray(Image.open(os.path.join(ASSETS, 'textures', 'entity', 'equipment', 'humanoid', 'mob', name + '.png')).convert('RGBA').resize((64, 32), Image.NEAREST))
    legs = np.asarray(Image.open(os.path.join(ASSETS, 'textures', 'entity', 'equipment', 'humanoid_leggings', 'mob', name + '.png')).convert('RGBA').resize((64, 32), Image.NEAREST))
    shown = np.concatenate([body[body[..., 3] > 0][:, :4], legs[legs[..., 3] > 0][:, :4]])
    fallback = np.median(shown, axis=0).astype(np.uint8) if len(shown) else np.array([90, 90, 90, 255], np.uint8)
    fallback[3] = 255
    out = np.zeros((64, 64, 4), np.uint8)
    head = box(body, (0, 0), (8, 8, 8))
    hat = box(body, (32, 0), (8, 8, 8))
    torso = box(body, (16, 16), (8, 12, 4))
    waist = box(legs, (16, 16), (8, 12, 4))
    arm = box(body, (40, 16), (4, 12, 4))
    leg = box(legs, (0, 16), (4, 12, 4))
    boot = box(body, (0, 16), (4, 12, 4))
    base = {
        'head': {k: solid(v, fallback) for k, v in head.items()},
        'body': {k: solid(over(waist[k], torso[k]), fallback) for k in torso},
        'arm_r': {k: solid(v, fallback) for k, v in arm.items()},
        'leg_r': {k: solid(over(leg[k], boot[k]) if not leg[k][..., 3].any() else leg[k], fallback) for k in leg},
    }
    outer = {
        'head': {k: over(hair(suit)[k], hat[k]) for k in hat},
        'body': band(base['body'], 1, 2),
        'arm_r': band(base['arm_r'], 0, 2),
        'leg_r': {k: over(np.zeros_like(boot[k]), boot[k]) if boot[k][..., 3].any() and leg[k][..., 3].any() else band(base['leg_r'], 0, 2)[k] for k in boot},
    }
    if slim:
        base['arm_r'], outer['arm_r'] = narrow(base['arm_r']), narrow(outer['arm_r'])
    base['arm_l'], outer['arm_l'] = mirror(base['arm_r']), mirror(outer['arm_r'])
    base['leg_l'], outer['leg_l'] = mirror(base['leg_r']), mirror(outer['leg_r'])
    for part, (b, o, size) in PARTS.items():
        w, h, d = size
        if slim and part.startswith('arm'):
            size = w, h, d = 3, h, d
        lay = faces(0, 0, w, h, d)
        put(out, b, size, {k: base[part][k] for k in lay})
        put(out, o, size, {k: lifted(outer[part][k]) for k in lay})
    return Image.fromarray(out, 'RGBA')


def write(name, suit):
    """The skin of one mob from the sheets already in the pack and the suit they were painted as."""
    import mob_builds
    import mob_looks
    os.makedirs(OUT, exist_ok=True)
    img = skin(name, suit, mob_builds.of(name, mob_looks.SUITS[name], suit)['slim'])
    img.save(os.path.join(OUT, name + '.png'), optimize=True)
    return img
