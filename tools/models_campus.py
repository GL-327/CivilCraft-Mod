"""The finds of the lab cities as they are held in the hand, one thing from each large building of a campus (CampusFinds.java). Their pictures
in the inventory are drawn by hand in icon_campus.py. The tray and the cart that somebody rides on are at the end, for finds_props.py.
"""

import math

from models import *  # noqa: F401,F403
from models_city import drum, turned_on_lathe


# from the desks


@model('carbon_paper', kind='block', hand=0.5)
def carbon(m):
    # The blue sheet lies behind the white one and has slipped, and its upper corner has rolled up.
    m.box(3.4, -0.6, 6.9, 15.0, 12.4, 7.2, 'enamel_blue')
    m.box(3.4, 12.4, 6.9, 11.4, 14.2, 7.2, 'enamel_blue')
    for i, (x, y, a) in enumerate(((12.1, 13.0, -45), (12.9, 12.2, -45))):
        m.rbox(x, y, 6.6 - i * 0.7, 3.6 - i, 1.1, 0.9, 'enamel_purple', 'z', a)
    m.box(1.0, 1.4, 7.6, 12.6, 15.8, 7.9, 'paper')
    # What was drawn on it came through in blue: a house, a door, a tree and the measure under it.
    ink = dict(tex='enamel_blue', zc=8.0)
    for x0, y0, x1, y1 in ((3.0, 5.6, 3.0, 9.6), (8.6, 5.6, 8.6, 9.6), (3.0, 5.6, 8.6, 5.6), (2.4, 9.4, 5.8, 12.8), (5.8, 12.8, 9.2, 9.4), (5.0, 5.6, 5.0, 8.0), (6.6, 5.6, 6.6, 8.0), (5.0, 8.0, 6.6, 8.0)):
        m.bar(x0, y0, x1, y1, 0.45, 0.3, over=0.2, **ink)
    m.bar(10.8, 5.6, 10.8, 7.8, 0.45, 0.3, **ink).ring(10.8, 9.1, 1.2, 0.45, 0.3, 'enamel_blue', segs=8, zc=8.0)
    m.bar(3.0, 3.6, 10.8, 3.6, 0.35, 0.3, **ink)
    for x in (3.0, 6.9, 10.8):
        m.bar(x, 3.0, x, 4.2, 0.35, 0.3, **ink)
    m.box(4.6, 13.2, 7.3, 5.2, 16.9, 8.3, 'steel').box(7.0, 13.8, 7.3, 7.6, 16.9, 8.3, 'steel').box(4.6, 16.4, 7.3, 7.6, 17.0, 8.3, 'steel')


@model('night_slippers', kind='block', hand=0.5)
def slippers(m):
    for s, turn in ((-1, 9), (1, -7)):
        cx = 8 + s * 4.1
        at = ('y', turn, (cx, 4, 8))
        m.box(cx - 2.9, 2.2, 1.0, cx + 2.9, 3.4, 15.6, 'leather_tan', turn=at)
        m.box(cx - 2.6, 3.3, 1.4, cx + 2.6, 4.2, 15.0, 'cloth_white', turn=at)
        # The toe is covered and the heel is trodden flat.
        m.box(cx - 3.0, 3.2, 8.4, cx + 3.0, 6.8, 15.2, 'cloth_blue', turn=at)
        m.box(cx - 2.4, 6.6, 9.0, cx + 2.4, 7.7, 14.2, 'cloth_blue', turn=at)
        m.box(cx - 2.2, 3.2, 15.0, cx + 2.2, 6.0, 16.2, 'cloth_blue', turn=at)
        m.box(cx - 3.3, 3.4, 7.4, cx - 2.1, 7.4, 9.0, 'cloth_white', turn=at).box(cx + 2.1, 3.4, 7.4, cx + 3.3, 7.4, 9.0, 'cloth_white', turn=at)
        m.box(cx - 2.6, 6.8, 7.4, cx + 2.6, 8.5, 9.0, 'cloth_white', turn=at)
        m.box(cx - 3.0, 3.2, 1.0, cx + 3.0, 4.9, 2.6, 'cloth_blue', turn=at)
        m.box(cx - 1.0, 7.5, 11.0, cx + 1.0, 8.1, 13.0, 'cloth_yellow', turn=at)


@model('canteen_tray', kind='block', hand=0.5)
def tray(m):
    m.box(0.6, 2.4, 7.4, 15.4, 13.6, 8.2, 'steel')
    for box in ((0.0, 1.8, 15.4, 2.8), (0.0, 13.2, 16.0, 14.2), (0.0, 2.4, 1.0, 13.6), (15.0, 1.8, 16.0, 13.6)):
        m.box(box[0], box[1], 7.2, box[2], box[3], 9.4, 'silver')
    # Four places for food, and nobody washed it.
    for box in ((9.4, 2.8, 10.2, 13.2), (1.0, 7.6, 9.6, 8.4), (10.0, 6.6, 15.0, 7.4)):
        m.box(box[0], box[1], 8.0, box[2], box[3], 9.1, 'silver')
    for x, y, s in ((2.6, 10.2, 1.2), (4.0, 11.2, 1.1), (4.2, 9.6, 1.2), (5.6, 10.6, 1.1), (3.2, 11.8, 1.0)):
        m.rbox(x, y, 8.6, s, s, s, 'clay_green', 'z', 20)
    m.rbox(12.6, 10.2, 8.5, 3.6, 2.8, 0.9, 'clay_orange', 'z', 12)
    m.box(2.2, 3.8, 8.1, 8.2, 6.4, 8.5, 'honey')
    m.bar(11.0, 3.2, 14.2, 6.0, 0.6, 0.6, 'dark_iron', zc=8.9)


@model('stethoscope', kind='block', hand=0.5)
def listens(m):
    tube = 'clay_cyan'
    m.arc(8, 8.4, 4.6, 180, 360, 1.2, 1.2, tube, segs=9)
    m.bar(3.4, 8.2, 4.6, 14.2, 1.1, 1.1, 'silver').bar(12.6, 8.2, 11.4, 14.2, 1.1, 1.1, 'silver')
    m.bar(4.6, 14.0, 6.0, 15.4, 1.0, 1.0, 'silver').bar(11.4, 14.0, 10.0, 15.4, 1.0, 1.0, 'silver')
    m.rbox(6.4, 15.8, 8, 1.6, 1.6, 1.6, 'enamel_black', 'z', 45).rbox(9.6, 15.8, 8, 1.6, 1.6, 1.6, 'enamel_black', 'z', 45)
    m.box(7.2, 2.6, 7.2, 8.8, 4.6, 8.8, 'silver')
    # The tube goes on down, turns once round itself and ends in the round piece.
    for a, b in (((8.0, 3.2), (8.4, 0.6)), ((8.4, 0.8), (11.0, -0.6)), ((11.0, -0.6), (13.6, 0.6))):
        m.bar(a[0], a[1], b[0], b[1], 1.2, 1.2, tube, over=0.3)
    drum(m, 14.2, 2.6, 8.2, 2.9, 1.4, 'silver', 12)
    drum(m, 14.2, 2.6, 9.1, 2.3, 0.6, 'porcelain_rose', 12)
    drum(m, 14.2, 2.6, 7.0, 1.4, 1.4, 'steel', 8)


@model('chart_recorder', kind='block', hand=0.5)
def recorder(m):
    m.box(1.0, 1.0, 3.0, 15.0, 11.4, 12.6, 'enamel_light_gray')
    m.box(0.6, 0.4, 2.6, 15.4, 1.6, 13.0, 'dark_iron').box(0.6, 10.8, 2.6, 15.4, 12.0, 13.0, 'dark_iron')
    # The paper comes off a roll on top, over the front and out at the bottom.
    drum(m, 6.4, 13.0, 7.6, 2.3, 8.6, 'paper', 8, 'x')
    for x in (1.7, 11.1):
        m.box(x - 0.5, 11.6, 6.6, x + 0.5, 14.2, 8.6, 'steel')
    m.box(2.2, 2.4, 12.5, 10.6, 12.4, 12.9, 'paper').box(2.2, -1.4, 12.7, 10.6, 2.6, 13.1, 'paper')
    for i, (x0, y0, x1, y1) in enumerate(((6.2, -1.0, 6.2, 2.2), (6.2, 2.2, 4.4, 3.6), (4.4, 3.6, 8.2, 5.4), (8.2, 5.4, 5.4, 7.0), (5.4, 7.0, 7.0, 8.4))):
        m.bar(x0, y0, x1, y1, 0.5, 0.3, 'enamel_red', zc=13.15, over=0.15)
    m.bar(7.0, 8.4, 12.8, 9.6, 0.5, 0.5, 'steel', zc=13.5)
    drum(m, 12.9, 8.6, 12.9, 1.7, 0.9, 'brass', 10)
    drum(m, 12.9, 4.2, 12.8, 1.5, 0.8, 'enamel_black', 8)
    m.box(12.6, 4.0, 13.1, 13.2, 5.6, 13.5, 'enamel_white')
    m.arc(8, 12.0, 6.4, 24, 156, 0.8, 1.2, 'leather_brown', segs=7, zc=4.4)


# from the works


@model('left_handed_screwdriver', kind='held')
def screwdriver(m):
    turned_on_lathe(m, [(-0.6, 1.3), (0.4, 1.9), (2.0, 2.1), (5.2, 1.8), (6.6, 1.5), (7.4, 1.7), (8.2, 1.7)], 'enamel_orange')
    for a in range(4):
        m.rbox(8, 3.0, 8, 4.4, 4.6, 0.8, 'enamel_black', 'y', 45 * a)
    turned_on_lathe(m, [(8.0, 1.2), (8.9, 0.8)], 'steel')
    # The blade sets out straight and then goes left, which is what it is for.
    m.bar(8, 8.6, 8, 12.4, 1.1, 1.1, 'silver')
    for x0, y0, x1, y1 in ((8.0, 12.2, 6.6, 13.8), (6.6, 13.8, 6.6, 15.4), (6.6, 15.4, 8.0, 17.0), (8.0, 17.0, 8.0, 20.2)):
        m.bar(x0, y0, x1, y1, 1.1, 1.1, 'silver', over=0.25)
    m.box(7.0, 20.0, 7.7, 9.0, 21.8, 8.3, 'silver')


@model('long_weight', kind='block', hand=0.46)
def weight(m):
    turned_on_lathe(m, [(-2.6, 4.0), (-1.6, 4.4), (0.0, 3.9), (10.6, 3.6), (11.6, 4.1), (12.6, 3.2), (13.6, 1.8)], 'dark_iron')
    for y in (0.6, 9.8):
        drum(m, 8, y, 8, 4.15, 0.7, 'steel', 8, 'y')
    m.ring(8, 15.6, 2.0, 0.9, 0.9, 'steel', segs=10)
    m.box(5.4, 2.6, 11.4, 10.6, 8.4, 12.1, 'brass')
    # LONG, one letter under the other, since there was more room that way.
    for i, strokes in enumerate((((6.4, 0.2, 6.4, 1.0), (6.4, 0.2, 7.4, 0.2)), ((6.4, 0.2, 7.4, 0.2), (6.4, 1.0, 7.4, 1.0), (6.4, 0.2, 6.4, 1.0), (7.4, 0.2, 7.4, 1.0)))):
        for x0, y0, x1, y1 in strokes:
            m.bar(x0 + 1.1, 6.2 - i * 2.2 + y0, x1 + 1.1, 6.2 - i * 2.2 + y1, 0.35, 0.3, 'wood_charred', zc=12.2, over=0.1)
    for x, y in ((5.9, 3.1), (10.1, 3.1), (5.9, 7.9), (10.1, 7.9)):
        m.box(x - 0.3, y - 0.3, 11.9, x + 0.3, y + 0.3, 12.4, 'steel')


@model('wind_up_torch', kind='block', hand=0.5)
def torch(m):
    # It lies pointing at whoever looks, a little to the side, so that the lens and the crank both show.
    for z0, z1, r, tex in ((1.0, 9.0, 2.7, 'copper'), (9.0, 11.0, 3.2, 'riveted_brass'), (11.0, 14.4, 4.2, 'copper'), (14.2, 15.2, 4.6, 'brass')):
        drum(m, 6.6, 8.4, (z0 + z1) / 2, r, z1 - z0, tex, 10)
    drum(m, 6.6, 8.4, 15.1, 3.7, 0.7, 'lens_glow', 10, glow=True)
    drum(m, 6.6, 8.4, 0.9, 2.2, 0.8, 'dark_iron', 8)
    for z in (3.0, 5.0, 7.0):
        drum(m, 6.6, 8.4, z, 2.95, 0.5, 'dark_iron', 10)
    m.box(9.0, 7.6, 5.4, 10.6, 9.2, 7.0, 'steel')
    m.box(10.4, 7.7, 5.6, 11.2, 13.6, 6.8, 'steel')
    m.box(11.0, 12.2, 5.4, 14.4, 13.8, 7.0, 'wood_oak').box(14.2, 12.0, 5.2, 14.9, 14.0, 7.2, 'brass')
    m.box(5.6, 11.0, 10.8, 7.6, 12.4, 13.0, 'enamel_red')


@model('cart_key', kind='block', hand=0.5)
def key(m):
    m.ring(6.2, 12.4, 2.6, 1.0, 1.0, 'steel', segs=10)
    turn = ('z', -14, (6.2, 10.6, 8))
    m.box(4.6, 7.4, 7.4, 7.8, 10.6, 8.6, 'enamel_black', turn=turn).box(5.6, -1.0, 7.5, 6.8, 7.6, 8.5, 'silver', turn=turn)
    for y, w in ((-0.8, 2.2), (1.0, 1.4), (2.8, 2.0)):
        m.box(6.6, y, 7.6, 6.7 + w, y + 0.9, 8.4, 'silver', turn=turn)
    # The tag, with its number.
    tag = ('z', 16, (8.4, 11.4, 9))
    m.box(8.2, 1.6, 8.8, 14.6, 10.2, 9.5, 'enamel_orange', turn=tag).box(9.4, 10.0, 8.8, 13.4, 11.4, 9.5, 'enamel_orange', turn=tag)
    m.box(8.9, 2.3, 9.4, 13.9, 9.6, 9.7, 'enamel_white', turn=tag)
    m.box(10.0, 5.4, 9.6, 10.9, 9.0, 9.95, 'enamel_black', turn=tag).box(10.0, 5.0, 9.6, 13.2, 5.9, 9.95, 'enamel_black', turn=tag)
    m.box(11.9, 3.2, 9.6, 12.8, 8.0, 9.95, 'enamel_black', turn=tag)
    m.bar(7.4, 13.4, 10.6, 11.8, 0.6, 0.6, 'steel', zc=9.0)


@model('leaky_can', kind='block', hand=0.5)
def can(m):
    turned_on_lathe(m, [(1.0, 4.3), (2.2, 4.5), (9.4, 4.1), (10.6, 4.4), (11.2, 4.4)], 'enamel_green', cx=6.4)
    for y in (2.0, 9.9):
        drum(m, 6.4, y, 8, 4.65, 0.6, 'copper_patina', 8, 'y')
    drum(m, 6.4, 10.9, 8, 3.7, 0.5, 'crystal_blue', 8, 'y')
    m.bar(9.8, 3.4, 15.4, 11.6, 1.7, 1.7, 'enamel_green')
    m.rbox(16.1, 12.6, 8, 2.0, 3.6, 3.6, 'copper', 'z', -34)
    m.arc(6.4, 10.4, 4.4, 20, 160, 0.9, 1.3, 'copper', segs=7)
    m.arc(2.2, 6.6, 3.2, 90, 270, 0.9, 1.3, 'copper', segs=7)
    # It has been mended twice and it still drips.
    m.rbox(5.4, 5.6, 12.1, 2.4, 2.0, 0.5, 'steel', 'z', 14)
    for x, y, z, s in ((8.2, 0.0, 10.6, 0.9), (8.0, -1.8, 10.9, 0.7), (4.2, -0.2, 9.8, 0.7), (17.6, 10.6, 8.4, 0.8), (18.4, 8.8, 7.6, 0.7), (17.4, 8.0, 8.8, 0.6)):
        m.rbox(x, y, z, s, s * 1.3, s, 'crystal_blue', 'y', 45)


# what is ridden, for finds_props.py. The front is +Z.


def tray_flat(m):
    """The tray on the ground with somebody on it: a block wide, a little longer and an edge all round."""
    m.box(0.0, 7.0, -3.0, 16.0, 7.8, 19.0, 'steel')
    m.box(-0.8, 7.2, -3.8, 0.4, 9.4, 19.8, 'silver').box(15.6, 7.2, -3.8, 16.8, 9.4, 19.8, 'silver')
    m.box(0.4, 7.2, -3.8, 15.6, 9.4, -2.6, 'silver')
    m.rbox(8, 8.6, 19.8, 15.4, 3.4, 1.0, 'silver', 'x', 28)
    m.box(0.4, 7.6, 13.4, 15.6, 8.5, 14.2, 'silver').box(7.6, 7.6, 14.0, 8.4, 8.5, 19.0, 'silver')
    for x, z in ((2.4, 16.0), (4.2, 17.2), (3.6, 15.2)):
        m.rbox(x, 8.4, z, 1.1, 1.1, 1.1, 'clay_green', 'y', 20)


def cart_body(m):
    """The site cart without its wheels, at four fifths of its size. The ground is at 0 and the driver sits in the middle."""
    # The pan between the wheels and the arches over them.
    m.box(1.4, 2.6, -7.0, 14.6, 4.6, 20.0, 'dark_iron')
    m.box(0.0, 4.4, -8.0, 16.0, 6.0, 20.4, 'enamel_white')
    m.box(-0.6, 5.0, -8.4, 16.6, 5.7, 20.8, 'enamel_orange')
    m.box(0.6, 3.0, 19.8, 15.4, 5.0, 21.6, 'hazard_stripe').box(0.6, 3.0, -9.4, 15.4, 5.0, -7.8, 'hazard_stripe')
    # The nose slopes up to the windscreen and has a face.
    m.box(0.2, 5.8, 15.0, 15.8, 9.6, 20.2, 'enamel_white').box(0.8, 9.4, 14.2, 15.2, 12.0, 18.2, 'enamel_white')
    m.box(2.4, 6.6, 20.0, 13.6, 7.6, 20.5, 'dark_iron')
    for x in (3.0, 13.0):
        drum(m, x, 8.6, 20.3, 1.5, 0.9, 'silver', 8)
        drum(m, x, 8.6, 20.8, 1.1, 0.5, 'lens_glow', 8, glow=True)
    m.box(5.6, 8.0, 20.0, 10.4, 9.3, 20.5, 'enamel_orange')
    # Two benches with backs, the second one behind the first.
    for z in (8.0, -2.8):
        m.box(1.2, 5.8, z - 4.2, 14.8, 9.4, z + 2.6, 'enamel_light_gray')
        m.box(0.8, 9.2, z - 4.2, 15.2, 10.8, z + 3.2, 'leather_brown')
        m.rbox(8, 14.0, z - 4.6, 14.2, 7.0, 1.4, 'leather_brown', 'x', -8)
        for x in (1.0, 14.0):
            m.box(x, 10.6, z - 3.4, x + 1.0, 13.4, z - 2.4, 'dark_iron').box(x, 13.0, z - 3.6, x + 1.0, 14.0, z + 1.6, 'dark_iron')
    # The wheel to steer with, on its column.
    m.rbox(5.4, 13.2, 13.6, 0.9, 5.0, 0.9, 'dark_iron', 'x', -32)
    m.rbox(5.4, 15.6, 12.2, 4.8, 0.7, 4.8, 'enamel_black', 'x', 38)
    # The roof on four posts. The lower half of the windscreen has its glass.
    for x in (0.4, 14.8):
        m.box(x, 5.8, -7.6, x + 0.8, 29.4, -6.8, 'steel')
        m.rbox(x + 0.4, 20.6, 15.8, 0.8, 18.0, 0.8, 'steel', 'x', -9)
    m.rbox(8, 14.6, 16.7, 13.6, 5.4, 0.35, 'glass', 'x', -9)
    m.box(0.8, 17.3, 15.8, 15.2, 17.9, 16.6, 'steel')
    m.box(-0.6, 29.2, -8.8, 16.6, 30.4, 15.6, 'enamel_white').box(-0.9, 28.8, -9.2, 16.9, 29.5, 16.0, 'enamel_orange')
    drum(m, 8, 31.0, 3.0, 1.6, 1.3, 'energy_amber', 8, 'y', glow=True)
    # A plate for the number.
    m.box(0.6, 6.0, -9.0, 15.4, 9.0, -8.2, 'enamel_white').box(5.8, 6.4, -9.2, 10.2, 8.6, -8.9, 'paper')


def cart_wheel(m):
    """One wheel, turning about X, with bolts so that you can see it turn."""
    drum(m, 8, 8, 8, 5.4, 3.0, 'enamel_black', 12, 'x')
    drum(m, 8, 8, 8, 3.4, 3.4, 'silver', 8, 'x')
    drum(m, 8, 8, 8, 1.2, 3.9, 'enamel_orange', 6, 'x')
    for a in range(0, 360, 90):
        t = math.radians(a)
        m.box(6.1, 8 + 2.2 * math.cos(t) - 0.4, 8 + 2.2 * math.sin(t) - 0.4, 9.9, 8 + 2.2 * math.cos(t) + 0.4, 8 + 2.2 * math.sin(t) + 0.4, 'dark_iron')
