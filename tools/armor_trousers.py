"""Leggings icons drawn by hand for the sets whose worn legs are too plain for armor_icons.py to sample from (a set's legs of one or two
colours leave the inventory icon a vanilla pair of dyed trousers with four dots on). Each of these paints the whole pair, so it reads
as that set's trousers: stone courses bound with twine, ripples spreading from the belt, brass chimes hanging from it, a pinstriped suit
with a signature across the hip, legs caked in mud. The icon is drawn over the vanilla leather leggings and covers them, outline and all.

    icon(name) -> a 16 by 16 RGBA image, or None when the set has no drawing here
"""

import hashlib
import math

from PIL import Image

# The vanilla leggings icon: the belt and hips from row 2 to 6, then two legs to row 13.
SHAPE = {y: range(4, 12) if y == 2 else range(3, 13) if y < 7 else list(range(3, 7)) + list(range(9, 13)) for y in range(2, 14)}


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def _pick(*key, count=2):
    return int(hashlib.md5('|'.join(map(str, key)).encode()).hexdigest()[:8], 16) % count


class Pair:
    def __init__(self):
        self.px = {(x, y): None for y, xs in SHAPE.items() for x in xs}

    def put(self, x, y, colour):
        if (x, y) in self.px:
            self.px[x, y] = _rgb(colour) if isinstance(colour, str) else colour

    def fill(self, x0, y0, x1, y1, colour):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, colour)

    def image(self):
        out = Image.new('RGBA', (16, 16))
        for (x, y), c in self.px.items():
            edge = any((x + dx, y + dy) not in self.px for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            c = c or (90, 90, 90)
            out.putpixel((x, y), (_mix(c, (8, 6, 14), 0.5) if edge else c) + (255,))
        return out


def _fieldstone(p):
    stones = ('8F9296', 'A2A6AA', '70757B', 'B9BBBC')
    p.fill(3, 2, 12, 13, '4D5258')
    for y in range(4, 14):
        course, row = divmod(y - 4, 2)
        for x in range(3, 13):
            if (x in (7, 8) and y >= 7):
                continue
            wide = (x + (2 if course % 2 else 0) + (course % 3)) // 3
            tone = stones[_pick('stone', wide, course, count=4)]
            if row == 0:
                p.put(x, y, _mix(_rgb(tone), (255, 255, 255), 0.18))
            else:
                p.put(x, y, _mix(_rgb(tone), (20, 22, 26), 0.28))
            if (x + (2 if course % 2 else 0) + (course % 3)) % 3 == 0 and x > 3:
                p.put(x, y, '3D4146')
    for x in range(3, 13):
        p.put(x, 2, 'B49A68')
        p.put(x, 3, '8A7048' if x % 2 else 'A8905E')
    p.fill(7, 3, 8, 4, '5E4A2C')
    p.put(7, 5, 'A8905E')
    p.put(8, 5, 'A8905E')
    for x in list(range(3, 7)) + list(range(9, 13)):
        p.put(x, 12, 'A8905E' if x % 2 else '8A7048')
        p.put(x, 13, '3D4146')


def _echo(p):
    p.fill(3, 2, 12, 13, '094D5A')
    p.fill(4, 2, 11, 2, '0B181D')
    for x in range(4, 12):
        p.put(x, 3, '0D1B21')
    p.fill(7, 2, 8, 3, 'A3BAC0')
    for x in range(3, 13):
        for y in range(4, 7):
            d = math.hypot(x - 7.5, y - 2.5)
            for r, c in ((2.6, 'A3BAC0'), (4.4, '8FA4A9'), (6.2, '5E8C98')):
                if abs(d - r) < 0.55:
                    p.put(x, y, c)
    for cx in (4.5, 10.5):
        for r, c in ((1.4, 'A3BAC0'), (3.0, '8FA4A9'), (4.6, '5E8C98'), (6.2, '3F7482')):
            for x in range(int(cx - 1.5), int(cx + 2.5)):
                y = round(6.0 + math.sqrt(max(0.0, r * r - (x + 0.5 - cx) ** 2 * 0.9)))
                if y >= 7:
                    p.put(x, y, c)
    for y in range(7, 14):
        p.put(3 if y % 2 else 4, y, '073845')
        p.put(12 if y % 2 else 11, y, '073845')
    for x in list(range(3, 7)) + list(range(9, 13)):
        p.put(x, 13, '0B181D')


def _chime(p):
    p.fill(3, 2, 12, 13, 'C49AF6')
    for x in range(3, 13):
        for y in range(4, 14):
            if x in (7, 8) and y >= 7:
                continue
            if (x + (y // 5)) % 3 == 0:
                p.put(x, y, 'AC88D8')
            elif (x + (y // 5)) % 3 == 1 and y % 4 == 0:
                p.put(x, y, 'D5BEE0')
    p.fill(4, 2, 11, 2, 'D8844C')
    p.fill(3, 3, 12, 3, '7D4121')
    for x in range(3, 13, 2):
        p.put(x, 2, 'FFC48E')
    for x, n in ((4, 3), (6, 2), (9, 3), (11, 2)):
        for i in range(n):
            p.put(x, 4 + i, 'FFC48E' if i < n - 1 else 'E0AC7D')
        p.put(x, 4 + n, '7D4121')
    for x in (4, 5, 10, 11):
        p.put(x, 9, 'F2D8FF')
        p.put(x, 10, 'F2D8FF')
    for x in list(range(3, 7)) + list(range(9, 13)):
        p.put(x, 13, '5A3092')
    for x in (4, 10):
        p.put(x, 12, 'D8844C')
        p.put(x, 13, '7D4121')
    p.put(7, 5, '5A3092')
    p.put(8, 5, '5A3092')
    p.put(7, 6, '4F2A80')
    p.put(8, 6, '4F2A80')


def _signatory(p):
    p.fill(3, 2, 12, 13, '3C6A50')
    for x in range(3, 13):
        for y in range(4, 14):
            if x in (7, 8) and y >= 7:
                continue
            if x % 4 == 0:
                p.put(x, y, '1A1A28')
            elif x % 4 == 1 and y % 2:
                p.put(x, y, '517D6A')
    for y in range(7, 13):
        p.put(5, y, '5C8E78')
        p.put(10, y, '5C8E78')
    p.fill(4, 2, 11, 3, '0A0A12')
    p.fill(7, 2, 8, 3, 'E8B03C')
    p.put(7, 2, 'FFE27A')
    p.put(8, 3, '9B6B20')
    for x, y in ((9, 5), (10, 4), (11, 5), (11, 6), (12, 5)):
        p.put(x, y, '090910')
    p.put(10, 6, '090910')
    p.put(4, 5, 'E8B03C')
    p.put(4, 4, 'FFE27A')
    p.put(3, 5, '9B6B20')
    for x in list(range(3, 7)) + list(range(9, 13)):
        p.put(x, 13, '090910')


def _mud(p):
    p.fill(3, 2, 12, 13, '8A6A4F')
    for x in range(3, 13):
        for y in range(3, 14):
            if x in (7, 8) and y >= 7:
                continue
            if (x * 3 + y * 5) % 7 == 0:
                p.put(x, y, '9D785A')
            elif (x * 5 + y * 3) % 11 == 0:
                p.put(x, y, '795944')
    p.fill(3, 2, 12, 2, 'B49A68')
    for x in range(4, 12, 2):
        p.put(x, 2, '8A7048')
    p.fill(7, 3, 8, 4, '795944')
    for x, top in ((3, 9), (4, 8), (5, 10), (6, 8), (9, 9), (10, 10), (11, 8), (12, 9)):
        for y in range(top, 14):
            p.put(x, y, '70513E' if (x + y) % 5 else '795944')
    for x, y in ((4, 4), (5, 5), (10, 4), (11, 6), (6, 6), (9, 5)):
        p.put(x, y, '70513E')
    for x, y in ((4, 7), (10, 7)):
        p.fill(x, y, x + 1, y + 1, 'D3C6BC')
        p.put(x + 1, y, 'BAAEA5')
    p.put(4, 11, 'BAAEA5')
    p.put(11, 12, 'BAAEA5')


DRAW = {'fieldstone': _fieldstone, 'echo': _echo, 'chime': _chime, 'signatory': _signatory, 'mud': _mud}


def icon(name):
    if name not in DRAW:
        return None
    p = Pair()
    DRAW[name](p)
    return p.image()
