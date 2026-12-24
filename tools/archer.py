"""The kneeling archer of E11, The Terracotta Army: the one figure the whole copy is made of.

He is six blocks high and is drawn as three block models standing in one column: the legs, the body and the head. The head is drawn
in four turns of 22.5 degrees and the game turns each of those by quarters, so it can look sixteen ways. One painted sheet holds
every face that can be seen. A face nobody can see is left out, because thousands of him are in view at once.

Everything here is measured the way he sees it, in sixteenths of a block: r to his right, u up and f the way he faces, from the
middle of the square he kneels on. In the world he faces west.

    python tools/archer.py <picture.png>     draws him from eight sides without writing anything
"""

import math
import sys

import numpy as np
from PIL import Image

TEXTURE = 'civilcraft:block/ranks_archer'
FELT = 'minecraft:block/green_wool'
# The height of the middle of the cell each part is drawn in. A model reaches one block out of its own cell and no further.
CELL = {'legs': 24, 'body': 56, 'head': 88}
TURNS = 4
# A face that shows less than this many texels of itself, all told, is left out.
SEEN = 2.2
SHEET = 256

# Corners as (x, y, z) picks from low or high, from the top left round to the bottom left as seen from outside.
SIDES = {
    'west': ([(0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)], (-1, 0, 0)),
    'east': ([(1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)], (1, 0, 0)),
    'north': ([(1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)], (0, 0, -1)),
    'south': ([(0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)], (0, 0, 1)),
    'up': ([(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)], (0, 1, 0)),
    'down': ([(0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0)], (0, -1, 0)),
}
NAMES = {'west': 'front', 'east': 'back', 'north': 'right', 'south': 'left', 'up': 'up', 'down': 'down'}


def rgb(text):
    return np.array([int(text[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


SKIN, SKIN_DARK, BLUSH = rgb('E6B08C'), rgb('B87A5C'), rgb('DE8E74')
HAIR = [rgb('17151B'), rgb('26232C'), rgb('3A3644')]
PLATE = [rgb('16141C'), rgb('2C2934'), rgb('423E4E'), rgb('625C70')]
RED = [rgb('7E1A1C'), rgb('B9292A'), rgb('D8443A'), rgb('EE6E56')]
GREEN = [rgb('17543E'), rgb('23795A'), rgb('32997A'), rgb('5ABB98')]
PURPLE = [rgb('46225E'), rgb('66368A'), rgb('8650AC'), rgb('A878CA')]
SHOE = [rgb('17141A'), rgb('2B2730'), rgb('423C48')]
CLAY = [rgb('8C5A42'), rgb('B07A5A'), rgb('CC9672')]
BRONZE = [rgb('6E4A1C'), rgb('A8772E'), rgb('D8A94C'), rgb('F4D88A')]
WHITE = rgb('F2EADA')


class Box:
    """One box of the figure. pitch leans its top forward, yaw turns it to his right and roll leans its top to his right."""

    def __init__(self, part, r0, r1, u0, u1, f0, f1, paint, pitch=0, yaw=0, roll=0, about=None, **how):
        self.part, self.paint, self.how = part, paint, how
        self.lo = np.array([8 - f1, u0, 8 - r1], dtype=float)
        self.hi = np.array([8 - f0, u1, 8 - r0], dtype=float)
        self.angles = (-roll, -yaw, pitch)
        r, u, f = about if about else ((r0 + r1) / 2, (u0 + u1) / 2, (f0 + f1) / 2)
        self.origin = np.array([8 - f, u, 8 - r], dtype=float)
        self.turn = turned(*self.angles)

    def place(self, points):
        return (points - self.origin) @ self.turn.T + self.origin

    def inside(self, points, slack=0.0):
        local = (points - self.origin) @ self.turn + self.origin
        return np.all((local > self.lo - slack) & (local < self.hi + slack), axis=-1)


def turned(x, y, z):
    """The game turns a model element about x first, then y, then z."""
    a, b, c = (math.radians(v) for v in (x, y, z))
    rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return rz @ ry @ rx


# what he is made of

def figure():
    boxes = []

    def b(part, *numbers, **how):
        boxes.append(Box(part, *numbers, **how))

    # The right leg kneels: the shin along the ground, the foot up on its toes and the thigh sloping from the hip to the knee.
    b('legs', 4.5, 14.5, 1, 10, -13, 14, trouser)
    b('legs', 3.5, 15.5, 1, 13, 8, 19, trouser)
    b('legs', 4, 15, 1, 15, -20, -14, shoe, sole=True)
    b('legs', 3.5, 15.5, 1, 5, -23, -14, shoe)
    b('legs', 3, 16.5, 11, 24, -9, 18, robe, pitch=40, hem='front')
    # The left leg stands: the foot flat, the shin upright and the thigh level.
    b('legs', -15.5, -4.5, 1, 7, 2, 19, shoe)
    b('legs', -15, -5, 4, 9, 17, 22, shoe, pitch=-14)
    b('legs', -14.5, -5.5, 6, 30, 4.5, 14, trouser, ties=True)
    b('legs', -15, -5, 24, 36.5, 13, 18.5, trouser)
    b('legs', -16, -4, 24.5, 38, -8, 14.5, robe, hem='front')
    # The robe hangs between the knees, over the outside of each leg and down behind him.
    b('legs', -5, 4.5, 11, 36, 1, 10, robe, hem='down')
    b('legs', -18, -15.5, 15, 37, -11, 9, robe, roll=6, hem='down')
    b('legs', 15, 17.5, 14, 36, -13, 5, robe, roll=-6, hem='down')
    b('legs', -16, 16, 13, 36, -17, -8, robe, pitch=9, hem='down')
    # The skirt of the armour, in two flaps over the thighs.
    b('legs', -15, 15.5, 33, 41, -11, 11, plates, edge=True)

    b('body', -13, 13, 38, 50, -8.5, 8.5, plates)
    b('body', -14, 14, 46, 49.5, -9.5, 9.5, sash)
    b('body', -2.5, 2.5, 45, 50.5, 9.5, 11, bronze)
    b('body', -14, 14, 49.5, 68, -8.5, 9, plates)
    b('body', -10.5, 10.5, 51, 66, 9, 10.8, plates)
    b('body', -10.5, 10.5, 51, 66, -10.3, -8.5, plates)
    b('body', -15, 15, 66, 70.5, -6.5, 7, plates)
    # The scarf, wound twice and knotted at the throat.
    b('body', -9.5, 9.5, 68.5, 74, -8.5, 9.5, scarf)
    b('body', -7.5, 7.5, 73, 76, -6.5, 7.5, scarf)
    b('body', -4, 3, 64, 71, 9, 12.5, scarf)
    b('body', -7, -3, 56.5, 66, 10, 12.2, scarf, roll=14)
    # The guards on the shoulders stand off the arms.
    b('body', 12.5, 20.5, 53, 70, -8, 8.5, plates, roll=-11, edge=True)
    b('body', -20.5, -12.5, 53, 70, -8, 8.5, plates, roll=11, edge=True)
    # The right arm hangs from the shoulder and bends forward at the elbow. The left one crosses the chest above it.
    b('body', 14, 22.5, 43, 58, -9, 1, robe, across=True)
    b('body', 13.5, 22.5, 42, 51.5, -7, 10, robe, yaw=-9, across=True)
    b('body', 11.5, 21, 41.5, 52, 7.5, 12, cuff, yaw=-9)
    b('body', -22.5, -14, 50, 60, -5, 8, robe, across=True)
    b('body', -18.75, 9.25, 54, 63.5, 7.25, 16.75, robe, yaw=-19, across=True)
    b('body', 2.5, 7.5, 53.5, 64, 11, 21, cuff, yaw=-19)
    # Two fists, one over the other, each closed round a bow that nobody made.
    for low, palm in ((43, (11.5, 19, 11.5, 14.5)), (55, (7.5, 13, 13.5, 20))):
        high = low + 8
        b('body', palm[0], palm[1], low, high, palm[2], palm[3], hand)
        b('body', 17, 19.5, low, high, 13.5, 20.5, hand)
        b('body', 11.5, 19.5, low, high, 18.2, 21, hand)
        b('body', 11, 14, high - 3.5, high + 0.6, 13.5, 19.5, hand)

    # The neck, the face and the hair. This part turns, so nothing in it may lean on the parts under it.
    b('head', -4.5, 4.5, 69, 76, -4.5, 4.5, skin)
    b('head', -8.5, 8.5, 75.5, 95, -8, 8, face)
    b('head', -1.5, 1.5, 81.5, 87.5, 8, 10.4, skin, nose=True)
    b('head', -1.5, 1.5, 74, 77.5, 7, 9, hair)
    b('head', 8.5, 10, 81, 88, -3.5, 1, skin)
    b('head', -10, -8.5, 81, 88, -3.5, 1, skin)
    b('head', -9.4, 9.4, 92.6, 97.2, -9.2, 8.8, hair)
    b('head', -9.4, 9.4, 79, 92.6, -9.2, -3.5, hair)
    b('head', 8.5, 9.4, 84, 92.6, -3.5, 3, hair)
    b('head', -9.4, -8.5, 84, 92.6, -3.5, 3, hair)
    b('head', -7, 7, 97.2, 99, -7.5, 6, hair)
    # The topknot sits on the left of his head and the plait is laid flat up the back.
    b('head', -9.2, 0, 98, 101, -5, 3.5, ribbon)
    b('head', -9.8, 0.3, 101, 108, -5.8, 4.3, hair, bun=True)
    b('head', -8, -1.5, 108, 110, -4, 2.5, hair, bun=True)
    b('head', -10.6, -9.4, 88, 100, -3.6, -0.6, ribbon)
    b('head', -3, 3, 80, 98, -11, -9.2, plait)
    b('head', -4, 4, 78, 81, -11.6, -9, ribbon)
    return boxes


# how it is painted

class Spot:
    """The texels of one face: where each lies on him (r, u, f), and how far it is from the face's left and top edges."""

    def __init__(self, box, side, w, h, seed):
        corners, _ = SIDES[side]
        pick = (box.lo, box.hi)
        top_left, top_right, _, bottom_left = [np.array([pick[c[i]][i] for i in range(3)]) for c in corners]
        self.width, self.height = np.linalg.norm(top_right - top_left), np.linalg.norm(bottom_left - top_left)
        self.x, self.y = np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)
        points = top_left + np.minimum(self.x / self.width, 1)[..., None] * (top_right - top_left) + np.minimum(self.y / self.height, 1)[..., None] * (bottom_left - top_left)
        self.points, self.box, self.how = points, box, box.how
        self.f, self.u, self.r = 8 - points[..., 0], points[..., 1], 8 - points[..., 2]
        self.face, self.w, self.h = NAMES[side], w, h
        self.random = np.random.RandomState(seed)
        # The coordinate that runs round him on an upright face.
        self.round = self.f if self.face in ('left', 'right') else self.r

    def noise(self, amount):
        return self.random.uniform(-amount, amount, (self.h, self.w))[..., None]

    def lines(self, position, step, salt=0):
        """Folds: 0 in the crease to 1 on the ridge, across a coordinate, never quite evenly."""
        wave = np.sin(position * 2 * math.pi / step + 1.7 * np.sin(position * 0.31 + salt) + salt)
        return (wave + 1) / 2


def banded(value, tones, limits):
    out = np.empty(value.shape + (3,))
    out[:] = tones[0]
    for tone, limit in zip(tones[1:], limits):
        out[value >= limit] = tone
    return out


def cloth(s, tones, step, across):
    along = s.u if across or s.face in ('up', 'down') else s.round
    if s.face in ('up', 'down'):
        along = s.f
    drift = s.r * 0.35 if across else s.u * 0.12
    value = s.lines(along + drift, step, len(s.how) + s.box.lo[0])
    return banded(value, tones, (0.16, 0.42, 0.9)) + s.noise(5)


def robe(s):
    image = cloth(s, GREEN, 6.5, s.how.get('across'))
    hem = s.how.get('hem')
    edge = None
    if hem == 'down' and s.face not in ('up', 'down'):
        edge = s.height - s.y
    elif hem == 'front':
        edge = s.box.how['front'] - s.f if s.face != 'front' else np.zeros_like(s.f)
    if edge is not None:
        band = edge < 4
        image[band] = RED[1]
        image[(edge >= 1) & (edge < 3) & (np.floor(s.round + 100) % 4 < 2)] = BRONZE[2]
        image[(edge >= 4) & (edge < 5)] = GREEN[0]
    return image


def trouser(s):
    image = cloth(s, PURPLE, 5.0, True)
    if s.how.get('ties') and s.face not in ('up', 'down'):
        for low in (8, 22.5):
            image[(s.u >= low) & (s.u < low + 2)] = RED[2]
            image[(s.u >= low - 1) & (s.u < low)] = PURPLE[0]
    return image


def scarf(s):
    value = s.lines(s.u * 1.0 + s.round * 0.45, 4.2, 0.6)
    return banded(value, RED, (0.2, 0.45, 0.92)) + s.noise(5)


def ribbon(s):
    return banded(s.lines(s.u + s.round * 0.6, 3.4), RED[1:], (0.4, 0.85)) + s.noise(4)


def sash(s):
    image = banded(s.lines(s.u + s.round * 0.1, 3.5), RED, (0.1, 0.35, 0.95)) + s.noise(4)
    return image


def cuff(s):
    image = np.empty((s.h, s.w, 3))
    image[:] = RED[1]
    along = s.f if s.face in ('left', 'right', 'up', 'down') else s.r
    image[(np.floor(along + 100) % 4 < 2) & (np.floor(s.u + s.r + 100) % 4 < 2)] = BRONZE[2]
    if s.face in ('front', 'back'):
        image[:] = RED[0]
    return image + s.noise(4)


def plates(s):
    """Rows of small lacquered plates, each laced to the next with red cord. The upper row lies over the lower."""
    if s.face in ('up', 'down'):
        image = np.empty((s.h, s.w, 3))
        image[:] = PLATE[2]
        image[(np.floor(s.r + 100) % 4 < 1)] = PLATE[1]
        return image + s.noise(4)
    row = np.floor((s.height - s.y) / 4)
    inner = np.floor(s.height - s.y) % 4
    across = np.floor(s.round + 200 + (row % 2) * 2) % 4
    image = np.empty((s.h, s.w, 3))
    image[:] = PLATE[1]
    image[inner == 3] = PLATE[2]
    image[(inner == 3) & (across == 1)] = PLATE[3]
    image[across == 0] = PLATE[0]
    image[inner == 0] = PLATE[0]
    image[(across == 2) & ((inner == 1) | (inner == 2))] = RED[2]
    image[(across == 2) & (inner == 3)] = RED[1]
    if s.how.get('edge'):
        image[s.y > s.height - 1.6] = PURPLE[2]
        image[(s.y > s.height - 2.6) & (s.y <= s.height - 1.6)] = PLATE[0]
        image[(s.x < 1.2) | (s.x > s.width - 1.2)] = PURPLE[1]
    return image + s.noise(3)


def bronze(s):
    image = np.empty((s.h, s.w, 3))
    image[:] = BRONZE[2]
    image[s.y < 1] = BRONZE[3]
    image[s.y > s.height - 1] = BRONZE[1]
    return image


def shoe(s):
    image = banded(s.lines(s.u * 0.8 + s.f * 0.1, 7), SHOE, (0.3, 0.9)) + s.noise(3)
    if s.how.get('sole') and s.face == 'back':
        # The sole of the foot he kneels on, stitched all over with dots.
        image[:] = CLAY[1]
        image[(np.floor(s.x) % 3 == 1) & (np.floor(s.y) % 3 == 1)] = CLAY[0]
        image[(s.x < 1) | (s.x > s.width - 1) | (s.y < 1)] = SHOE[1]
        image = image + s.noise(6)
    elif s.face not in ('up', 'down', 'back'):
        image[(s.u >= 1) & (s.u < 2)] = CLAY[1]
    return image


def skin(s):
    image = np.empty((s.h, s.w, 3))
    image[:] = SKIN
    if s.how.get('nose') and s.face in ('left', 'right'):
        image = SKIN * 0.9 + image * 0.1
    return image + s.noise(4)


def hand(s):
    image = np.empty((s.h, s.w, 3))
    image[:] = SKIN
    if s.face not in ('up', 'down'):
        image[np.floor(s.u - s.box.lo[1] + 0.01) % 2 == 1] = SKIN * 0.8
    return image + s.noise(4)


def hair(s):
    if s.how.get('bun'):
        value = s.lines(s.u * 0.9 + s.round * 0.5, 3.3, 1.1)
    elif s.face in ('up', 'down'):
        value = s.lines(s.r, 2.9, 0.4)
    else:
        value = s.lines(s.round, 2.9, 0.4)
    return banded(value, HAIR, (0.35, 0.85)) + s.noise(3)


def plait(s):
    """Three strands laid over each other."""
    if s.face != 'back':
        return hair(s)
    image = np.empty((s.h, s.w, 3))
    image[:] = HAIR[1]
    chevron = np.floor(s.u + np.abs(s.r) + 100) % 4
    image[chevron == 0] = HAIR[0]
    image[chevron == 2] = HAIR[2]
    image[np.abs(s.r) > 2.4] = HAIR[0]
    return image


def face(s):
    image = np.empty((s.h, s.w, 3))
    image[:] = SKIN
    image += s.noise(3)
    if s.face != 'front':
        image[s.u < 78] = SKIN * 0.86
        return image
    # Drawn in whole texels, mirrored about the nose: how far out from the middle and how far down from the crown.
    out, down = np.abs(np.arange(s.w) + 0.5 - s.w / 2), np.arange(s.h)
    side = np.where(np.arange(s.w) + 0.5 < s.w / 2, 1, -1)

    def dab(row, near, far, colour, only=0):
        columns = (out >= near) & (out < far) & ((only == 0) | (side == only))
        image[down == row, :] = np.where(columns[None, :, None], colour, image[down == row, :])

    for row in (2, 3, 4):
        dab(row, 0, 9, SKIN * 1.05)
    dab(5, 3, 7, HAIR[1])
    dab(6, 1.5, 4, HAIR[1])
    dab(6, 7, 8, HAIR[1])
    dab(7, 2, 7.6, SKIN * 0.84)
    # The lid is a heavy line and the eye under it looks straight ahead.
    dab(8, 1.6, 7.6, HAIR[0])
    dab(9, 2, 7, WHITE)
    dab(10, 2, 7, WHITE)
    for row in (9, 10):
        dab(row, 3, 6, HAIR[0])
    dab(9, 4, 5, WHITE)
    dab(11, 2.5, 6.5, SKIN_DARK)
    dab(12, 5, 7.6, SKIN * 0.4 + BLUSH * 0.6)
    dab(13, 4.5, 7.6, BLUSH)
    dab(14, 0, 1.6, SKIN_DARK)
    dab(15, 0.6, 5, HAIR[1])
    dab(16, 4, 6, HAIR[1])
    dab(16, 0, 3, rgb('8E3A36'))
    dab(17, 0, 2.2, rgb('C8645A'))
    dab(18, 0, 1.6, HAIR[1])
    return image


# which faces can be seen, how dark the corners are and where each goes on the sheet

def rays(count=72):
    """Directions over half a ball, more of them near its top."""
    steps = np.arange(count) + 0.5
    height, angle = np.sqrt(1 - steps / count), steps * math.pi * (1 + 5 ** 0.5)
    wide = np.sqrt(1 - height ** 2)
    return np.stack([wide * np.cos(angle), wide * np.sin(angle), height], axis=1)


def basis(normal):
    other = np.array([0, 1, 0.0]) if abs(normal[1]) < 0.9 else np.array([1.0, 0, 0])
    across = np.cross(other, normal)
    across /= np.linalg.norm(across)
    return np.stack([across, np.cross(normal, across), normal])


def shade(points, normal, boxes, far=16.0):
    """How much of the sky over each point is hidden by the rest of him, from 0 to 1, and the share of it that is open to the end."""
    ways = rays() @ basis(normal)
    hidden = np.zeros((len(points), len(ways)))
    shut = np.zeros((len(points), len(ways)), dtype=bool)
    start = points + normal * 0.25
    for box in boxes:
        local = (start - box.origin) @ box.turn + box.origin
        along = ways @ box.turn
        along = np.where(np.abs(along) < 1e-6, 1e-6, along)
        near = (box.lo - local)[:, None, :] / along[None]
        away = (box.hi - local)[:, None, :] / along[None]
        enter, leave = np.minimum(near, away).max(axis=2), np.maximum(near, away).min(axis=2)
        met = leave > np.maximum(enter, 0)
        shut |= met
        hidden = np.maximum(hidden, np.where(met & (enter < far), 1 - np.clip(enter, 0, far) / far * 0.75, 0))
    down = ways[:, 1] < -0.05
    drop = np.where(down, (start[:, 1:2] - 1) / np.maximum(-ways[:, 1], 0.05)[None], 1e9)
    hidden = np.maximum(hidden, np.where(down[None] & (drop < far), 1 - np.clip(drop, 0, far) / far * 0.75, 0))
    shut |= ways[:, 1] < -0.55
    return hidden.mean(axis=1), 1 - shut.mean(axis=1)


class Skin:
    """Every face of the figure that can be seen, painted, and the sheet they are laid out on."""

    def __init__(self, boxes):
        self.boxes, self.faces = boxes, []
        for box in boxes:
            if box.how.get('hem') == 'front':
                box.how['front'] = 8 - box.lo[0]
        for index, box in enumerate(boxes):
            others = [b for b in boxes if b is not box and ((b.part == 'head') == (box.part == 'head') or b.part != 'head' and box.how.get('neck'))]
            for number, side in enumerate(SIDES):
                corners, normal = SIDES[side]
                pick = (box.lo, box.hi)
                square = np.array([[pick[c[i]][i] for i in range(3)] for c in corners])
                width, height = np.linalg.norm(square[1] - square[0]), np.linalg.norm(square[3] - square[0])
                w, h = max(1, math.ceil(width - 0.05)), max(1, math.ceil(height - 0.05))
                spot = Spot(box, side, w, h, index * 10 + number)
                facing = box.turn @ np.array(normal, dtype=float)
                points = box.place(spot.points.reshape(-1, 3))
                outside = points + facing * 0.3
                covered = np.zeros(len(points), dtype=bool)
                for other in others:
                    covered |= other.inside(outside, 0.02)
                covered |= outside[:, 1] < 1
                if covered.all() or facing[1] < -0.9 and points[:, 1].max() < 8:
                    continue
                dark, open_ = shade(points, facing, others)
                if (open_ * ~covered).sum() < SEEN:
                    continue
                dark = dark.reshape(h, w)
                image = box.paint(spot)
                image = image * (1 - 0.62 * np.clip(dark - 0.04, 0, 1))[..., None]
                if box.paint not in (face, plait) and h > 3 and side not in ('up', 'down'):
                    image[0] *= 1.10
                self.faces.append({'box': box, 'side': side, 'corners': box.place(square), 'normal': facing, 'image': np.clip(image, 0, 255),
                                   'w': w, 'h': h, 'width': min(width, w), 'height': min(height, h)})
        self.pack()

    def pack(self):
        """Lays the faces out on the sheet, the same stuff side by side, so that colours far away blur into their own kind."""
        order = sorted(self.faces, key=lambda one: (one['box'].paint.__name__, -one['h'], -one['w']))
        floor, spots = np.zeros(SHEET, dtype=int), []
        for one in order:
            # As high up as it goes, and as far left as that is possible.
            resting = [floor[x:x + one['w']].max() for x in range(SHEET - one['w'] + 1)]
            left = int(np.argmin(resting))
            spots.append((left, resting[left]))
            floor[left:left + one['w']] = resting[left] + one['h']
        if floor.max() > SHEET:
            raise SystemExit('the archer does not fit on his sheet')
        sheet = np.zeros((SHEET, SHEET, 3))
        sheet[:] = PLATE[1]
        for one, (left, top) in zip(order, spots):
            sheet[top:top + one['h'], left:left + one['w']] = one['image']
            one['uv'] = (left, top, left + one['width'], top + one['height'])
        self.used = floor.max()
        self.sheet = Image.fromarray(np.clip(sheet, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')

    def quads(self, part=None, head=0.0, scale=1.0):
        """For the previewer: corners, texels, texture and normal of every face, the head turned to his right by some degrees."""
        texture = np.asarray(self.sheet, dtype=np.float32)
        turn, neck = turned(0, -head, 0), np.array([8.0, 0, 8.0])
        out = []
        for one in self.faces:
            if part and one['box'].part != part:
                continue
            points, normal = one['corners'], one['normal']
            if one['box'].part == 'head' and head:
                points, normal = (points - neck) @ turn.T + neck, turn @ normal
            u1, v1, u2, v2 = one['uv']
            out.append((points * scale, np.array([[u1, v1], [u2, v1], [u2, v2], [u1, v2]]), texture, normal))
        return out

    # the models

    def elements(self, part, turn=0.0, scale=1.0, lift=None):
        """The boxes of a part as model elements, in the cell the part is drawn in. The turn is to his right, about the neck."""
        down = CELL[part] - 8 if lift is None else lift
        made = []
        for box in self.boxes:
            faces = [one for one in self.faces if one['box'] is box]
            if box.part != part or not faces:
                continue
            lo, hi, origin, angles = box.lo.copy(), box.hi.copy(), box.origin.copy(), box.angles
            if turn:
                neck = np.array([8.0, origin[1], 8.0])
                spin = turned(0, -turn, 0)
                if any(angles):
                    # One element has one turning point, so a leaning box is moved to where the neck would have carried it.
                    whole = spin @ box.turn
                    goal = spin @ (origin - neck) + neck
                    angles = tuple(math.degrees(v) for v in angles_of(whole))
                    lo, hi, origin = lo + goal - origin, hi + goal - origin, goal
                else:
                    angles, origin = (0, -turn, 0), neck
            element = {'from': clean((lo - [8, down, 8]) * scale + [8, 0, 8]), 'to': clean((hi - [8, down, 8]) * scale + [8, 0, 8])}
            if any(abs(a) > 1e-6 for a in angles):
                rotation = {'origin': clean((origin - [8, down, 8]) * scale + [8, 0, 8])}
                turned_axes = [i for i, a in enumerate(angles) if abs(a) > 1e-6]
                if len(turned_axes) == 1:
                    rotation.update(axis='xyz'[turned_axes[0]], angle=round(float(angles[turned_axes[0]]), 3))
                else:
                    rotation.update({axis: round(float(a), 3) for axis, a in zip('xyz', angles)})
                element['rotation'] = rotation
            element['faces'] = {one['side']: {'uv': [round(v * 16.0 / SHEET, 4) for v in one['uv']], 'texture': '#figure'} for one in faces}
            made.append(element)
        return made

    def model(self, elements, felt=False):
        textures = {'figure': TEXTURE, 'particle': 'minecraft:block/terracotta'}
        if felt:
            textures['felt'] = FELT
        return {'ambientocclusion': False, 'textures': textures, 'elements': elements}

    def models(self):
        """Every block model by name: legs, body, the head in four turns and the whole of him one block high."""
        felt = []
        for x in (-16, 0, 16):
            for z in (-16, 0, 16):
                side = {}
                for name, at in (('west', x == -16), ('east', x == 16), ('north', z == -16), ('south', z == 16)):
                    if at:
                        side[name] = {'uv': [0, 15, 16, 16], 'texture': '#felt'}
                felt.append({'from': [x, -16, z], 'to': [x + 16, -15, z + 16], 'faces': {'up': {'uv': [0, 0, 16, 16], 'texture': '#felt'}, **side}})
        out = {'ranks_archer': self.model(felt + self.elements('legs'), True), 'ranks_archer_body': self.model(self.elements('body'))}
        for step in range(TURNS):
            out['ranks_archer_head' + ('_%d' % step if step else '')] = self.model(self.elements('head', step * 90.0 / TURNS))
        small = []
        for part in ('legs', 'body', 'head'):
            small += self.elements(part, scale=1 / 6.0, lift=0)
        pad = {'from': [0, 0, 0], 'to': [16, 0.2, 16], 'faces': {name: {'uv': [0, 0, 16, 16] if name == 'up' else [0, 15, 16, 16], 'texture': '#felt'}
                                                                for name in ('up', 'north', 'south', 'east', 'west')}}
        out['ranks_bookend'] = self.model([pad] + small, True)
        return out


def angles_of(m):
    """The turns about x, y and z that make a matrix, in the order the game applies them."""
    y = math.asin(max(-1.0, min(1.0, -m[2][0])))
    return math.atan2(m[2][1], m[2][2]), y, math.atan2(m[1][0], m[0][0])


def clean(point):
    values = [round(float(v), 3) for v in point]
    if min(values) < -16 or max(values) > 32:
        raise SystemExit('a box of the archer reaches out of what a model may hold: %s' % values)
    return values


_made = None


def archer():
    """The painted figure, made once."""
    global _made
    if _made is None:
        _made = Skin(figure())
    return _made


def picture(skin_, views, size=420, head=0.0):
    """Him from several sides, as (yaw, pitch) in degrees. Yaw 0 looks him in the face."""
    import preview
    felt = Image.new('RGBA', (16, 16), (84, 109, 27, 255))
    ground = np.asarray(felt, dtype=np.float32)
    square = np.array([[-16, 1, -16], [32, 1, -16], [32, 1, 32], [-16, 1, 32]], dtype=float)
    base = (square, np.array([[0, 0], [16, 0], [16, 16], [0, 16]], dtype=float), ground, np.array([0, 1.0, 0]))
    shots = []
    for yaw, pitch in views:
        matrix = preview.rot('x', pitch) @ preview.rot('y', yaw + 90)
        shots.append(preview.render(skin_.quads(head=head) + [base], matrix, size=size, scale=size / 125.0, center=(8, 54, 8)))
    return preview.sheet(shots, 4)


if __name__ == '__main__':
    him = archer()
    print('%d boxes, %d faces, sheet %d' % (len(him.boxes), len(him.faces), SHEET))
    target = sys.argv[1] if len(sys.argv) > 1 else 'archer.png'
    picture(him, ((0, 8), (-35, 12), (-90, 8), (-145, 12), (180, 8), (145, 12), (90, 8), (35, 12))).convert('RGB').save(target)
    him.sheet.save(target.replace('.png', '_sheet.png'))
