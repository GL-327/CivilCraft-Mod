"""The finds of the server world as they are held in the hand, one thing from each kind of place (SiteFinds.java). Their pictures in the
inventory are drawn by hand in icon_finds.py, and what comes out of them when they are used is in finds_props.py.
"""

import math

from models import *  # noqa: F401,F403
from models_city import drum, turned_on_lathe


# for getting about


@model('spare_span', kind='block', hand=0.5)
def span(m):
    # A bridge rolled up: boards laid round and round, with the last three hanging out of the roll.
    for r, n, start in ((6.0, 12, 0), (4.1, 9, 14), (2.4, 6, 4)):
        for i in range(n):
            a = 360 / n * i + start
            t = math.radians(a)
            m.rbox(8 + r * math.cos(t), 7.6 + r * math.sin(t), 8, 1.1, 2 * r * math.pi / n * 0.92, 12.0, 'wood_dark_oak' if i % 4 == 0 else 'wood_spruce', 'z', a, uv=(3, 3))
    for i, (x, y) in enumerate(((10.4, 1.4), (13.0, 1.15), (15.6, 1.0))):
        m.rbox(x, y, 8, 2.3, 1.1, 12.0, 'wood_spruce' if i else 'wood_dark_oak', 'z', -4, uv=(3, 3))
    for z in (4.2, 11.8):
        m.ring(8, 7.6, 6.75, 0.6, 1.0, 'wrap_cord', segs=14, zc=z)
        m.box(9.0, 1.7, z - 0.5, 16.6, 2.1, z + 0.5, 'wrap_cord')


@model('last_step', kind='block', hand=0.46)
def step(m):
    m.box(0.6, 2.0, 1.4, 15.4, 8.0, 14.6, 'stone_brick')
    m.box(0.6, 8.0, 7.6, 15.4, 14.0, 14.6, 'stone_brick')
    # The treads are a finger wider than what carries them.
    m.box(0.1, 7.5, 0.8, 15.9, 8.6, 8.0, 'stone_polished').box(0.1, 13.5, 7.0, 15.9, 14.6, 14.8, 'stone_polished')
    for x, y, z, s in ((3.4, 0.6, 5.0, 1.5), (8.2, -0.4, 9.4, 1.9), (12.4, 0.4, 6.6, 1.2), (6.0, -2.0, 11.2, 1.1), (10.6, -2.6, 7.8, 0.9)):
        m.rbox(x, y, z, s, s, s, 'stone', 'y', 24)


@model('well_cup', kind='block', hand=0.5)
def cup(m):
    turned_on_lathe(m, [(0.4, 3.6), (1.4, 4.3), (3.4, 4.8), (6.0, 5.1), (8.0, 5.1)], 'wood_oak', cx=7.4)
    for y in (2.6, 6.8):
        drum(m, 7.4, y, 8, 5.25, 0.8, 'silver', 8, 'y')
    drum(m, 7.4, 7.9, 8, 4.4, 0.5, 'crystal_blue', 8, 'y')
    m.arc(12.2, 4.8, 2.9, -90, 90, 1.1, 1.8, 'wood_dark_oak', segs=6)
    # What is in it stands up out of it.
    turned_on_lathe(m, [(7.8, 3.0), (9.0, 2.3), (12.6, 2.1), (15.4, 2.2), (17.0, 1.7), (17.8, 0.9), (18.4, 0.9)], 'crystal_blue', cx=7.4)
    for x, y, z, s in ((4.6, 13.4, 6.6, 0.8), (10.4, 15.6, 9.0, 0.9), (9.6, 11.0, 5.6, 0.6)):
        m.rbox(x, y, z, s, s, s, 'crystal_blue', 'y', 45)


@model('porters_keys', kind='block', hand=0.5)
def keys(m):
    m.ring(8, 11.4, 4.2, 0.9, 0.9, 'steel', segs=12)
    for x, z, lean, long, tex, bow in ((4.6, 7.0, -16, 8.6, 'silver', 1.8), (7.0, 9.0, -5, 9.6, 'steel', 1.7), (9.4, 7.2, 7, 8.2, 'silver', 1.6), (11.8, 8.8, 20, 9.2, 'brass', 1.9)):
        turn = ('z', lean, (x, 8.6, z))
        for dx, dy in ((-bow, 0), (bow, 0), (0, bow), (0, -bow)):
            w, h = (0.8, 2 * bow + 0.8) if dx else (2 * bow + 0.8, 0.8)
            m.box(x + dx - w / 2, 7.0 + dy - h / 2, z - 0.45, x + dx + w / 2, 7.0 + dy + h / 2, z + 0.45, tex, turn=turn)
        m.box(x - 0.5, 7.0 - bow - long, z - 0.45, x + 0.5, 7.0 - bow, z + 0.45, tex, turn=turn)
        for i, w in enumerate((2.2, 1.4)):
            y = 7.0 - bow - long + 0.2 + i * 1.7
            m.box(x + 0.3, y, z - 0.4, x + 0.5 + w, y + 0.9, z + 0.4, tex, turn=turn)


# for the farm


@model('twin_bell', kind='block', hand=0.48)
def twins(m):
    for s in (-1, 1):
        cx, lean = 8 + s * 3.6, s * 9
        for y, r in ((1.6, 3.6), (2.6, 3.2), (3.8, 2.9), (5.4, 2.6), (7.0, 2.2), (8.2, 1.5)):
            m.rbox(cx, y, 8, 2 * r, 1.5, 2 * r * 0.72, 'gold', 'z', lean)
            m.rbox(cx, y, 8, 2 * r * 0.72, 1.48, 2 * r, 'gold', 'z', lean)
        m.rbox(cx + s * 0.1, 0.9, 8, 7.7, 0.8, 5.6, 'brass', 'z', lean).rbox(cx + s * 0.1, 0.88, 8, 5.6, 0.8, 7.7, 'brass', 'z', lean)
        m.rbox(cx + s * 0.3, 0.0, 8, 1.4, 1.6, 1.4, 'dark_iron', 'z', lean)
        m.bar(8, 11.4, cx - s * 0.9, 8.8, 0.9, 0.9, 'cloth_red')
        m.arc(8 + s * 2.2, 12.6, 1.9, 0, 360, 0.9, 1.2, 'cloth_red', segs=8)
        m.bar(8, 11.6, 8 + s * 2.6, 8.4, 1.0, 0.5, 'cloth_red', zc=6.6)
    m.box(7.0, 10.8, 6.8, 9.0, 12.8, 9.2, 'cloth_red')


@model('air_hole_jar', kind='block', hand=0.5)
def jar(m):
    turned_on_lathe(m, [(0.6, 5.0), (1.6, 5.5), (9.6, 5.5), (10.8, 4.8), (11.8, 4.2), (12.4, 4.2)], 'glass')
    drum(m, 8, 1.6, 8, 4.7, 1.8, 'hay', 8, 'y')
    drum(m, 8, 3.0, 8, 3.6, 1.2, 'hay', 8, 'y')
    m.bar(6.8, 3.6, 5.6, 7.8, 0.6, 0.6, 'moss', zc=7.4).bar(6.0, 6.4, 8.0, 8.4, 0.6, 0.6, 'moss', zc=7.4)
    m.box(7.2, 7.4, 6.6, 9.4, 8.0, 8.4, 'leaf', turn=('z', 24, (8, 7.6, 7.4))).box(4.2, 7.0, 6.6, 6.2, 7.6, 8.4, 'leaf', turn=('z', -20, (5.4, 7.2, 7.4)))
    drum(m, 8, 12.8, 8, 4.9, 1.6, 'wood_oak', 8, 'y')
    for x, z in ((6.0, 6.4), (9.8, 6.2), (8.0, 8.2), (6.2, 10.0), (10.0, 9.8)):
        m.box(x - 0.5, 13.55, z - 0.5, x + 0.5, 13.72, z + 0.5, 'wood_charred')
    m.box(5.4, 4.4, 2.0, 10.6, 7.6, 2.5, 'paper')
    m.box(6.2, 6.2, 1.9, 9.8, 6.7, 2.2, 'dark_iron').box(6.2, 5.2, 1.9, 8.6, 5.7, 2.2, 'enamel_red')


@model('closure_notice', kind='block', hand=0.5)
def notice(m):
    m.box(2.0, 1.0, 7.4, 14.0, 15.4, 8.4, 'wood_spruce')
    for z in (7.1, 8.4):
        m.box(2.8, 1.8, z, 13.2, 14.6, z + 0.3, 'paper')
        m.box(2.8, 11.4, z - 0.05, 13.2, 14.0, z + 0.35, 'hazard_stripe')
        for y, w in ((9.4, 8.0), (7.6, 6.2), (5.8, 7.4), (4.0, 4.6)):
            m.box(4.0, y, z - 0.05, 4.0 + w, y + 0.8, z + 0.35, 'enamel_black')
    drum(m, 8, 14.9, 8, 0.9, 2.4, 'steel', 8)


@model('honest_scales', kind='block', hand=0.5)
def scales(m):
    turned_on_lathe(m, [(0.4, 4.2), (1.4, 3.4), (2.2, 1.6), (3.4, 0.9), (13.4, 1.4), (14.6, 1.4)], 'brass')
    m.box(-0.6, 13.0, 7.3, 16.6, 14.4, 8.7, 'gold')
    m.rbox(8, 15.4, 8, 1.7, 1.7, 1.7, 'gold', 'z', 45)
    for x in (0.6, 15.4):
        m.box(x - 0.6, 12.4, 7.0, x + 0.6, 14.8, 9.0, 'brass')
        for dx, dz in ((-2.6, 0), (2.6, 0)):
            m.bar(x, 12.6, x + dx, 6.6, 0.35, 0.35, 'steel')
        m.box(x - 0.2, 6.6, 5.4, x + 0.2, 12.6, 5.8, 'steel', turn=('x', 22, (x, 12.6, 8)))
        m.box(x - 0.2, 6.6, 10.2, x + 0.2, 12.6, 10.6, 'steel', turn=('x', -22, (x, 12.6, 8)))
        drum(m, x, 6.2, 8, 3.2, 0.7, 'silver', 8, 'y')
        drum(m, x, 5.7, 8, 2.3, 0.6, 'silver', 8, 'y')
    m.rbox(0.6, 7.2, 8, 1.8, 1.5, 1.8, 'wood_oak', 'y', 20)
    m.rbox(15.4, 7.2, 8, 1.8, 1.5, 1.8, 'wood_oak', 'y', 20)


# for building


@model('this_way_up', kind='block', hand=0.5)
def strap(m):
    points = [(3.4, 1.8), (2.0, 4.0), (2.0, 12.0), (3.6, 14.2), (12.4, 14.2), (14.0, 12.0), (14.0, 4.0), (12.6, 1.8), (3.4, 1.8)]
    m.path(points, 1.3, 5.2, 'leather_brown')
    for z in (5.2, 10.8):
        m.path(points, 1.5, 0.5, 'leather_tan', zc=z)
    m.box(12.6, 6.6, 4.8, 15.4, 7.6, 11.2, 'steel').box(12.6, 10.4, 4.8, 15.4, 11.4, 11.2, 'steel')
    m.box(12.6, 7.0, 4.8, 15.4, 11.0, 5.8, 'steel').box(12.6, 7.0, 10.2, 15.4, 11.0, 11.2, 'steel')
    m.box(12.9, 8.7, 5.4, 15.8, 9.3, 10.6, 'brass')
    # The label shows which way that is.
    for z in (4.7, 10.9):
        m.box(3.2, 0.6, z, 9.8, 7.6, z + 0.4, 'enamel_white')
        m.box(5.9, 1.6, z - 0.1, 7.1, 5.2, z + 0.5, 'enamel_red')
        for i, w in enumerate((4.4, 3.0, 1.4)):
            m.box(6.5 - w / 2, 4.0 + i * 0.9, z - 0.1, 6.5 + w / 2, 4.95 + i * 0.9, z + 0.5, 'enamel_red')


@model('surveyors_twine', kind='block', hand=0.48)
def twine(m):
    for axis, a, r in (('y', 0, 5.6), ('y', 45, 5.6), ('x', 45, 5.6), ('z', 45, 5.6)):
        m.rbox(7.4, 6.4, 8, r * 1.5, r * 1.5, r * 1.5, 'gold_thread', axis, a)
    for tilt in (-34, 8, 48):
        for i in range(10):
            t = math.radians(36 * i)
            x, z = 5.75 * math.cos(t), 5.75 * math.sin(t)
            y = 6.4 + x * math.tan(math.radians(tilt)) * 0.55
            m.rbox(7.4 + x, y, 8 + z, 0.8, 0.9, 3.9, 'gold_thread', 'y', -36 * i)
    m.bar(9.0, 4.0, 14.6, 15.0, 1.3, 1.3, 'steel', zc=6.6)
    m.rbox(14.9, 15.6, 6.6, 3.0, 1.2, 2.4, 'dark_iron', 'z', -27)
    m.path([(10.4, 1.2), (13.0, 0.7), (15.6, 1.6)], 0.7, 0.7, 'gold_thread', zc=9.6)


@model('proof_stamp', kind='block', hand=0.5)
def stamp(m):
    m.box(2.2, 0.6, 3.6, 13.8, 2.2, 12.4, 'enamel_black')
    m.box(1.8, 2.0, 3.2, 14.2, 4.8, 12.8, 'wood_mahogany')
    m.box(1.6, 4.4, 3.0, 14.4, 5.2, 13.0, 'silver')
    turned_on_lathe(m, [(5.0, 3.2), (6.0, 2.0), (7.4, 1.4), (10.0, 1.7), (11.0, 2.8), (12.4, 3.4), (14.0, 3.4), (15.2, 2.7), (16.0, 1.6), (16.6, 1.6)], 'wood_mahogany')
    drum(m, 8, 10.3, 8, 1.95, 0.6, 'brass', 8, 'y')
    # The house on it, the wrong way round as it has to be.
    m.box(5.6, 0.2, 5.6, 10.4, 0.7, 9.4, 'enamel_gray')
    m.box(7.2, 0.15, 9.2, 8.8, 0.7, 11.0, 'enamel_gray')


@model('pocket_of_light', kind='block', hand=0.5)
def pouch(m):
    turned_on_lathe(m, [(0.4, 4.2), (1.4, 5.6), (3.2, 6.2), (6.0, 5.8), (8.0, 4.4), (9.2, 3.4), (10.4, 4.2), (11.4, 4.2)], 'felt_plum')
    drum(m, 8, 9.4, 8, 3.9, 0.9, 'gold_thread', 8, 'y')
    m.bar(4.6, 9.2, 3.2, 5.8, 0.6, 0.6, 'gold_thread', zc=4.4).bar(4.9, 9.2, 5.4, 6.2, 0.6, 0.6, 'gold_thread', zc=4.2)
    drum(m, 8, 11.0, 8, 3.2, 1.2, 'lens_glow', 8, 'y', glow=True)
    drum(m, 8, 12.2, 8, 2.0, 1.4, 'lens_glow', 8, 'y', glow=True)
    for x, y, z, s in ((8.0, 14.4, 8.0, 1.5), (5.2, 13.8, 7.0, 0.9), (10.8, 14.2, 8.8, 1.0), (7.2, 16.6, 9.0, 0.8), (9.6, 17.6, 7.2, 0.6)):
        m.rbox(x, y, z, s, s, s, 'lens_glow', 'y', 45, glow=True)


@model('spare_hand', grip=(8.0, -1.0), scale=0.85, eye_scale=0.4)
def hand(m):
    # Fired like good china, with the cuff it came in and the tag that says how many there are.
    m.rod(8, -5.0, 3.4, 4.4, 'cloth_cyan', depth=3.6)
    m.box(5.2, 2.6, 5.7, 10.8, 4.0, 10.3, 'cloth_white')
    m.box(5.8, 3.6, 6.4, 10.2, 5.4, 9.6, 'porcelain_rose')
    m.box(4.4, 5.0, 6.2, 11.6, 12.4, 9.8, 'porcelain_rose')
    for x, long, lean in ((5.2, 5.6, 6), (7.1, 7.0, 2), (9.0, 6.6, -2), (10.8, 5.0, -7)):
        pivot = (x, 12.2, 8)
        m.box(x - 0.85, 12.0, 7.0, x + 0.85, 12.2 + long * 0.55, 9.0, 'porcelain_rose', turn=('z', lean, pivot))
        m.box(x - 0.75, 12.0 + long * 0.55, 7.1, x + 0.75, 12.2 + long, 8.9, 'porcelain_rose', turn=('z', lean * 1.6, pivot))
        m.box(x - 0.45, 11.2 + long, 6.95, x + 0.45, 12.0 + long, 7.2, 'satin_pink', turn=('z', lean * 1.6, pivot))
    m.box(11.0, 6.4, 7.0, 12.9, 10.6, 9.2, 'porcelain_rose', turn=('z', -36, (11.4, 6.8, 8)))
    m.box(11.1, 10.2, 7.1, 12.7, 13.0, 9.1, 'porcelain_rose', turn=('z', -24, (11.4, 6.8, 8)))
    m.path([(5.6, 1.4), (3.4, 0.2), (2.6, -2.0)], 0.5, 0.5, 'wrap_cord', zc=6.0)
    m.box(1.0, -6.0, 5.7, 4.2, -1.8, 6.1, 'paper', turn=('z', 8, (2.6, -2, 6)))
    m.box(1.8, -4.6, 5.6, 3.4, -4.0, 6.2, 'enamel_black', turn=('z', 8, (2.6, -2, 6)))


# for keeping watch


@model('keepers_wick', kind='block', hand=0.5)
def wick(m):
    turned_on_lathe(m, [(0.4, 5.6), (1.4, 5.0), (2.0, 3.8), (3.2, 4.2), (5.6, 4.0), (6.4, 2.8), (7.4, 1.6), (8.6, 1.6)], 'brass')
    drum(m, 8, 3.4, 8, 4.4, 0.7, 'gold', 8, 'y')
    drum(m, 8, 0.8, 8, 5.9, 0.6, 'gold', 8, 'y')
    m.arc(13.4, 3.4, 2.4, -120, 120, 0.9, 1.4, 'brass', segs=7)
    m.rod(8, 8.2, 10.0, 0.8, 'wood_charred')
    for y0, y1, w in ((9.2, 10.4, 2.6), (10.2, 13.2, 3.8), (13.0, 15.0, 2.9), (14.8, 16.6, 1.9), (16.4, 18.0, 0.9)):
        m.rbox(8, (y0 + y1) / 2, 8, w, y1 - y0, w, 'enamel_orange', 'y', 45, glow=True)
    m.rbox(8, 11.8, 8, 1.6, 3.4, 4.3, 'enamel_yellow', 'y', 0, glow=True).rbox(8, 11.8, 8, 4.3, 3.4, 1.6, 'enamel_yellow', 'y', 0, glow=True)


@model('doorstop', kind='block', hand=0.5)
def wedge(m):
    # A wedge out of thin slices, thick end to the back, with the dent of the door along its slope.
    n = 12
    for i in range(n):
        x0, x1 = 0.4 + 15.2 / n * i, 0.4 + 15.2 / n * (i + 1) + 0.02
        m.box(x0, 1.0, 4.4, x1, 2.2 + 8.6 * (i + 0.6) / n, 11.6, 'wood_oak', uv=(2 + i, 4))
    m.bar(1.2, 3.0, 15.4, 11.0, 0.7, 7.5, 'wood_spruce')
    m.bar(6.2, 6.4, 7.8, 7.3, 0.6, 7.7, 'wood_charred').bar(9.0, 7.95, 10.2, 8.65, 0.6, 7.7, 'wood_charred')
    m.box(12.4, 1.6, 4.1, 15.0, 7.0, 4.5, 'enamel_white').box(12.9, 2.6, 4.0, 14.5, 6.0, 4.4, 'enamel_black')
    m.box(0.0, 0.5, 4.6, 15.6, 1.2, 11.4, 'dark_iron')


@model('range_card', kind='block', hand=0.5)
def card(m):
    m.box(1.4, 1.6, 7.6, 14.6, 14.8, 8.4, 'wood_birch')
    for z in (7.3, 8.4):
        m.box(1.9, 2.1, z, 14.1, 14.3, z + 0.3, 'paper')
        for r, a0, a1 in ((9.6, 52, 128), (7.0, 48, 132), (4.4, 40, 140)):
            m.arc(8, 4.4, r, a0, a1, 0.6, 0.42, 'enamel_blue', segs=6, zc=z + 0.15)
        m.box(7.7, 2.8, z - 0.05, 8.3, 13.6, z + 0.35, 'enamel_black')
        for x, y in ((3.4, 3.2), (10.2, 3.2)):
            m.box(x, y, z - 0.05, x + 2.6, y + 0.6, z + 0.35, 'enamel_black').box(x, y + 1.4, z - 0.05, x + 1.7, y + 2.0, z + 0.35, 'enamel_black')
        m.gem(8, 4.4, 1.7, 0.6, 'enamel_red', zc=z + 0.15)
    m.box(6.0, 14.0, 6.9, 10.0, 15.4, 9.1, 'steel').box(6.8, 15.2, 7.3, 9.2, 16.4, 8.7, 'steel')
