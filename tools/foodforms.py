"""The icons of the copies' foods and drinks (Copy.food in copykit.py). Every food has a drawing of its own, picked by what the food is:
a teabag is a teabag, a biscuit tin a tin, a sandwich a sandwich. Each is a few lines of the small drawing kit below, so the light always
comes from the top left. The digits 1 to 5 are the food's own colour, 1 light to 5 dark ('m' shades a shape in them). The letters are the
three extra colours the copy file gives the food: a is usually the light or the topping, b the dark or a second material and c a small
third thing. copykit.Copy.food falls back to its old twelve shapes only for a name that has no drawing here."""
import math


class Canvas:
    def __init__(self):
        self.px = {}

    def p(self, x, y, k):
        if 0 <= x < 16 and 0 <= y < 16:
            self.px[x, y] = k
        return self

    def pts(self, k, *at):
        for x, y in at:
            self.p(x, y, k)
        return self

    def box(self, x0, y0, x1, y1, k='m', lean=0.0):
        """A block, shaded like a cylinder when k is 'm' (light left, dark right) or flat in k."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                t = (x - x0) / max(1, x1 - x0)
                self.p(x, y, k if k != 'm' else '11223345'[min(7, int((t + lean) * 8))] if x1 > x0 else '2')
        return self

    def flat(self, x0, y0, x1, y1, k):
        return self.box(x0, y0, x1, y1, k)

    def ell(self, cx, cy, rx, ry, k='m', cut=None):
        """A filled ellipse about (cx, cy) in pixel units, lit from the top left when k is 'm'."""
        for y in range(16):
            for x in range(16):
                nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                if nx * nx + ny * ny <= 1.0 and (cut is None or not cut(x, y)):
                    if k == 'm':
                        d = -(nx * 0.6 + ny * 0.8) * 0.9
                        self.p(x, y, str(max(1, min(5, round(3 - 2 * d)))))
                    else:
                        self.p(x, y, k)
        return self

    def line(self, x0, y0, x1, y1, k):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.p(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), k)
        return self

    def poly(self, points, k):
        """A polygon, flat in k or shaded left to right when k is 'm'."""
        lo, hi = min(x for x, _ in points), max(x for x, _ in points)
        for y in range(16):
            for x in range(16):
                hit = False
                for i, (ax, ay) in enumerate(points):
                    bx, by = points[i - 1]
                    if (ay > y + 0.5) != (by > y + 0.5) and x + 0.5 < (bx - ax) * (y + 0.5 - ay) / (by - ay) + ax:
                        hit = not hit
                if hit:
                    self.p(x, y, k if k != 'm' else '11223345'[min(7, int((x + 0.5 - lo) / max(1, hi - lo) * 8))])
        return self

    def stamp(self, x, y, art, **keys):
        """Small drawn bits: '.' leaves what is there, a digit or letter is put as is, and a key can rename a character."""
        for dy, row in enumerate(art.strip('\n').split('\n')):
            for dx, ch in enumerate(row):
                if ch != '.':
                    self.p(x + dx, y + dy, keys.get(ch, ch))
        return self

    def steam(self, x, y, k='a', rows=3):
        for i in range(rows):
            self.p(x + (i % 2), y + i, k)
        return self

    def rows(self):
        return [''.join(self.px.get((x, y), '.') for x in range(16)) for y in range(16)]


FORMS = {}


def form(*names):
    def put(fn):
        for name in names:
            FORMS[name] = fn
        return fn
    return put


def rows(name):
    """Sixteen rows of sixteen for one food, or None when the food has no drawing here."""
    fn = FORMS.get(name)
    if fn is None:
        return None
    c = Canvas()
    fn(c)
    return c.rows()


def _handle(c, x, y0, y1, k='4', out=2):
    """A ring handle on the right of a cup."""
    c.pts(k, (x, y0), *[(x + out, y) for y in range(y0 + 1, y1)], (x + out - 1, y1), (x + 1, y0))
    c.p(x, y1, k)


def _body(c, x0, y0, x1, y1, liquid, rim='1'):
    """A mug seen from a little above: shaded wall, a rim ring and the drink in it."""
    c.box(x0, y0, x1, y1, 'm')
    w = (x1 - x0 + 1) / 2
    c.ell(x0 + w, y0 + 0.4, w + 0.1, 1.6, rim)
    c.ell(x0 + w, y0 + 0.6, w - 1.0, 1.0, liquid)
    c.pts('5', *[(x, y1) for x in range(x0, x1 + 1)])


# tea and drinks in cups, mugs and pots
@form('builders_tea')
def _(c):
    _body(c, 2, 5, 10, 13, 'c')
    _handle(c, 11, 7, 11, '4', 2)
    c.pts('1', (5, 1), (6, 2), (5, 3), (8, 2), (9, 3), (8, 4))


@form('forgotten_tea')
def _(c):
    _body(c, 2, 6, 9, 13, 'a')
    _handle(c, 10, 8, 11, '4', 2)
    c.line(9, 2, 6, 7, 'c')
    c.pts('c', (3, 6), (4, 7), (5, 6), (7, 7))


@form('desk_tea')
def _(c):
    c.box(3, 5, 10, 13, 'm')
    c.ell(7, 5.4, 4, 1.6, 'a')
    c.ell(7, 5.6, 3, 1.0, 'm')
    _handle(c, 11, 7, 10, '4', 2)
    c.line(5, 5, 5, 8, 'b')
    c.box(3, 8, 6, 10, 'a')
    c.pts('b', (4, 9), (5, 9))
    c.pts('5', *[(x, 13) for x in range(3, 11)])


@form('testcard_interval_tea')
def _(c):
    c.box(3, 3, 9, 13, 'm')
    c.ell(6.5, 3.4, 3.5, 1.4, 'a')
    for i, k in enumerate('abcab'):
        c.box(3, 5 + i * 2, 9, 5 + i * 2, k)
    c.box(3, 14, 9, 14, '5')
    _handle(c, 10, 5, 10, '4', 2)


@form('underbed_cold_tea')
def _(c):
    c.ell(7, 12, 6, 1.7, 'a')
    c.box(2, 6, 9, 12, 'm')
    c.ell(9.5, 9, 1.5, 3.4, '3')
    c.ell(9.7, 9, 0.8, 2.5, 'b')
    _handle(c, 3, 5, 9, '4', 0)
    c.pts('4', (1, 7), (1, 8), (2, 9), (2, 5), (1, 6))
    c.pts('1', (4, 8), (4, 9), (4, 10))


@form('petal_tea')
def _(c):
    c.ell(7.5, 9, 6.5, 5, 'm', cut=lambda x, y: y < 7)
    c.ell(7.5, 6.9, 6.4, 1.8, '1')
    c.ell(7.5, 7.0, 5.2, 1.1, '2')
    c.box(5, 13, 10, 14, '4')
    c.pts('a', (5, 6), (6, 7), (8, 6), (9, 7), (7, 5), (10, 6))
    c.pts('1', (7, 2), (8, 3), (7, 4))


@form('tea_on_the_sill')
def _(c):
    c.ell(7.5, 13, 7, 1.6, 'a')
    c.ell(7.5, 13, 5, 0.9, 'b')
    _body(c, 3, 6, 10, 12, 'a')
    _handle(c, 11, 7, 10, '4', 2)
    c.stamp(2, 1, 'c..\ncc.\n.cc', c='c')
    c.pts('c', (4, 3))


@form('held_tea')
def _(c):
    c.box(3, 5, 9, 13, 'm')
    c.box(4, 6, 8, 12, 'a')
    c.box(3, 7, 9, 9, 'b')
    c.box(3, 4, 9, 4, '1')
    c.pts('b', (10, 6), (11, 7), (12, 8), (12, 9), (12, 10), (11, 11), (10, 12))
    c.box(2, 14, 10, 14, '5')
    c.pts('1', (5, 1), (6, 2), (5, 3))


@form('pot_of_tea')
def _(c):
    c.ell(7, 9, 5.2, 4.6, 'm')
    c.box(5, 4, 8, 5, '2')
    c.pts('5', (6, 3), (7, 3), (6, 2))
    c.box(4, 4, 9, 4, '1')
    c.pts('4', (12, 9), (13, 8), (13, 7), (12, 7), (12, 8), (11, 7), (13, 9))
    c.pts('4', (1, 9), (2, 9), (1, 8), (0, 8))
    c.box(4, 13, 9, 14, '5')
    c.pts('1', (4, 8), (5, 7))
    c.stamp(5, 8, 'bb\nbb')


@form('undersigned_tea')
def _(c):
    c.ell(7.5, 9.5, 6, 3.8, 'm')
    c.ell(7.5, 6.3, 3.3, 1.2, '2')
    c.pts('c', (7, 4), (8, 4), (7, 3), (8, 3))
    c.pts('4', (13, 8), (14, 8), (14, 9), (14, 10), (13, 11))
    c.pts('4', (1, 9), (0, 9))
    c.line(4, 10, 7, 11, 'b')
    c.line(7, 11, 10, 9, 'b')
    c.box(4, 13, 11, 14, '5')


@form('lamplit_night_tea')
def _(c):
    c.box(3, 6, 10, 13, 'm')
    c.ell(6.5, 5.5, 4.3, 2.4, 'm', cut=lambda x, y: y > 6)
    c.pts('b', (6, 2), (7, 2), (6, 3), (7, 3), (6, 1))
    c.pts('a', (6, 0), (6, 1))
    _handle(c, 11, 7, 11, '4', 2)
    c.box(3, 14, 10, 14, '5')
    c.pts('a', (5, 9), (5, 10), (6, 9))


def _ring(c, cx, cy, rx, ry, k, half=None):
    """The outline of an ellipse; half is 'back' or 'front' to draw only that side."""
    for i in range(48):
        a = i / 48 * math.tau
        if half == 'back' and math.sin(a) > 0 or half == 'front' and math.sin(a) <= 0:
            continue
        c.p(round(cx + rx * math.cos(a) - 0.5), round(cy + ry * math.sin(a) - 0.5), k)


def _bottle(c, x0, x1, top, bottom, neck=(6, 8), shoulder=2, k='m'):
    """A bottle: a body from x0 to x1, a shoulder that narrows over some rows and a neck."""
    c.box(x0, top + shoulder + 1, x1, bottom, k)
    for i in range(shoulder):
        pinch = (shoulder - i)
        c.box(min(x0 + pinch, neck[0]), top + 1 + i, max(x1 - pinch, neck[1]), top + 1 + i, k)
    c.box(neck[0], top, neck[1], top + 1, k)


@form('cold_tea')
def _(c):
    c.box(3, 4, 10, 13, 'm')
    c.box(4, 5, 9, 12, 'a')
    c.box(4, 6, 6, 8, '1')
    c.box(7, 9, 9, 11, '1')
    c.box(3, 13, 10, 13, '4')
    c.line(10, 0, 7, 6, 'c')


@form('sap_tea')
def _(c):
    c.box(3, 6, 10, 13, 'b')
    c.pts('5', *[(x, 13) for x in range(3, 11)])
    c.ell(6.5, 6.4, 4, 1.7, '1')
    c.ell(6.5, 6.6, 3, 1.0, 'm')
    c.pts('1', (10, 8), (10, 9), (10, 10), (9, 9))
    c.pts('b', (11, 8), (12, 8), (12, 9), (12, 10), (11, 11))
    c.pts('a', (8, 3), (9, 3), (7, 4), (8, 4), (9, 4), (10, 4), (8, 5), (9, 5))


@form('billy_tea')
def _(c):
    c.box(3, 6, 10, 14, 'm')
    c.ell(6.5, 6.3, 4, 1.5, 'c')
    c.ell(6.5, 6.5, 3, 0.9, 'b')
    c.pts('c', (3, 5), (3, 4), (4, 3), (5, 2), (6, 2), (7, 2), (8, 2), (9, 3), (10, 4), (10, 5))
    c.pts('a', (5, 10), (6, 10), (5, 11), (8, 12))


@form('crackle_tea')
def _(c):
    c.box(3, 7, 12, 14, 'm')
    c.pts('4', *[(x, 6) for x in range(3, 13, 2)])
    c.pts('3', *[(x, 6) for x in range(4, 12, 2)])
    c.box(3, 7, 12, 7, '5')
    c.pts('b', (7, 7), (8, 7))
    c.line(8, 6, 10, 3, 'b')
    c.box(10, 0, 14, 3, 'a')
    c.pts('b', (11, 1), (12, 1), (12, 2))
    c.pts('c', (1, 9), (2, 10), (1, 11), (2, 12), (13, 9), (14, 10), (13, 11))
    c.pts('1', (5, 10), (5, 11), (6, 9))


@form('porch_tea')
def _(c):
    c.box(3, 3, 9, 13, 'm')
    c.box(4, 5, 8, 12, 'b')
    c.box(3, 2, 9, 2, 'c')
    c.box(4, 1, 8, 1, 'c')
    c.box(10, 10, 12, 11, 'c')
    c.pts('c', (12, 12))
    c.pts('1', (4, 6), (4, 7))
    c.box(3, 14, 9, 14, '5')


@form('boiler_tea')
def _(c):
    c.box(3, 3, 11, 13, 'm')
    c.ell(7.5, 3.2, 4.5, 1.5, '1')
    c.box(7, 0, 8, 2, 'c')
    c.box(5, 6, 5, 11, 'a')
    c.box(5, 8, 5, 11, 'b')
    c.box(12, 10, 14, 11, 'c')
    c.pts('c', (14, 12))
    c.box(4, 14, 5, 14, '5')
    c.box(10, 14, 11, 14, '5')


@form('thermos_tea')
def _(c):
    c.box(5, 3, 10, 14, 'm')
    c.box(5, 0, 10, 3, 'a')
    c.box(5, 0, 5, 3, 'b')
    c.pts('5', *[(x, 4) for x in range(5, 11)])
    c.box(5, 7, 10, 8, 'c')
    c.pts('1', (6, 10), (6, 11), (6, 12))


@form('idle_flask_tea')
def _(c):
    c.box(2, 7, 11, 14, 'm')
    c.box(3, 4, 10, 6, 'a')
    c.box(3, 6, 10, 6, 'b')
    c.pts('c', (4, 3), (4, 2), (5, 1), (6, 1), (7, 1), (8, 1), (9, 2), (9, 3))
    c.box(2, 10, 11, 10, 'c')
    c.pts('1', (3, 8), (3, 9))


@form('canteen_tea')
def _(c):
    c.ell(7.5, 9.5, 5.8, 5.2, 'm')
    c.ell(7.5, 9.5, 3.6, 3.2, '3')
    c.ell(7.3, 9.3, 3.0, 2.6, '2')
    c.box(6, 2, 9, 4, 'b')
    c.pts('c', (2, 7), (3, 5), (4, 4), (5, 3), (12, 7), (11, 5), (10, 4))
    c.pts('1', (4, 7), (5, 6))


@form('lay_by_tea')
def _(c):
    for y in range(5, 14):
        s = (y - 5) // 3
        c.box(2 + s, y, 11 - s, y, 'm')
    c.box(1, 3, 12, 4, 'b')
    c.box(3, 1, 10, 2, 'b')
    c.box(3, 8, 10, 10, 'a')
    c.pts('1', (3, 9), (4, 9))
    c.pts('5', *[(x, 13) for x in range(5, 9)])
    c.pts('c', (7, 0), (8, 0))


@form('paper_cup_tea')
def _(c):
    for y in range(5, 14):
        s = (y - 5) // 3
        c.box(2 + s, y, 11 - s, y, 'a')
        c.p(11 - s, y, '2')
    c.ell(6.5, 5.3, 4.6, 1.5, '1')
    c.ell(6.5, 5.5, 3.6, 1.0, 'b')
    c.box(3, 9, 10, 9, '3')
    c.line(5, 5, 3, 3, 'c')
    c.box(1, 1, 3, 3, '1')
    c.pts('5', (2, 2))


@form('seafront_flask_tea')
def _(c):
    c.box(3, 4, 11, 14, 'm')
    c.p(3, 14, '.')
    c.p(11, 14, '.')
    c.p(3, 4, '.')
    c.p(11, 4, '.')
    c.box(5, 1, 9, 3, 'b')
    c.box(5, 1, 5, 3, 'a')
    c.box(3, 8, 11, 12, 'c')
    c.box(3, 9, 11, 9, 'b')
    c.pts('1', (4, 5), (4, 6))


@form('fallenoff_foremans_tea')
def _(c):
    c.box(3, 4, 9, 14, 'm')
    c.box(3, 4, 9, 4, 'c')
    c.box(3, 8, 9, 8, 'a')
    c.box(4, 2, 8, 3, 'b')
    c.pts('4', (2, 4), (1, 3), (2, 3))
    c.pts('c', (10, 5), (11, 5), (11, 6), (11, 7), (11, 8), (11, 9), (11, 10), (10, 11))


@form('closedown_cold_cocoa')
def _(c):
    c.box(3, 5, 10, 14, 'm')
    c.box(3, 7, 10, 7, 'c')
    c.box(3, 12, 10, 12, 'c')
    c.box(3, 3, 10, 4, 'b')
    c.box(11, 1, 12, 3, 'b')
    c.pts('b', (10, 3), (11, 3))
    _handle(c, 11, 6, 12, 'c', 2)
    c.pts('a', (4, 9), (4, 10))


@form('unlit_cold_tea')
def _(c):
    _bottle(c, 3, 10, 3, 14, neck=(5, 8), shoulder=2)
    c.box(4, 9, 9, 13, 'b')
    c.box(5, 0, 8, 2, 'c')
    c.pts('a', (11, 1), (12, 2), (12, 3), (12, 4), (12, 5), (11, 6))
    c.pts('a', (4, 8), (4, 9))
    c.pts('5', *[(x, 14) for x in range(3, 11)])


@form('clicker_oil_tea')
def _(c):
    c.box(2, 7, 9, 14, 'm')
    c.ell(5.5, 7.3, 3.6, 1.2, '1')
    c.line(9, 8, 13, 2, 'b')
    c.line(9, 9, 13, 3, 'b')
    c.pts('1', (14, 1), (14, 2))
    c.pts('c', (3, 6), (2, 5), (2, 4), (3, 3), (4, 3), (5, 3), (6, 4))
    c.box(4, 5, 6, 6, 'a')
    c.pts('a', (3, 11), (3, 10))


@form('spyhole_doorstep_milk')
def _(c):
    _bottle(c, 4, 11, 2, 14, neck=(6, 9), shoulder=3)
    c.box(6, 0, 9, 2, 'c')
    c.box(6, 3, 9, 3, 'b')
    c.box(5, 5, 10, 5, 'b')
    c.pts('1', (5, 8), (5, 9), (5, 10), (5, 11))


@form('warm_milk')
def _(c):
    c.box(2, 6, 9, 12, 'm')
    c.ell(6, 6.4, 4.2, 1.6, 'c')
    c.ell(6, 6.6, 3.4, 1.0, 'a')
    c.box(10, 7, 14, 8, 'c')
    c.pts('c', (1, 6))
    c.pts('5', *[(x, 12) for x in range(2, 10)])
    c.pts('1', (5, 2), (6, 3), (5, 4), (8, 1), (9, 2), (8, 3))
    c.box(3, 13, 8, 13, 'c')


@form('nightlight_warm_milk')
def _(c):
    c.box(3, 6, 9, 13, 'm')
    c.box(3, 4, 9, 5, 'b')
    c.box(7, 2, 9, 3, 'a')
    c.p(9, 1, 'a')
    c.pts('b', (2, 7), (1, 8), (1, 9), (2, 10), (10, 7), (11, 8), (11, 9), (10, 10))
    c.pts('c', (6, 8), (5, 9), (5, 10), (6, 11), (7, 11), (6, 10), (6, 9))
    c.box(3, 13, 9, 13, '4')


@form('meltwater')
def _(c):
    c.ell(7.5, 13, 6.5, 1.6, 'a')
    c.box(3, 6, 10, 12, 'm')
    c.box(3, 5, 10, 5, 'b')
    c.box(4, 4, 9, 4, 'b')
    c.pts('.', (3, 12), (10, 12))
    c.pts('a', (11, 9), (11, 10), (4, 13))
    c.pts('c', (5, 8), (6, 9), (7, 8))
    c.pts('b', (6, 7))


@form('brine_tonic')
def _(c):
    c.ell(7.5, 10, 5, 4.2, 'm')
    c.box(6, 3, 9, 6, 'm')
    c.box(6, 1, 9, 2, '4')
    c.box(5, 8, 10, 11, 'b')
    c.pts('c', (6, 9), (7, 10), (8, 9), (9, 10))


@form('meniscus_cordial')
def _(c):
    c.box(5, 1, 10, 13, 'm')
    c.box(6, 7, 9, 13, 'b')
    c.box(6, 7, 9, 7, 'a')
    c.box(3, 14, 12, 14, '4')
    c.box(4, 13, 11, 13, '3')
    for y in (3, 5, 9, 11):
        c.p(6, y, 'c')
    c.p(5, 1, '.')


@form('orbit_tonic')
def _(c):
    _ring(c, 7.5, 9, 6.6, 2.2, 'a', 'back')
    c.ell(7.5, 10, 4.4, 4.0, 'm')
    c.box(6, 2, 9, 6, 'm')
    c.box(6, 1, 9, 1, 'b')
    _ring(c, 7.5, 9, 6.6, 2.2, 'a', 'front')
    c.pts('c', (13, 9), (14, 9))


@form('warm_lemonade')
def _(c):
    c.box(2, 5, 10, 13, 'm')
    c.box(2, 4, 10, 4, 'b')
    c.box(2, 13, 10, 13, 'c')
    c.pts('b', (4, 7), (7, 9), (5, 11), (8, 6))
    c.ell(10.5, 4, 3, 3, 'a')
    c.ell(10.5, 4, 2, 2, 'b')
    c.pts('c', (10, 3), (10, 4), (10, 5), (9, 4), (11, 4))
    c.pts('b', (4, 1), (5, 2), (4, 3))


@form('lookingin_eye_drops')
def _(c):
    c.box(4, 7, 10, 14, 'm')
    c.box(5, 5, 9, 6, 'm')
    c.box(6, 4, 8, 4, 'a')
    c.ell(7, 2.2, 2, 2.3, 'b')
    c.box(5, 9, 9, 12, 'a')
    c.pts('c', (6, 10), (7, 10), (8, 10), (7, 11), (7, 9))
    c.pts('b', (12, 4), (12, 5), (13, 6), (12, 6), (11, 6))


@form('drip_fall_cordial')
def _(c):
    for y in range(6, 15):
        w = (y - 6) * 0.5
        c.box(max(1, round(7 - 1.5 - w)), y, round(7 + 1.5 + w), y, 'm')
    c.box(6, 2, 8, 6, 'm')
    c.box(5, 1, 9, 1, 'a')
    c.pts('c', (11, 2), (10, 3), (11, 3), (12, 3), (10, 4), (11, 4), (12, 4), (11, 5))
    c.pts('b', *[(x, 12) for x in range(5, 11)])


@form('finalorder_sealed_flask')
def _(c):
    _bottle(c, 4, 10, 3, 14, neck=(6, 8), shoulder=2)
    c.ell(7, 3, 2.6, 2.4, 'c')
    c.pts('c', (6, 5), (6, 6), (5, 6))
    c.box(5, 9, 9, 12, 'a')
    c.pts('c', (6, 10), (7, 10), (8, 10))


@form('repotted_sap_flask')
def _(c):
    for y in range(6, 14):
        s = (y - 6) // 4
        c.box(3 + s, y, 11 - s, y, 'm')
    c.ell(7, 6.3, 4.3, 1.5, 'b')
    c.ell(7, 6.5, 3.3, 0.9, 'a')
    c.pts('c', (3, 5), (3, 4), (4, 3), (5, 2), (6, 2), (7, 2), (8, 2), (9, 2), (10, 3), (11, 4), (11, 5))
    c.pts('a', (9, 8), (9, 9), (9, 10), (9, 11), (8, 11))
    c.pts('5', *[(x, 13) for x in range(5, 11)])


@form('smileplease_pink_lemonade')
def _(c):
    _bottle(c, 4, 10, 4, 14, neck=(6, 8), shoulder=3)
    c.box(6, 2, 8, 3, 'b')
    for i, y in enumerate(range(0, 4)):
        c.p(10 - i // 2 + (1 if i == 0 else 0), y, 'b' if i % 2 else 'c')
    c.box(4, 9, 10, 11, 'b')
    c.pts('c', (6, 10), (7, 11), (8, 11), (9, 10))
    c.pts('1', (5, 7), (5, 6))


@form('welcome_juice')
def _(c):
    c.box(3, 5, 10, 14, 'm')
    c.poly([(3, 5), (6.5, 2), (10.5, 5)], '2')
    c.box(6, 2, 8, 3, '3')
    c.line(9, 3, 11, 0, 'b')
    c.line(8, 4, 10, 1, 'b')
    c.ell(6.5, 10, 2.6, 2.6, 'a')
    c.pts('c', (6, 9), (7, 10), (6, 11), (5, 10))


@form('stop_bath')
def _(c):
    c.ell(7.5, 11, 7, 3.4, '4')
    c.ell(7.5, 9.6, 7, 3.4, 'm')
    c.ell(7.5, 9.6, 5.8, 2.6, 'a')
    c.box(5, 8, 9, 10, 'c')
    c.box(6, 9, 8, 9, 'b')
    c.line(11, 2, 9, 8, 'c')
    c.line(12, 2, 10, 8, 'c')


@form('snow_jar')
def _(c):
    c.box(3, 12, 12, 14, 'c')
    c.ell(7.5, 7, 5.8, 5.8, 'm')
    c.ell(7.5, 7.2, 4.8, 4.8, 'b')
    c.poly([(7.5, 4), (10, 9), (5, 9)], 'c')
    c.pts('c', (7, 9), (8, 9), (7, 10), (8, 10))
    c.pts('a', (4, 5), (10, 4), (5, 9), (11, 8), (8, 3), (3, 8), (6, 11), (10, 11))


@form('rooting_water')
def _(c):
    c.box(4, 5, 11, 14, 'm')
    c.box(5, 7, 10, 13, 'a')
    c.box(4, 4, 11, 4, 'b')
    c.line(7, 2, 7, 11, 'c')
    c.pts('c', (6, 11), (5, 12), (8, 12), (9, 13), (7, 12), (7, 13), (6, 13))
    c.pts('c', (5, 1), (6, 2), (8, 1), (9, 2), (6, 0), (8, 0))
    c.pts('1', (5, 8), (5, 9))


@form('bottled_sea')
def _(c):
    c.ell(7.5, 10, 5.8, 4.4, 'm')
    c.box(6, 3, 9, 6, 'm')
    c.box(6, 1, 9, 3, 'c')
    c.pts('b', (3, 9), (4, 8), (5, 9), (6, 8), (7, 9), (8, 8), (9, 9), (10, 8), (11, 9))
    c.pts('a', (4, 11), (5, 12), (6, 11), (7, 12), (8, 11), (9, 12), (10, 11))


# bread, toast and sandwiches
def _slice(c, x0=3, x1=12, top=5, bottom=13, face='1', crust='m'):
    """A slice of bread, crust all round and the crumb face inside."""
    mid = (x0 + x1) / 2
    c.ell(mid - 2.4, top, 3.3, 3.2, crust)
    c.ell(mid + 2.4, top, 3.3, 3.2, crust)
    c.box(x0, top, x1, bottom, crust)
    c.box(x0 + 1, top + 1, x1 - 1, bottom - 1, face)
    c.ell(mid - 2.2, top + 0.4, 2.3, 2.0, face)
    c.ell(mid + 2.2, top + 0.4, 2.3, 2.0, face)


def _thick(c, x0, y0, x1, y1, r, k='m'):
    """A fat rounded stroke: a baguette or a roll lying on its side."""
    n = max(abs(x1 - x0), abs(y1 - y0)) * 2
    for i in range(n + 1):
        c.ell(x0 + (x1 - x0) * i / n + 0.5, y0 + (y1 - y0) * i / n + 0.5, r, r, k)


@form('cold_toast')
def _(c):
    _slice(c, face='2', crust='4')
    c.pts('a', (5, 7), (7, 6), (9, 8), (6, 10), (10, 10), (8, 12), (4, 9))
    c.pts('a', (4, 14), (7, 14), (7, 15), (10, 14), (11, 14), (11, 15))
    c.pts('b', (6, 8), (9, 9), (7, 11))


@form('honey_toast')
def _(c):
    _slice(c, face='1')
    c.ell(7.5, 8.6, 3.6, 2.8, 'a')
    c.pts('a', (6, 11), (6, 12), (6, 13), (10, 11), (10, 12), (10, 14), (10, 13))
    c.pts('b', (6, 14), (7, 8), (9, 9))
    c.ell(12.5, 2.5, 2.4, 2.4, '.')


@form('kitchen_toast')
def _(c):
    c.poly([(2, 13), (2, 4), (9, 13)], '2')
    c.poly([(5, 2), (13, 2), (13, 11)], '3')
    c.poly([(3, 12), (3, 7), (7, 12)], '1')
    c.poly([(7, 4), (11, 4), (11, 8)], '2')
    c.box(5, 10, 7, 11, 'a')
    c.pts('b', (3, 6), (4, 8), (9, 3), (12, 5))
    c.pts('c', (9, 13), (10, 13), (11, 13))


@form('insidebone_marrow_toast')
def _(c):
    _slice(c, 2, 13, 6, 14, face='1')
    c.box(3, 7, 12, 9, 'b')
    c.ell(3.5, 8, 1.7, 2.3, 'b')
    c.ell(12, 8, 1.7, 2.3, 'b')
    c.box(5, 8, 10, 8, 'a')
    c.pts('c', (4, 8), (11, 8), (5, 13), (7, 12), (9, 13))


@form('crustless_square')
def _(c):
    c.poly([(5, 13), (10.5, 4), (15, 13)], '2')
    c.poly([(0, 13), (5.5, 3), (11, 13)], '1')
    for y, k in ((8, 'b'), (10, 'c'), (12, 'b')):
        c.line(int(5.5 - (13 - y) * 0.45) + 1, y, int(5.5 + (13 - y) * 0.5) - 1, y, k)
    c.pts('a', (5, 5), (5, 6), (4, 7))
    c.box(1, 13, 14, 13, '4')


@form('idle_shift_sandwich')
def _(c):
    c.poly([(1, 12), (7, 2), (14, 12)], '2')
    c.poly([(1.6, 11), (7, 3.3), (13.4, 11)], '1')
    c.box(2, 10, 13, 10, 'c')
    c.box(3, 9, 12, 9, 'b')
    c.box(3, 8, 11, 8, 'a')
    c.box(1, 12, 14, 13, 'm')
    c.box(1, 13, 14, 13, '4')
    c.pts('c', (3, 11), (6, 11), (9, 11), (12, 11))


@form('smileplease_picnic_roll')
def _(c):
    _thick(c, 4, 6, 10, 6, 3.2, 'm')
    c.box(2, 7, 13, 8, 'a')
    c.pts('b', (1, 8), (14, 8), (3, 9), (6, 9), (9, 9), (12, 9))
    c.box(2, 9, 13, 11, 'm')
    c.box(3, 12, 12, 12, '4')
    c.pts('c', (5, 4), (8, 4), (10, 5), (6, 5))
    c.pts('1', (4, 4), (5, 5))


@form('finalorder_ration')
def _(c):
    c.poly([(2, 6), (5, 3), (14, 3), (11, 6)], 'a')
    c.box(2, 6, 10, 13, 'm')
    c.box(11, 6, 11, 13, '4')
    c.poly([(11, 6), (14, 3), (14, 10), (11, 13)], '4')
    c.box(5, 6, 6, 13, 'c')
    c.poly([(8, 3), (9, 3), (12, 6), (11, 6)], 'c')
    c.pts('b', (3, 8), (3, 9), (8, 9), (9, 9), (8, 11), (9, 11))


@form('doorstep_loaf')
def _(c):
    c.box(2, 7, 13, 13, 'm')
    c.ell(7.5, 7.4, 6.6, 3.8, 'm', cut=lambda x, y: y > 8)
    for x in (4, 7, 10):
        c.line(x, 4, x + 1, 6, 'b')
        c.p(x + 1, 3, 'a')
    c.box(2, 13, 13, 13, '5')
    c.pts('a', (3, 9), (3, 10))


@form('fresh_loaf')
def _(c):
    c.ell(7.5, 10.4, 6.6, 3.6, 'm')
    c.ell(7.5, 6.5, 4.6, 3.0, 'm')
    c.pts('b', (4, 8), (5, 8), (6, 8), (9, 8), (10, 8), (11, 8))
    c.pts('a', (5, 5), (6, 4), (9, 5), (8, 4))
    c.pts('1', (7, 0), (8, 1), (7, 2), (10, 1), (11, 2))


@form('lower_flatbread')
def _(c):
    c.ell(6.5, 9.5, 5.8, 4.4, 'm')
    c.poly([(9, 7), (14, 1), (13, 8), (10, 11)], 'm')
    c.line(5, 7, 5, 12, 'b')
    c.pts('c', (3, 8), (4, 11), (7, 8), (8, 11), (11, 6), (6, 12), (9, 9), (12, 4))
    c.pts('a', (4, 7), (8, 6), (10, 9), (3, 10), (13, 3))
    c.pts('b', (12, 9), (13, 6))


@form('station_pasty')
def _(c):
    c.ell(7.5, 11, 7, 5.5, 'm', cut=lambda x, y: y > 12)
    c.box(1, 12, 14, 13, '4')
    _ring(c, 7.5, 11, 6.0, 4.6, 'b', 'back')
    c.pts('c', (6, 6), (7, 6), (8, 6))
    c.pts('a', (4, 8), (5, 7), (10, 7))


@form('iced_bun')
def _(c):
    c.box(2, 7, 13, 13, 'm')
    c.pts('.', (2, 7), (13, 7), (2, 13), (13, 13))
    c.box(2, 7, 13, 9, 'a')
    c.pts('.', (2, 7), (13, 7))
    c.pts('a', (3, 10), (6, 10), (6, 11), (10, 10), (13, 10), (13, 11), (9, 11))
    c.pts('c', (4, 8), (7, 8), (10, 8), (12, 8))
    c.box(3, 13, 12, 13, '5')
    c.pts('b', (2, 12), (13, 12))


@form('doorstep_roll')
def _(c):
    _thick(c, 4, 9, 11, 9, 3.6, 'm')
    c.line(3, 7, 12, 8, 'b')
    c.line(4, 6, 11, 7, 'a')
    c.box(3, 13, 12, 13, '5')
    c.pts('b', (6, 11), (9, 11), (4, 11))


@form('pin_money_bun')
def _(c):
    c.ell(7.5, 10, 5.5, 4.2, 'm')
    c.pts('b', (5, 8), (8, 7), (10, 9), (6, 11), (9, 12), (4, 10))
    c.ell(7.5, 3.3, 2.0, 2.0, 'a')
    c.pts('b', (7, 3), (8, 3), (7, 4))
    c.line(7, 5, 7, 7, 'b')


@form('puff_loaf')
def _(c):
    c.ell(5, 8.5, 3.6, 4.2, 'm')
    c.ell(9.5, 7, 4, 4.6, 'm')
    c.ell(11.5, 10, 2.6, 3.0, 'm')
    c.box(2, 12, 13, 13, 'b')
    c.pts('a', (5, 6), (10, 4), (9, 5), (4, 8))
    c.pts('c', (7, 10), (8, 11))


@form('marching_loaf')
def _(c):
    _thick(c, 3, 12, 12, 3, 2.6, 'm')
    for i in range(4):
        c.pts('b', (5 + i * 2, 10 - i * 2), (6 + i * 2, 9 - i * 2))
    c.line(7, 11, 10, 8, 'c')
    c.line(8, 12, 11, 9, 'c')
    c.pts('a', (4, 11), (10, 4))


@form('canteen_bun')
def _(c):
    c.ell(7.5, 12, 6.2, 2.4, 'm')
    c.box(2, 10, 13, 10, 'c')
    c.pts('b', (3, 11), (5, 11), (8, 11), (11, 11))
    c.ell(7.5, 8, 6.4, 4.4, 'm', cut=lambda x, y: y > 9)
    c.pts('a', (5, 5), (8, 4), (10, 6), (7, 6), (4, 7))


@form('wading_bread')
def _(c):
    c.ell(7.5, 12.5, 7, 2.2, 'b')
    c.ell(7.5, 9, 5.2, 4.6, 'm', cut=lambda x, y: y > 11)
    c.line(4, 6, 7, 9, 'a')
    c.line(7, 6, 10, 9, 'a')
    c.pts('1', (3, 12), (12, 12), (2, 13), (13, 13))
    c.pts('c', (6, 12), (9, 13))


@form('fallenoff_cob_loaf')
def _(c):
    c.ell(7.5, 9.5, 6.4, 5.2, 'm')
    c.line(4, 6, 10, 12, 'b')
    c.line(10, 6, 4, 12, 'b')
    c.pts('a', (6, 5), (9, 4), (3, 8), (12, 8))
    c.box(3, 13, 12, 13, '5')


@form('clicker_ninth_loaf')
def _(c):
    c.ell(7.5, 9.5, 7, 4.6, 'm')
    for x in (4, 7, 10):
        for y in (7, 9, 11):
            c.p(x, y, 'b')
            c.p(x + 1, y - 1, 'a')
    c.box(3, 14, 12, 14, '5')


@form('repotted_pith_bread')
def _(c):
    c.ell(7.5, 8, 5.2, 4.4, 'm', cut=lambda x, y: y > 9)
    c.pts('b', (4, 7), (6, 5), (9, 6), (11, 8), (7, 8))
    for y in range(10, 14):
        c.box(3 + (y - 10) // 3, y, 12 - (y - 10) // 3, y, 'c')
    c.box(2, 9, 13, 10, 'c')
    c.box(2, 9, 13, 9, 'b')
    c.pts('a', (4, 12), (4, 13))


@form('underbed_crust')
def _(c):
    c.ell(7, 9, 6, 6, 'm', cut=lambda x, y: y > 12 or x < 3)
    c.box(3, 6, 5, 12, 'a')
    c.pts('b', (6, 6), (7, 5), (9, 5), (11, 7))
    c.pts('c', (2, 13), (3, 14), (5, 13), (7, 14), (4, 14), (10, 13), (12, 14))


@form('windfall_pie')
def _(c):
    c.ell(7.5, 10.5, 7, 3.6, '5')
    c.ell(7.5, 8.8, 6.8, 4.6, 'm')
    c.ell(7.5, 8.8, 5.0, 3.0, 'a')
    for x0, y0, x1, y1 in ((4, 9, 7, 12), (6, 6, 11, 11), (8, 6, 11, 8), (4, 8, 7, 6), (5, 11, 10, 7), (9, 12, 11, 10)):
        c.line(x0, y0, x1, y1, 'b')
    c.pts('1', (3, 7), (5, 5))
    c.pts('a', (12, 4), (13, 3), (12, 2))


@form('harvest_pie')
def _(c):
    c.poly([(1, 10), (14, 3), (15, 11)], 'm')
    c.poly([(1, 10), (15, 11), (15, 14), (3, 13)], 'a')
    c.line(3, 11, 14, 12, 'b')
    c.line(5, 10, 10, 6, 'b')
    c.line(7, 9, 12, 7, 'b')
    c.pts('b', (14, 4), (15, 6), (14, 8), (15, 9), (14, 10))
    c.pts('1', (4, 9), (6, 8))
    c.pts('5', (3, 14), (8, 14), (13, 14))


@form('pudding_first')
def _(c):
    c.ell(7.5, 10, 6.4, 5.2, 'm', cut=lambda x, y: y > 12)
    c.box(2, 12, 13, 13, '4')
    c.ell(7.5, 6, 4.6, 2.4, 'b', cut=lambda x, y: y > 7)
    c.pts('b', (4, 7), (4, 8), (3, 8), (11, 7), (11, 8), (11, 9), (7, 8), (7, 9))
    c.ell(7.5, 3.8, 2.0, 2.0, 'a')
    c.pts('1', (7, 3))
    c.pts('c', (8, 1), (9, 0))


@form('lamplit_candle_cake')
def _(c):
    c.box(2, 7, 13, 13, 'm')
    c.ell(7.5, 7.3, 6, 2.3, 'c')
    c.box(2, 10, 13, 10, 'b')
    c.pts('c', (3, 8), (3, 9), (6, 8), (6, 9), (6, 10), (10, 8), (10, 9), (13, 8), (13, 9))
    c.box(7, 3, 8, 6, 'c')
    c.pts('b', (7, 5), (8, 4))
    c.pts('a', (7, 2), (8, 2), (7, 1), (8, 1), (8, 0))
    c.pts('5', *[(x, 13) for x in range(2, 14)])


@form('numbered_thirteenth_bun')
def _(c):
    for cx, cy in ((3.5, 12), (7.5, 12), (11.5, 12), (5.5, 8.5), (9.5, 8.5), (7.5, 5)):
        c.ell(cx, cy, 2.5, 2.1, 'm')
    c.pts('a', (7, 4), (4, 7), (8, 7), (3, 11), (6, 11), (10, 11))
    c.pts('c', (7, 6), (5, 9), (9, 9), (3, 13), (7, 13), (11, 13))
    c.pts('b', (6, 4), (8, 4))


@form('crater_cake')
def _(c):
    c.box(2, 8, 13, 13, 'm')
    c.ell(7.5, 8, 6.2, 3.6, 'a')
    for cx, cy, rx, ry in ((5.5, 7.5, 2.0, 1.2), (10, 8.6, 1.6, 1.0), (8.5, 5.9, 1.2, 0.8)):
        c.ell(cx, cy, rx, ry, 'b')
        c.ell(cx - 0.3, cy + 0.2, rx - 0.7, ry - 0.5, 'c')
    c.box(2, 13, 13, 13, '5')
    c.pts('b', (3, 10), (7, 11), (11, 10))


@form('pantry_cake')
def _(c):
    c.poly([(2, 6), (6, 3), (14, 3), (11, 6)], 'a')
    c.box(2, 6, 10, 13, 'm')
    c.box(2, 6, 10, 7, 'a')
    c.box(2, 9, 10, 9, 'b')
    c.box(2, 12, 10, 12, 'b')
    c.poly([(11, 6), (14, 3), (14, 10), (11, 13)], 'c')
    c.pts('b', (11, 9), (12, 8), (13, 7))
    c.pts('1', (3, 10), (4, 11), (7, 10))


@form('tea_cake')
def _(c):
    c.ell(7.5, 12.2, 6.8, 2.0, 'm')
    c.box(1, 11, 14, 12, 'm')
    c.box(3, 9, 12, 10, 'a')
    c.poly([(2, 8), (13, 1), (15, 3), (5, 9)], 'm')
    c.poly([(3, 8), (12, 3), (13, 4), (5, 8)], '1')
    c.pts('b', (5, 11), (8, 12), (11, 11), (7, 6), (10, 4), (4, 8))
    c.pts('c', (6, 9), (9, 9))
    c.box(1, 13, 14, 13, '5')


# biscuits, crackers and pills
@form('free_biscuit')
def _(c):
    c.ell(7.5, 8.5, 6.4, 6.0, 'm')
    c.ell(7.5, 8.5, 4.8, 4.4, 'a')
    c.ell(7.5, 8.5, 4.3, 3.9, '2')
    c.pts('b', (6, 7), (9, 7), (7, 9), (5, 10), (10, 10), (8, 11))
    c.ell(12.5, 3.3, 3.0, 3.0, '.')
    c.pts('a', (4, 6), (5, 5))


@form('machine_biscuit')
def _(c):
    c.box(2, 3, 13, 13, 'm')
    c.box(3, 4, 12, 4, 'a')
    for y in (6, 8, 10):
        for x in (4, 6, 8, 10):
            c.p(x, y, 'b')
    c.pts('.', (2, 3), (13, 3), (2, 13), (13, 13))
    c.pts('c', (12, 6), (12, 7), (12, 10), (12, 11), (3, 12))
    c.box(2, 13, 13, 13, '5')


@form('ledge_biscuit')
def _(c):
    c.box(0, 12, 15, 14, 'c')
    c.box(0, 12, 15, 12, 'b')
    c.box(2, 6, 13, 11, 'm')
    c.box(2, 6, 13, 6, 'a')
    c.box(2, 11, 13, 11, 'b')
    for x in (4, 6, 8, 10, 12):
        c.p(x - 1, 8, 'c')
    for x in (5, 7, 9, 11):
        c.p(x - 1, 10, 'c')
    c.pts('a', (3, 7), (4, 7))


@form('undersigned_biscuit')
def _(c):
    c.ell(7.5, 8.5, 7.0, 4.6, 'm')
    c.ell(7.5, 8.2, 5.8, 3.5, 'b')
    c.pts('a', (3, 9), (4, 8), (5, 9), (6, 7), (7, 9), (8, 8), (10, 7), (11, 8), (12, 7))
    c.line(4, 10, 11, 10, 'a')
    c.pts('c', (2, 10), (13, 9), (6, 12), (9, 12))


@form('meeting_biscuit')
def _(c):
    c.box(2, 4, 13, 6, 'm')
    c.box(2, 4, 13, 4, 'a')
    c.box(3, 7, 12, 8, 'a')
    c.box(2, 9, 13, 11, 'm')
    c.box(2, 11, 13, 11, 'b')
    c.pts('b', (4, 5), (6, 5), (8, 5), (10, 5), (12, 5), (4, 10), (7, 10), (10, 10))
    c.pts('1', (2, 7), (13, 8))
    c.pts('c', (3, 13), (12, 13), (5, 14), (10, 14))


@form('nightlight_biscuit')
def _(c):
    c.ell(7.5, 8, 6.4, 6.4, 'm')
    c.ell(11, 6, 5.0, 5.0, '.')
    c.pts('b', (3, 7), (4, 10), (6, 12), (3, 9))
    c.pts('a', (4, 6), (5, 5), (4, 8))
    c.poly([(11.5, 9.2), (12.4, 11.4), (14.5, 11.6), (12.8, 12.9), (13.4, 15), (11.5, 13.8), (9.6, 15), (10.2, 12.9), (8.5, 11.6), (10.6, 11.4)], 'a')
    c.p(11, 12, 'b')


@form('lichen_cracker')
def _(c):
    c.box(2, 3, 13, 13, 'm')
    c.pts('.', (2, 3), (3, 3), (2, 4), (13, 13), (12, 13), (13, 12), (13, 3), (2, 13))
    c.box(3, 4, 12, 4, 'a')
    c.ell(5.5, 7.5, 2.4, 1.8, 'b')
    c.ell(10, 10.5, 2.6, 2.0, 'b')
    c.pts('c', (4, 7), (6, 8), (9, 10), (11, 11), (11, 7), (5, 11))
    c.pts('a', (9, 6), (4, 11), (12, 5))


@form('square_meal')
def _(c):
    c.box(1, 5, 14, 13, 'm')
    c.box(1, 5, 14, 6, 'a')
    c.box(5, 2, 10, 4, 'b')
    c.box(6, 3, 9, 3, 'a')
    c.box(1, 8, 14, 8, 'b')
    c.box(6, 8, 9, 10, 'a')
    c.box(7, 10, 8, 10, 'b')
    c.pts('1', (2, 7), (3, 7), (2, 11))
    c.box(1, 13, 14, 13, '5')


@form('spyhole_biscuit_tin')
def _(c):
    c.box(2, 6, 13, 13, 'm')
    c.ell(7.5, 6.2, 6.5, 2.6, 'b')
    c.ell(7.5, 6.4, 5.6, 2.0, 'm')
    c.ell(7.5, 10, 3, 2.6, 'a')
    c.box(2, 12, 13, 13, 'b')
    c.pts('c', (6, 10), (7, 10), (8, 11), (7, 9))
    c.pts('1', (3, 8), (3, 9))


@form('salt_tablet')
def _(c):
    for y, dx in ((11, 0), (8, 1), (5, 0)):
        c.ell(7.5 + dx, y + 1.4, 5.8, 2.6, '4')
        c.ell(7.5 + dx, y, 5.8, 2.6, 'm')
        c.ell(7.5 + dx, y - 0.3, 4.2, 1.5, 'a')
    c.pts('c', (6, 5), (9, 5), (8, 8), (7, 11), (10, 11))


@form('lookingin_salt_tablet')
def _(c):
    c.ell(4.5, 11.5, 3.0, 3.0, 'b')
    c.ell(11, 4, 3.0, 3.0, 'm')
    for i in range(0, 8):
        c.ell(4.5 + i * 0.93, 11.5 - i * 1.07, 3.0, 3.0, 'b' if i < 4 else 'm')
    c.pts('a', (11, 2), (12, 3), (10, 3))
    c.pts('c', (7, 8), (8, 7))
    c.pts('c', (3, 13), (4, 13))


# bowls, plates and pots
def _bowl(c, cx=7.5, top=7, rx=6.5, depth=6.0, soup='a', rim='1'):
    """A bowl seen from a little above: the round belly, the rim ring and what is in it."""
    c.ell(cx, top, rx, depth, 'm', cut=lambda x, y: y < top)
    c.box(int(cx - 2), int(top + depth) - 1, int(cx + 2), int(top + depth) - 1, '4')
    c.ell(cx, top, rx, 1.8, rim)
    c.ell(cx, top + 0.2, rx - 1.0, 1.1, soup)


@form('sunday_roast')
def _(c):
    c.ell(7.5, 10.2, 7.2, 4.2, '5')
    c.ell(7.5, 9.2, 7.2, 4.2, 'm')
    c.ell(7.5, 9.3, 5.2, 2.9, '1')
    c.ell(6.2, 8.5, 2.8, 1.9, 'a')
    c.ell(10.8, 8.9, 1.8, 1.4, 'b')
    c.pts('b', (4, 10), (5, 10), (8, 11), (9, 11))
    c.pts('c', (7, 10), (11, 10), (12, 9), (3, 9))
    c.pts('1', (5, 7), (6, 7))


@form('yesterday_soup')
def _(c):
    c.line(12, 1, 8, 7, '1')
    c.line(13, 1, 9, 7, '3')
    _bowl(c, 7.5, 8, 6.5, 6.0, 'b')
    c.pts('a', (5, 8), (8, 9), (10, 8), (6, 10))
    c.pts('c', (7, 8), (9, 9), (4, 9))


@form('same_stew')
def _(c):
    c.ell(7.5, 10, 6.6, 4.8, 'm', cut=lambda x, y: y < 7)
    c.ell(7.5, 7.4, 5.8, 1.8, 'a')
    c.pts('b', (5, 7), (8, 8), (10, 7), (6, 6))
    c.pts('c', (7, 7), (9, 6))
    c.poly([(2, 5), (11, 1), (13, 3), (5, 6)], '4')
    c.poly([(3, 5), (11, 2), (12, 3), (5, 5)], '3')
    c.pts('c', (7, 2), (8, 2))
    c.pts('5', (0, 9), (0, 10), (1, 9), (14, 9), (15, 9), (15, 10))
    c.box(4, 14, 11, 14, '5')


@form('spool_soup')
def _(c):
    c.box(5, 1, 10, 1, '2')
    c.box(6, 2, 9, 6, 'b')
    for y in (3, 5):
        c.box(6, y, 9, y, 'c')
    c.box(5, 7, 10, 7, '2')
    _bowl(c, 7.5, 8, 6.6, 6.0, 'a')
    c.pts('a', (2, 9), (2, 10), (3, 10), (13, 9), (13, 10))
    c.pts('c', (5, 9), (10, 9), (8, 9))


@form('ink_noodles')
def _(c):
    c.line(12, 0, 8, 7, 'b')
    c.line(13, 1, 10, 7, 'b')
    _bowl(c, 7.5, 8, 6.6, 6.0, 'a', rim='b')
    c.ell(5, 8.3, 1.5, 0.9, 'c')
    c.pts('b', (7, 9), (8, 8), (9, 9), (10, 8), (8, 10))
    c.box(6, 13, 9, 13, 'b')


@form('marrow_broth')
def _(c):
    c.line(7, 7, 11, 2, 'c')
    c.line(8, 7, 12, 3, 'c')
    c.ell(11, 2.2, 1.7, 1.7, 'c')
    c.ell(13, 3.7, 1.7, 1.7, 'c')
    c.pts('b', (12, 3), (12, 2))
    _bowl(c, 7.5, 8, 6.6, 6.0, 'a')
    c.pts('c', (4, 8), (10, 9), (6, 9))


@form('ferrous_porridge')
def _(c):
    c.ell(12, 3.2, 1.6, 2.2, 'b')
    c.line(11, 5, 9, 8, 'c')
    _bowl(c, 7.5, 8, 6.6, 5.4, 'b', rim='b')
    c.pts('a', (4, 8), (6, 9), (9, 8), (10, 9))
    c.pts('c', (5, 9), (8, 9), (7, 8))
    c.pts('5', (0, 8), (0, 9), (1, 8), (14, 8), (15, 8), (15, 9))


@form('rime_curd')
def _(c):
    c.box(3, 7, 12, 13, 'm')
    for x in (4, 6, 8, 10):
        c.line(x, 9, x, 12, 'b')
    c.ell(7.5, 7, 5.2, 1.8, '1')
    c.ell(7.5, 5.8, 3.6, 2.2, 'a')
    c.pts('a', (7, 3), (8, 3), (7, 2), (8, 1))
    c.pts('c', (2, 5), (13, 4), (4, 3), (11, 2))
    c.pts('b', (6, 5), (9, 6))
    c.box(3, 13, 12, 13, '5')


@form('valve_soup')
def _(c):
    c.ell(10.5, 3.8, 2.6, 3.5, 'a')
    c.line(10, 2, 10, 5, 'c')
    c.line(11, 3, 11, 5, 'c')
    c.box(9, 7, 12, 7, 'b')
    c.pts('b', (9, 8), (12, 8))
    _bowl(c, 7.5, 8, 6.4, 6.0, 'a')
    c.pts('c', (3, 9), (5, 10), (13, 7), (2, 6), (4, 4))


@form('seafront_chips')
def _(c):
    for x0, y0, x1, y1 in ((4, 5, 3, 0), (6, 5, 6, 0), (8, 5, 9, 1), (10, 5, 12, 2), (5, 5, 5, 1), (9, 5, 7, 0)):
        c.line(x0, y0, x1, y1, '2')
        c.line(x0 + 1, y0, x1 + 1, y1, '1')
    c.poly([(2, 5), (14, 5), (8, 15)], 'c')
    c.box(2, 5, 13, 5, 'b')
    c.pts('b', (5, 8), (9, 8), (7, 10), (7, 7), (10, 6), (4, 6))
    c.pts('1', (3, 5), (12, 4))


@form('flashbulb_dark_broth')
def _(c):
    _bowl(c, 7.5, 8, 6.6, 6.0, 'a', rim='b')
    c.pts('b', (10, 6), (10, 7), (10, 8), (9, 7), (11, 7), (5, 9))
    c.pts('b', (3, 3), (3, 4), (2, 4), (4, 4), (3, 5), (12, 2), (13, 3), (11, 3))
    c.pts('c', (6, 11), (9, 11))


@form('insidebone_bone_broth')
def _(c):
    _bowl(c, 7.5, 7, 5.2, 6.0, 'a')
    c.pts('b', (1, 6), (0, 7), (0, 8), (1, 9), (14, 6), (15, 7), (15, 8), (14, 9))
    c.line(3, 3, 12, 6, 'b')
    c.line(3, 4, 12, 7, 'b')
    c.ell(3, 3.7, 1.4, 1.4, 'b')
    c.ell(12.5, 6.3, 1.4, 1.4, 'b')
    c.pts('c', (6, 4), (9, 6))


@form('testcard_set_supper')
def _(c):
    c.box(1, 4, 14, 13, 'c')
    c.box(1, 4, 14, 4, 'b')
    c.box(2, 5, 8, 12, 'm')
    c.box(2, 5, 8, 6, '1')
    c.box(9, 5, 13, 8, 'a')
    c.box(9, 9, 13, 12, 'b')
    c.pts('c', (4, 8), (5, 9), (6, 8), (11, 6), (11, 11))
    c.pts('1', (3, 7), (10, 6), (10, 10))
    c.box(1, 13, 14, 13, '5')


@form('closedown_late_supper')
def _(c):
    c.ell(7.5, 12.2, 7.2, 2.3, 'b')
    c.ell(7.5, 12.0, 5.6, 1.4, '1')
    c.ell(7.5, 9.5, 5.6, 5.6, 'm', cut=lambda x, y: y > 11)
    c.ell(7.5, 3.6, 1.5, 1.2, 'c')
    c.pts('1', (4, 7), (5, 6), (4, 8))
    c.pts('a', (13, 3), (14, 4), (13, 5))


# fish, sticks and rolls
@form('dried_fish')
def _(c):
    c.line(7, 0, 7, 2, 'c')
    c.pts('b', (4, 2), (5, 3), (5, 2), (10, 2), (9, 3), (10, 3))
    c.ell(7.5, 8.5, 3.4, 5.6, 'm')
    c.pts('b', (3, 8), (4, 9), (11, 8), (11, 9), (12, 9))
    for y in (6, 8, 10):
        c.line(5, y, 10, y, 'a')
    c.pts('c', (7, 13), (6, 12))
    c.pts('1', (6, 4), (6, 5))


@form('kipper')
def _(c):
    c.ell(7.5, 8.6, 6.4, 4.4, 'm')
    c.poly([(12, 8), (15, 4), (15, 13)], 'b')
    c.ell(2.2, 8.6, 1.7, 2.4, '4')
    c.line(3, 8, 13, 9, 'b')
    for x in (4, 6, 8, 10):
        c.p(x, 6, 'a')
        c.p(x, 11, 'a')
        c.p(x + 1, 7, 'a')
        c.p(x + 1, 10, 'a')
    c.pts('c', (2, 8), (1, 7))


@form('scald_lolly')
def _(c):
    c.box(4, 1, 11, 9, 'm')
    c.box(4, 1, 11, 4, 'a')
    c.pts('.', (4, 1), (11, 1), (4, 9), (11, 9))
    c.ell(11.5, 2, 2.2, 2.2, '.')
    c.box(6, 10, 8, 14, 'c')
    c.pts('b', (5, 6), (5, 7), (9, 7), (9, 8))
    c.pts('b', (7, 10), (7, 11))


@form('periwinkle_skewer')
def _(c):
    c.line(1, 14, 14, 1, 'c')
    for cx, cy in ((4.5, 10.5), (8.0, 7.2), (11.5, 3.9)):
        c.ell(cx, cy, 2.6, 2.3, 'm')
        c.pts('a', (int(cx), int(cy)), (int(cx) + 1, int(cy)), (int(cx), int(cy) + 1))
        c.p(int(cx) - 1, int(cy) + 1, 'b')
    c.ell(14, 1.5, 1.3, 1.3, 'b')


@form('seaside_rock')
def _(c):
    c.box(5, 2, 10, 12, 'm')
    for y in (4, 7, 10):
        c.line(5, y + 2, 10, y - 1, 'a')
    c.ell(7.5, 2.4, 3.0, 1.6, 'a')
    c.pts('c', (6, 2), (7, 2), (9, 2), (7, 3))
    c.poly([(4, 12), (11, 12), (14, 15), (1, 15)], 'a')
    c.pts('b', (5, 13), (7, 13), (9, 13), (4, 14), (10, 14))


@form('rice_paper_roll')
def _(c):
    _thick(c, 3, 11, 10, 4, 2.7, 'm')
    c.ell(3, 11.5, 1.6, 1.6, 'b')
    c.pts('a', (5, 8), (7, 6), (9, 4))
    c.pts('b', (5, 9), (7, 7), (8, 5))
    c.ell(11.5, 12.2, 3.0, 1.7, 'c')
    c.ell(11.0, 11.8, 1.6, 0.8, 'a')


@form('proof_roll')
def _(c):
    c.poly([(4, 3), (14, 4), (14, 13), (4, 13)], 'a')
    c.box(6, 6, 12, 10, 'b')
    c.box(6, 6, 9, 6, 'c')
    c.pts('1', (10, 8), (9, 9), (11, 9))
    c.box(1, 2, 4, 13, 'm')
    c.ell(2.5, 2.6, 2.1, 1.1, 'a')
    c.pts('c', (2, 2), (3, 2))
    c.box(1, 13, 4, 13, '4')


@form('shift_roll')
def _(c):
    c.ell(7.5, 8.6, 5.6, 3.8, 'm')
    c.poly([(0, 5), (3, 8.5), (0, 12)], 'a')
    c.poly([(16, 5), (12, 8.5), (16, 12)], 'a')
    c.line(0, 6, 3, 8, 'b')
    c.line(0, 11, 3, 9, 'b')
    c.line(15, 6, 12, 8, 'b')
    c.line(15, 11, 12, 9, 'b')
    c.box(7, 5, 8, 12, 'c')
    c.pts('1', (4, 7), (5, 6), (6, 6))


@form('cress_wrap')
def _(c):
    c.poly([(3, 6), (13, 6), (8, 15)], 'm')
    c.line(5, 8, 8, 14, 'b')
    c.ell(8, 6, 5, 1.7, '1')
    for x, y in ((5, 4), (7, 3), (9, 4), (11, 5), (6, 1), (8, 2)):
        c.line(x, 6, x, y, 'c')
        c.pts('a', (x, y), (x - 1, y + 1))
        c.p(x + 1, y, 'b')
    c.pts('b', (4, 5), (12, 4), (7, 0), (9, 1))


# sweets, jars, tins and the rest
@form('salt_lick')
def _(c):
    c.poly([(1, 6), (7, 2), (14, 5), (8, 9)], 'a')
    c.poly([(1, 6), (8, 9), (8, 15), (1, 12)], 'm')
    c.poly([(8, 9), (14, 5), (14, 11), (8, 15)], '4')
    c.ell(6.5, 5.4, 2.4, 1.2, 'b')
    c.pts('c', (7, 2), (8, 1), (9, 1), (10, 2), (10, 3))
    c.pts('b', (3, 10), (5, 12), (11, 12), (12, 9))
    c.pts('1', (2, 8), (3, 9))


@form('spun_sugar')
def _(c):
    c.poly([(5, 9), (11, 9), (8, 15)], 'b')
    c.line(5, 9, 8, 15, 'c')
    c.line(8, 9, 8, 15, 'c')
    c.ell(8, 5, 5.2, 4.3, 'm')
    c.ell(4.5, 6.6, 3.0, 2.7, 'm')
    c.ell(11.5, 6.6, 3.0, 2.7, 'm')
    c.ell(8, 8, 3.8, 1.8, 'm')
    c.pts('a', (5, 3), (7, 2), (10, 3), (4, 6), (12, 6), (8, 5), (6, 7))
    c.pts('c', (7, 3), (9, 4), (11, 7), (5, 8))


@form('flashbulb_pop_rocks')
def _(c):
    c.ell(4.5, 12, 3.0, 2.4, 'm')
    c.ell(9, 12.4, 3.2, 2.1, 'a')
    c.ell(7, 8.8, 2.6, 2.2, 'b')
    c.ell(12.2, 10, 2.0, 1.8, 'm')
    c.ell(3, 8.6, 1.5, 1.4, 'b')
    for x, y in ((3, 3), (12, 3), (8, 1)):
        c.pts('1', (x, y - 1), (x - 1, y), (x, y), (x + 1, y), (x, y + 1))
    c.pts('a', (6, 4), (10, 5), (1, 5), (14, 6))


@form('unlit_cough_sweet')
def _(c):
    c.poly([(0, 4), (4, 8), (0, 12)], 'a')
    c.poly([(16, 4), (12, 8), (16, 12)], 'a')
    c.ell(7.5, 8, 4.3, 3.8, 'm')
    c.line(0, 5, 4, 7, 'b')
    c.line(0, 11, 4, 9, 'b')
    c.line(15, 5, 11, 7, 'b')
    c.line(15, 11, 11, 9, 'b')
    c.pts('b', (7, 6), (7, 7), (7, 8), (7, 9), (6, 7), (8, 7), (6, 8), (8, 8))
    c.pts('a', (5, 6), (6, 5))


@form('drip_dew_sweet')
def _(c):
    c.ell(7.5, 10, 5.0, 4.6, 'm')
    c.poly([(7.5, 1), (4, 7.5), (11, 7.5)], 'm')
    c.line(7, 3, 5, 7, '2')
    c.pts('a', (5, 9), (5, 10), (6, 8), (7, 5), (6, 6))
    c.pts('b', (10, 12), (9, 13), (11, 10))
    c.pts('c', (8, 11), (7, 12))


@form('lure_jelly')
def _(c):
    c.box(1, 6, 14, 14, 'm')
    c.pts('.', (1, 6), (14, 6), (1, 14), (14, 14))
    c.box(3, 3, 12, 5, 'c')
    c.box(4, 2, 11, 2, 'c')
    c.line(7, 6, 7, 8, 'c')
    c.ell(7.5, 10, 3.2, 1.8, 'b')
    c.poly([(10, 10), (12, 8), (12, 12)], 'b')
    c.pts('c', (5, 10), (6, 10), (5, 12), (5, 13), (6, 13))
    c.pts('1', (2, 8), (2, 9), (2, 10), (2, 13))
    c.pts('5', *[(x, 14) for x in range(2, 14)])


@form('marrow_jelly')
def _(c):
    c.ell(7.5, 10.6, 6.6, 4.6, '5')
    c.ell(7.5, 9.0, 6.6, 4.6, 'c')
    c.ell(7.5, 9.0, 4.6, 3.1, 'm')
    c.ell(6.6, 8.2, 2.0, 1.0, 'a')
    c.ell(7.5, 9.2, 1.4, 1.0, 'b')
    c.pts('1', (3, 7), (5, 5), (4, 6))
    c.pts('b', (11, 8), (11, 10))


@form('quilters_jam')
def _(c):
    c.box(3, 7, 12, 14, 'm')
    c.box(2, 3, 13, 6, 'c')
    c.pts('c', (3, 7), (5, 7), (7, 7), (9, 7), (11, 7), (12, 7))
    for y in (3, 5):
        for x in range(2, 14, 2):
            c.p(x, y, 'a')
    for x in range(3, 14, 2):
        c.p(x, 4, 'a')
        c.p(x, 6, 'a')
    c.box(3, 7, 12, 7, 'b')
    c.box(5, 10, 10, 12, 'a')
    c.pts('b', (7, 11), (8, 11))
    c.box(3, 14, 12, 14, '5')


@form('tinned_ration')
def _(c):
    c.box(3, 3, 12, 14, 'm')
    c.box(3, 3, 12, 3, 'c')
    c.box(3, 14, 12, 14, 'c')
    c.box(3, 5, 12, 12, 'a')
    c.box(3, 8, 12, 9, 'b')
    c.pts('c', (5, 6), (6, 6), (9, 11), (10, 11))
    c.ell(7.5, 1.3, 2.4, 1.1, 'c')
    c.pts('1', (4, 7), (4, 10))


@form('tinned_peaches')
def _(c):
    c.box(2, 8, 13, 14, 'm')
    c.ell(7.5, 8, 5.9, 1.9, 'c')
    c.ell(5.5, 7.2, 2.6, 1.7, 'a')
    c.ell(9.5, 7.2, 2.6, 1.7, 'a')
    c.pts('b', (5, 7), (9, 7))
    c.poly([(11, 7), (13, 1), (15, 2), (13, 7)], 'c')
    c.box(2, 10, 13, 12, 'b')
    c.ell(7.5, 11, 1.8, 1.0, 'a')
    c.pts('1', (3, 9), (3, 13))


@form('pool_pickle')
def _(c):
    c.box(4, 3, 11, 14, 'm')
    c.box(3, 1, 12, 2, 'c')
    c.box(5, 0, 10, 0, 'c')
    c.pts('c', (12, 3), (13, 3), (13, 4))
    c.box(5, 4, 10, 13, 'b')
    c.ell(6.5, 9, 1.4, 4.2, 'a')
    c.ell(9.4, 9.4, 1.4, 4.0, 'a')
    c.pts('c', (6, 7), (6, 9), (9, 8), (9, 10))
    c.pts('1', (5, 4), (5, 5))
    c.box(4, 14, 11, 14, '5')


@form('nightlight_candle_end')
def _(c):
    c.ell(7.5, 12.8, 6.6, 1.8, 'c')
    c.ell(7.5, 12.4, 4.6, 1.0, '1')
    c.box(6, 7, 9, 12, 'm')
    c.ell(7.5, 7.2, 2.0, 0.8, '1')
    c.pts('b', (10, 8), (10, 9), (10, 10))
    c.pts('5', (7, 6), (7, 5))
    c.pts('a', (7, 4), (8, 4), (7, 3), (7, 2), (8, 3))
    c.pts('b', (8, 4), (7, 4))
    c.pts('c', (1, 11), (1, 10), (2, 9), (3, 9), (3, 12), (1, 12))


@form('ember_potato')
def _(c):
    c.ell(7.5, 10, 6.8, 4.4, 'm')
    c.ell(4.2, 8.3, 2.6, 2.2, 'm')
    c.ell(11, 8.6, 2.6, 2.0, 'm')
    c.line(4, 7, 11, 8, 'b')
    c.line(5, 8, 10, 9, 'a')
    c.pts('b', (3, 11), (7, 12), (11, 11), (5, 10), (9, 10))
    c.pts('a', (6, 6), (7, 5), (9, 7), (10, 4), (4, 4), (8, 3))
    c.box(3, 14, 12, 14, '5')


@form('soft_hail')
def _(c):
    for cx, cy, r in ((5, 10, 3.4), (10.5, 11, 3.0), (8, 5.6, 2.7), (12.5, 6, 1.6), (3, 5, 1.5)):
        c.ell(cx, cy, r, r, 'm')
        c.p(int(cx - r * 0.4), int(cy - r * 0.4), 'a')
    c.pts('b', (6, 11), (11, 12), (9, 6))
    c.pts('c', (7, 12), (12, 12))
    c.pts('a', (4, 9), (5, 9))


@form('toffee_apple')
def _(c):
    c.line(8, 0, 8, 6, 'c')
    c.line(9, 0, 9, 3, 'c')
    c.ell(7.5, 9.2, 5.8, 5.2, 'm')
    c.ell(7.5, 12.2, 5.0, 2.3, 'a')
    c.pts('a', (3, 10), (3, 11), (12, 11), (12, 12))
    c.pts('b', (4, 6), (5, 5), (4, 7), (5, 7))
    c.pts('c', (7, 6), (9, 6))
    c.pts('5', (7, 14), (8, 14))


@form('lamp_fruit')
def _(c):
    c.poly([(7.5, 2), (12, 6), (11.5, 11), (7.5, 14.5), (3.5, 11), (3, 6)], 'b')
    c.ell(7.5, 9, 3.2, 3.2, 'm')
    c.ell(7.5, 9, 1.6, 1.6, 'a')
    c.line(7, 3, 4, 10, 'c')
    c.line(8, 3, 11, 10, 'c')
    c.line(7, 3, 7, 6, 'c')
    c.pts('c', (7, 1), (8, 0), (9, 0))


@form('numbered_counted_biscuit')
def _(c):
    c.poly([(4, 2), (11.5, 2), (15, 8), (11.5, 14), (4, 14), (1, 8)], 'm')
    c.poly([(5, 3), (10.5, 3), (13.5, 8), (10.5, 13), (5, 13), (2.5, 8)], 'b')
    for x in (5, 7, 9, 11):
        c.line(x, 5, x, 10, 'c')
    c.line(4, 10, 12, 5, 'c')
    c.pts('a', (4, 4), (3, 7))
