"""Drawing in the frame of one front, for places that lay the same front many times or in four directions. Used by places_again and its neighbours."""

import math
import random

from craft import BACK, DIRS, LEFT, RIGHT, Craft

LETTERS = {'E': ('###', '#..', '##.', '#..', '###'), 'N': ('#.#', '###', '###', '#.#', '#.#'), 'I': ('###', '.#.', '.#.', '.#.', '###'), 'S': ('###', '#..', '###', '..#', '###'), '1': ('.#.', '##.', '.#.', '.#.', '###'),
           'M': ('#.#', '###', '#.#', '#.#', '#.#'), '?': ('###', '..#', '.##', '...', '.#.'), 'X': ('#.#', '#.#', '.#.', '#.#', '#.#'), 'L': ('#..', '#..', '#..', '#..', '###'), 'R': ('##.', '#.#', '##.', '#.#', '#.#')}


class Local:
    """a runs along the front to the right of somebody who looks out of it, y is up from the front's own floor and b goes in. In a block's
    states <out>, <in>, <right> and <left> are the ways of this front, <a> and <b> its axes."""

    def __init__(self, k: Craft, x, z, out, y=0):
        self.k, self.x, self.y, self.z, self.out = k, x, y, z, out
        self.right, self.left, self.back = RIGHT[out], LEFT[out], BACK[out]
        self.words = {'<out>': out, '<in>': self.back, '<right>': self.right, '<left>': self.left, '<a>': 'x' if DIRS[self.right][0] else 'z', '<b>': 'z' if DIRS[self.right][0] else 'x'}

    def at(self, a, b):
        rx, rz = DIRS[self.right]
        ix, iz = DIRS[self.back]
        return self.x + rx * a + ix * b, self.z + rz * a + iz * b

    def says(self, block):
        if isinstance(block, dict):
            return {self.says(n): w for n, w in block.items()}
        if isinstance(block, (list, tuple)):
            return [self.says(n) for n in block]
        if '<' in block:
            for word, way in self.words.items():
                block = block.replace(word, way)
        return block

    def set(self, a, y, b, block):
        x, z = self.at(a, b)
        self.k.set(x, self.y + y, z, self.says(block))
        return self

    def soft(self, a, y, b, block):
        x, z = self.at(a, b)
        self.k.soft(x, self.y + y, z, self.says(block))
        return self

    def fill(self, a0, y0, b0, a1, y1, b1, block):
        x0, z0 = self.at(a0, b0)
        x1, z1 = self.at(a1, b1)
        self.k.fill(x0, self.y + y0, z0, x1, self.y + y1, z1, self.says(block))
        return self

    def air(self, *box):
        return self.fill(*box, 'air')

    def ring(self, a0, y0, b0, a1, y1, b1, block):
        return self.fill(a0, y0, b0, a1, y1, b0, block).fill(a0, y0, b1, a1, y1, b1, block).fill(a0, y0, b0, a0, y1, b1, block).fill(a1, y0, b0, a1, y1, b1, block)

    def door(self, a, y, b, kind='spruce_door', opened=False, hinge='left'):
        for half in ('lower', 'upper'):
            self.set(a, y + (half == 'upper'), b, '%s[facing=<in>,half=%s,hinge=%s,open=%s]' % (kind, half, hinge, str(opened).lower()))
        return self

    def bed(self, a, y, b, way, colour='red'):
        """way is one of <in>, <out>, <left>, <right>: where the pillow is from the foot."""
        da, db = {'<in>': (0, 1), '<out>': (0, -1), '<right>': (1, 0), '<left>': (-1, 0)}[way]
        return self.set(a, y, b, '%s_bed[facing=%s,part=foot]' % (colour, way)).set(a + da, y, b + db, '%s_bed[facing=%s,part=head]' % (colour, way))

    def letter(self, a, y, b, sign, ink, size=1):
        """A letter three wide and five high that somebody outside can read. a is its right hand side for them, which is the low a, y its foot."""
        for r, row in enumerate(LETTERS[sign]):
            for i, c in enumerate(row):
                if c == '#':
                    for u in range(size):
                        for v in range(size):
                            self.set(a + (2 - i) * size + u, y + (4 - r) * size + v, b, ink)
        return self


def again(k, key):
    """Starts the dice again from a key, so the same thing comes out the same every time."""
    k.rng = random.Random(key)
    return k


def helix(k, cx, cz, r0, r1, y0, y1, slab, turn=0.0, per=None, rail=None, under=None):
    """A stair of half steps that winds round something at radius r0 to r1. per is how much it rises in a turn. rail is a post on its outer rim."""
    per = per or 8
    cells = {}
    for x in range(int(cx - r1) - 1, int(cx + r1) + 2):
        for z in range(int(cz - r1) - 1, int(cz + r1) + 2):
            d = math.hypot(x - cx, z - cz)
            if r0 - 0.35 <= d <= r1 + 0.35:
                a = (math.atan2(z - cz, x - cx) / math.tau + turn) % 1.0
                n = 0
                while y0 + (a + n) * per < y1:
                    h = int((a + n) * per * 2)
                    cells[(x, z, h)] = d
                    n += 1
    for (x, z, h), d in cells.items():
        y = y0 + h // 2
        for j in range(1, 4):
            if k.get(x, y + j, z):
                k.set(x, y + j, z, 'air')
        k.set(x, y, z, '%s[type=%s]' % (slab, 'top' if h % 2 else 'bottom'))
        if under and h % 2 == 0:
            k.set(x, y - 1, z, under)
    if rail:
        for (x, z, h), d in cells.items():
            if d > r1 - 0.65 and h % 4 == 0:
                k.soft(x, y0 + h // 2 + 1, z, rail)
    return k
