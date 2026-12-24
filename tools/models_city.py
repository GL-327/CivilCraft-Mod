"""The goods of the city: one thing from each house in the Capitol, as they are held in the hand. Their pictures in the inventory are drawn
by hand in icon_city.py, and what comes out of them when they are used is in city_props.py.

Things that are carried (a coin, a bell, a book) are of kind block. Things that are swung or pointed are held and stand upright.
"""

import math

from models import *  # noqa: F401,F403


def drum(m, cx, cy, cz, r, depth, tex, sides=8, axis='z', start=0.0, **more):
    """A disc or a barrel with straight sides: bars laid across each other, so that the rim is a true polygon."""
    across = 2 * r * math.tan(math.pi / sides)
    more.setdefault('uv', (1.4, 5.6))
    for i in range(sides // 2):
        a, d = start + 360 / sides * i, depth + 0.014 * i
        if axis == 'z':
            m.rbox(cx, cy, cz, 2 * r, across, d, tex, 'z', a, **more)
        elif axis == 'x':
            m.rbox(cx, cy, cz, d, 2 * r, across, tex, 'x', a, **more)
        else:
            m.rbox(cx, cy, cz, 2 * r, d, across, tex, 'y', a, **more)


def turned_on_lathe(m, profile, tex, cx=8.0, cz=8.0, sides=8, **more):
    """A round thing standing upright, from (height, radius) pairs. A row can name its own material."""
    for (y0, r0, *own), (y1, *_) in zip(profile, profile[1:]):
        drum(m, cx, (y0 + y1) / 2, cz, r0, y1 - y0 + 0.02, own[0] if own else tex, sides, 'y', **more)


# carried


@model('handcar_whistle', kind='block', hand=0.46)
def whistle(m):
    # The barrel lies on its side, so that its round face is what you see.
    drum(m, 9.6, 6.4, 8, 4.6, 6.0, 'enamel_cyan', 12)
    for z in (4.9, 11.1):
        drum(m, 9.6, 6.4, z, 4.9, 0.8, 'brass', 12)
        drum(m, 9.6, 6.4, z, 1.7, 1.5, 'gold', 8)
    m.box(1.2, 7.4, 5.2, 9.8, 11.0, 10.8, 'enamel_cyan')
    m.box(-0.8, 7.7, 5.5, 1.6, 10.7, 10.5, 'brass')
    m.box(-1.1, 8.6, 6.2, -0.7, 9.8, 9.8, 'wood_charred')
    m.box(4.0, 10.9, 5.0, 5.2, 11.3, 11.0, 'brass')
    m.box(5.6, 10.6, 5.9, 8.0, 11.15, 10.1, 'wood_charred')
    m.ring(14.6, 2.7, 1.9, 0.7, 0.7, 'brass', segs=8)


@model('overdue_book', kind='block', hand=0.5)
def book(m):
    m.box(3.0, 1.0, 5.4, 13.2, 14.6, 6.4, 'cloth_blue')
    m.box(3.0, 1.0, 9.6, 13.2, 14.6, 10.6, 'cloth_blue')
    m.box(2.3, 1.0, 5.6, 3.4, 14.6, 10.4, 'enamel_blue')
    m.box(3.3, 1.6, 6.3, 12.6, 14.0, 9.7, 'paper')
    for i, x in enumerate((6.75, 7.45, 8.15, 8.85)):
        m.box(3.4, 1.55, x, 12.65, 14.05, x + 0.3, 'satin_cream')
    for y in (3.0, 6.9, 10.8):
        m.box(2.0, y, 5.2, 3.7, y + 1.1, 10.8, 'gold')
    for x, y in ((12.0, 1.0), (12.0, 13.4)):
        m.box(x, y, 5.1, 13.5, y + 1.2, 10.9, 'gold')
    # A lozenge in gilt on the cover and a slip that says how late it is.
    for z in (5.25, 10.75):
        m.path([(8.3, 11.4), (10.9, 7.8), (8.3, 4.2), (5.7, 7.8), (8.3, 11.4)], 0.6, 0.5, 'gold', zc=z)
        m.gem(8.3, 7.8, 1.7, 0.5, 'gold', zc=z)
    m.box(9.2, 10.2, 7.7, 11.4, 16.6, 8.0, 'cloth_red')
    m.box(5.2, 12.4, 8.6, 6.6, 15.3, 8.8, 'cloth_white')


@model('pocket_sky', kind='block', hand=0.5)
def sky(m):
    turned_on_lathe(m, [(0.6, 5.4), (1.8, 4.6), (2.6, 3.4), (3.6, 5.0), (4.6, 5.0)], 'brass')
    turned_on_lathe(m, [(4.4, 5.8), (7.0, 6.1), (9.4, 5.6), (11.2, 4.7), (12.6, 3.3), (13.6, 1.8), (14.2, 1.8)], 'night_sky')
    drum(m, 8, 4.7, 8, 6.4, 0.7, 'gold', 8, 'y')
    stars = ((5.0, 7.4, 1.8), (10.9, 6.0, 1.7), (8.6, 10.6, 2.6), (6.2, 12.0, 3.4), (11.0, 9.4, 2.6), (3.4, 9.6, 4.0))
    for x, y, z in stars:
        for a, b in ((z, x), (16 - z, 16 - x)):
            m.box(b - 0.35, y - 0.35, a - 0.05, b + 0.35, y + 0.35, a + 0.5, 'quartz', glow=True)
            m.box(a - 0.05, y + 0.45, 16 - b - 0.35, a + 0.5, y + 1.15, 16 - b + 0.35, 'quartz', glow=True)
    for z in (1.7, 14.3):
        m.arc(8.0, 8.2, 1.7, 70, 290, 0.9, 0.7, 'lens_glow', segs=6, zc=z, glow=True)
    m.box(7.3, 14.1, 7.3, 8.7, 15.2, 8.7, 'gold')


@model('small_change', kind='block', hand=0.42)
def coin(m):
    drum(m, 8, 8, 8, 7.0, 2.0, 'gold', 16)
    for i in range(16):
        a = math.radians(22.5 * i)
        m.rbox(8 + 6.7 * math.cos(a), 8 + 6.7 * math.sin(a), 8, 1.3, 2.75, 3.2, 'gold', 'z', 22.5 * i, uv=(5, 5))
    # The arch of the city on both faces: two posts, a round top and the ground it stands on.
    for z in (6.75, 9.25):
        m.box(4.6, 3.9, z - 0.45, 6.2, 8.4, z + 0.45, 'brass').box(9.8, 3.9, z - 0.45, 11.4, 8.4, z + 0.45, 'brass')
        m.arc(8, 8.2, 2.6, 0, 180, 1.6, 0.9, 'brass', segs=6, zc=z)
        m.box(3.8, 3.0, z - 0.45, 12.2, 4.1, z + 0.45, 'brass')
        m.gem(8, 6.8, 1.7, 0.8, 'gold', zc=z)


@model('last_post', kind='block', hand=0.52)
def paper_bird(m):
    # Folded out of an envelope. It looks north and its wings are half raised.
    m.box(6.8, 5.2, 3.6, 9.2, 7.0, 11.4, 'paper', turn=('x', 8, (8, 6, 8)))
    m.box(7.2, 6.4, 2.2, 8.8, 9.2, 4.6, 'paper', turn=('x', -32, (8, 7, 4)))
    m.box(7.3, 9.0, 0.6, 8.7, 10.6, 3.6, 'paper', turn=('x', 10, (8, 9.6, 2)))
    m.box(7.6, 9.1, -1.2, 8.4, 9.9, 0.8, 'enamel_orange', turn=('x', 10, (8, 9.6, 2)))
    for x in (7.1, 8.5):
        m.box(x, 9.7, 1.6, x + 0.4, 10.2, 2.2, 'blackstone')
    m.box(7.0, 6.3, 10.6, 9.0, 7.0, 15.4, 'paper', turn=('x', 24, (8, 6.6, 11)))
    m.box(6.2, 6.4, 13.4, 9.8, 6.9, 16.0, 'paper', turn=('x', 24, (8, 6.6, 11)))
    for s in (-1, 1):
        root = (8 + s * 0.9, 7.0, 8)
        a, b = sorted((root[0], root[0] + s * 8.6))
        for z0, z1, tex in ((4.2, 6.0, 'paper'), (6.0, 7.0, 'cloth_red'), (7.0, 8.2, 'paper'), (8.2, 9.2, 'cloth_blue'), (9.2, 10.6, 'paper')):
            reach = 1.0 if z0 < 6 else 0.94 if z0 < 8 else 0.74
            lo, hi = (root[0], root[0] + (b - a) * reach) if s > 0 else (root[0] - (b - a) * reach, root[0])
            m.box(lo, 6.7, z0, hi, 7.2, z1, tex, turn=('z', s * 32, root))


def hand_bell(m, y, shell, rim, inside='wood_charred'):
    """The mouth of the bell is at y, its crown nine above that."""
    turned_on_lathe(m, [(y, 5.7), (y + 0.9, 5.2), (y + 1.7, 4.7), (y + 2.7, 4.3), (y + 4.2, 4.05), (y + 6.0, 3.8), (y + 7.2, 3.4), (y + 8.0, 2.8), (y + 8.7, 1.8), (y + 9.4, 1.8)], shell)
    drum(m, 8, y + 0.4, 8, 5.95, 1.1, rim, 8, 'y')
    drum(m, 8, y + 5.0, 8, 4.1, 0.6, rim, 8, 'y')
    drum(m, 8, y - 0.02, 8, 4.7, 0.3, inside, 8, 'y')


@model('closing_bell', kind='block', hand=0.5)
def closing_bell(m):
    hand_bell(m, 0.8, 'brass', 'gold')
    m.box(7.3, -0.7, 7.3, 8.7, 1.4, 8.7, 'dark_iron')
    turned_on_lathe(m, [(10.0, 1.5, 'gold'), (10.8, 1.0), (12.0, 1.5), (13.6, 1.75), (15.0, 1.4), (15.8, 1.8), (17.4, 1.8)], 'wood_dark_oak')


@model('spare_minute', kind='block', hand=0.42)
def cog(m):
    drum(m, 8, 8, 8, 5.4, 2.6, 'brass', 16)
    for i in range(8):
        a = math.radians(45 * i)
        m.rbox(8 + 6.2 * math.cos(a), 8 + 6.2 * math.sin(a), 8, 2.6, 2.5, 2.6, 'brass', 'z', 45 * i)
        m.rbox(8 + 4.6 * math.cos(a + 0.39), 8 + 4.6 * math.sin(a + 0.39), 8, 0.9, 0.9, 3.1, 'gold', 'z', 45 * i + 22.5)
    for z, s in ((6.6, -1), (9.4, 1)):
        drum(m, 8, 8, z, 3.5, 0.5, 'paper', 8)
        m.box(7.7, 8.0, z + s * 0.2 - 0.2, 8.3, 10.8, z + s * 0.2 + 0.2, 'blackstone')
        m.bar(8, 8, 10.1, 7.0, 0.6, 0.4, 'enamel_red', zc=z + s * 0.28)
        drum(m, 8, 8, z + s * 0.25, 0.7, 0.5, 'gold', 8)


@model('old_marrows_bell', kind='block', hand=0.5)
def cow_bell(m):
    # Beaten from one sheet: wide at the mouth, flat at the shoulders and green where the rain got at it.
    for y, w, d in ((1.4, 11.0, 8.0), (4.0, 10.0, 7.2), (6.8, 8.9, 6.4), (9.6, 7.6, 5.4)):
        m.box(8 - w / 2, y, 8 - d / 2, 8 + w / 2, y + 2.95, 8 + d / 2, 'bronze', uv=(1.6, 3.2))
    m.box(2.2, 0.9, 3.7, 13.8, 2.1, 12.3, 'brass')
    m.box(3.0, 0.7, 4.5, 13.0, 1.0, 11.5, 'wood_charred')
    for x, y, w, h, z in ((3.4, 4.6, 2.6, 2.1, 4.15), (9.4, 7.2, 2.4, 2.0, 4.55), (5.6, 9.9, 2.2, 1.9, 5.05), (8.6, 2.6, 1.6, 1.3, 3.75)):
        m.box(x, y, z, x + w, y + h, z + 0.6, 'verdigris').box(16 - x - w, y, 15.4 - z, 16 - x, y + h, 16 - z, 'verdigris')
    for x in (4.2, 11.0):
        m.box(x, 7.2, 5.0, x + 0.8, 8.6, 11.0, 'brass')
    m.box(5.2, 12.6, 6.6, 10.8, 13.4, 9.4, 'dark_iron')
    m.arc(8, 13.0, 3.4, 0, 180, 1.2, 2.6, 'leather_brown', segs=6)
    m.box(4.0, 11.6, 6.9, 5.4, 13.6, 9.1, 'leather_brown').box(10.6, 11.6, 6.9, 12.0, 13.6, 9.1, 'leather_brown')
    m.box(7.1, 15.6, 6.5, 8.9, 17.2, 9.5, 'brass')
    m.box(7.2, -1.2, 7.2, 8.8, 2.0, 8.8, 'bone').box(6.7, -2.6, 6.7, 9.3, -0.8, 9.3, 'bone')


@model('visitors_pass', kind='block', hand=0.48)
def padlock(m):
    m.box(2.8, 0.6, 5.2, 13.2, 9.2, 10.8, 'brass')
    m.box(3.8, 0.0, 5.6, 12.2, 9.8, 10.4, 'brass')
    for x, y in ((3.6, 1.4), (11.6, 1.4), (3.6, 7.6), (11.6, 7.6)):
        m.box(x, y, 4.9, x + 0.9, y + 0.9, 11.1, 'gold')
    for z in (4.9, 10.7):
        drum(m, 8, 5.6, z + 0.2, 1.5, 0.7, 'wood_charred', 8)
        m.box(7.5, 2.8, z - 0.15, 8.5, 5.4, z + 0.55, 'wood_charred')
    m.box(4.0, 9.0, 7.0, 5.9, 12.6, 9.0, 'silver').box(10.1, 9.0, 7.0, 12.0, 12.6, 9.0, 'silver')
    m.arc(8, 12.4, 3.05, 0, 180, 1.9, 2.0, 'silver', segs=7)
    # The card on its cord.
    m.bar(11.4, 9.6, 13.2, 5.6, 0.4, 0.4, 'cloth_green', zc=4.6)
    m.box(10.6, -1.6, 4.0, 15.6, 5.4, 4.4, 'enamel_white', turn=('z', -8, (13.2, 5.4, 4.2)))
    m.box(10.6, 3.4, 3.9, 15.6, 5.0, 4.5, 'enamel_green', turn=('z', -8, (13.2, 5.4, 4.2)))
    for y, w in ((1.8, 3.6), (0.4, 2.6)):
        m.box(11.3, y, 3.9, 11.3 + w, y + 0.6, 4.5, 'enamel_gray', turn=('z', -8, (13.2, 5.4, 4.2)))


# held


@model('going_going_gone', motion='hammer', grip=(8.0, 0.0), scale=1.0)
def gavel(m):
    turned_on_lathe(m, [(-7.0, 1.7, 'brass'), (-5.8, 1.35), (-2.0, 1.15), (3.0, 1.3), (8.0, 1.05), (14.0, 1.35), (18.4, 1.35)], 'wood_oak')
    drum(m, 8, -5.4, 8, 1.75, 0.7, 'gold', 8, 'y')
    drum(m, 8, 5.4, 8, 1.6, 0.6, 'wood_spruce', 8, 'y')
    drum(m, 8, 17.0, 8, 2.0, 1.0, 'gold', 8, 'y')
    # The head is a cask of dark red wood that lies across the handle.
    for x, w, r, tex in ((8, 7.0, 4.6, 'wood_mahogany'), (3.0, 3.2, 5.1, 'wood_mahogany'), (13.0, 3.2, 5.1, 'wood_mahogany'), (4.9, 1.0, 5.4, 'gold'), (11.1, 1.0, 5.4, 'gold'),
                         (0.7, 1.8, 5.6, 'wood_mahogany'), (15.3, 1.8, 5.6, 'wood_mahogany'), (-0.7, 1.2, 4.7, 'wood_dark_oak'), (16.7, 1.2, 4.7, 'wood_dark_oak')):
        drum(m, x, 22.6, 8, r, w, tex, 8, 'x')
    for z in (3.2, 12.8):
        m.gem(8, 22.6, 2.4, 0.8, 'gold', zc=z)
    m.rod(8, 26.6, 28.4, 1.6, 'gold')


@model('second_wind', grip=(8.0, 1.0), scale=0.95)
def flag(m):
    m.rod(8, -4.0, 26.0, 1.4, 'wood_oak')
    m.rod(8, -5.2, -3.6, 1.0, 'dark_iron')
    m.rod(8, -1.6, 2.6, 1.9, 'wrap_cord')
    m.rod(8, 25.4, 26.6, 2.3, 'gold')
    m.rbox(8, 27.6, 8, 2.0, 2.0, 2.0, 'gold', 'y', 45)
    # The cloth hangs in three lengths that lean to and fro, as cloth does in a breeze.
    x, z = 7.4, 8.0
    for i, a in enumerate((10, -14, 9)):
        w = 5.0
        m.box(x - w, 13.0 + 0.5 * i, z - 0.35, x, 24.6 - 0.5 * i, z + 0.35, 'cloth_blue', turn=('y', a, (x, 18, z)))
        m.box(x - w, 13.0 + 0.5 * i, z - 0.45, x, 14.2 + 0.5 * i, z + 0.45, 'cloth_white', turn=('y', a, (x, 18, z)))
        m.box(x - w, 23.4 - 0.5 * i, z - 0.45, x, 24.6 - 0.5 * i, z + 0.45, 'cloth_white', turn=('y', a, (x, 18, z)))
        x, z = x - w * math.cos(math.radians(a)) + 0.1, z + w * math.sin(math.radians(a))
    for zc in (7.25, 8.75):
        m.arc(0.4, 18.6, 2.9, -30, 200, 0.9, 0.5, 'cloth_white', segs=7, zc=zc)
        m.arc(1.0, 18.4, 1.3, 160, 380, 0.8, 0.5, 'cloth_white', segs=5, zc=zc)
    for y in (14.6, 22.6):
        m.rod(8, y, y + 0.8, 2.0, 'brass')


@model('door_chalk', grip=(8.0, 1.5), scale=0.9)
def chalk(m):
    turned_on_lathe(m, [(-3.0, 1.5, 'gold'), (-2.2, 2.0), (4.4, 2.3), (6.2, 2.3)], 'enamel_cyan')
    drum(m, 8, 5.4, 8, 2.65, 0.9, 'gold', 8, 'y')
    drum(m, 8, 0.6, 8, 2.35, 0.7, 'brass', 8, 'y')
    turned_on_lathe(m, [(6.0, 1.75), (12.4, 1.65), (13.6, 1.3), (14.4, 0.9), (15.0, 0.9)], 'quartz')
    # A little of the last door still clings to the tip.
    drum(m, 8, 14.6, 8, 0.7, 1.4, 'blink_glint', 8, 'y', glow=True)
    m.gem(5.4, 14.2, 0.9, 0.9, 'blink_glint', zc=7.0, glow=True).gem(10.6, 16.4, 0.8, 0.8, 'blink_glint', zc=8.8, glow=True).gem(7.0, 17.8, 0.7, 0.7, 'blink_glint', zc=9.2, glow=True)


@model('the_one_that_got_away', motion='greatsword', grip=(8.0, -7.0), scale=0.74)
def tuna(m):
    # Held by the tail with the head up. The back is on +X and the belly on -X, which is the side that lands.
    rows = ((-9.0, 1.6, 1.8), (-6.5, 1.5, 1.5), (-4.0, 2.4, 2.2), (-1.0, 3.8, 3.4), (2.5, 5.2, 4.6), (6.5, 6.3, 5.6), (11.0, 6.9, 6.2), (15.5, 6.8, 6.2), (20.0, 6.2, 5.6), (23.5, 5.2, 4.8), (26.2, 3.9, 3.8), (28.4, 2.4, 2.6), (30.2, 0, 0))
    for (y0, w, d), (y1, *_) in zip(rows, rows[1:]):
        m.box(8.4 + w * 0.3, y0, 8 - d / 2, 8.4 + w * 0.86, y1 + 0.05, 8 + d / 2, 'enamel_blue', uv=(3, 3))
        m.box(8.4, y0, 8 - d / 2 - 0.15, 8.4 + w * 0.3 + 0.1, y1 + 0.05, 8 + d / 2 + 0.15, 'blued_steel', uv=(3, 3))
        m.box(8.4 - w * 0.94, y0, 8 - d / 2 + 0.1, 8.4 + 0.1, y1 + 0.05, 8 + d / 2 - 0.1, 'silver', uv=(3, 3))
    # A forked tail.
    for s, x1 in ((1, 15.6), (-1, 0.4)):
        m.spike(8 + s * 0.6, -8.6, x1, -14.6, 2.6, 'enamel_blue', depth=1.2, steps=4)
    m.box(6.8, -9.6, 7.3, 9.2, -7.6, 8.7, 'enamel_blue')
    # Yellow fins: a tall one and a sickle on the back, one below, and the row of small ones along both edges.
    m.spike(14.0, 14.6, 19.4, 9.8, 3.6, 'enamel_yellow', depth=0.8, steps=4)
    m.spike(12.8, 5.6, 19.0, -0.6, 2.6, 'enamel_yellow', depth=0.7, steps=4)
    m.spike(3.6, 5.6, -2.4, -0.6, 2.6, 'enamel_yellow', depth=0.7, steps=4)
    for y, x in ((0.4, 11.8), (-2.2, 10.8), (-4.6, 10.0)):
        m.gem(x, y, 1.2, 0.6, 'enamel_yellow').gem(17.0 - x, y, 1.2, 0.6, 'enamel_yellow')
    for z, s in ((4.6, -1), (11.4, 1)):
        m.box(6.4, 11.2, z - 0.3, 8.8, 18.6, z + 0.3, 'enamel_yellow', turn=('x', s * 14, (8, 18.4, z)))
        drum(m, 9.4, 24.4, z + s * -0.7, 1.25, 0.8, 'enamel_white', 8)
        drum(m, 9.5, 24.5, z + s * -0.5, 0.75, 0.8, 'blackstone', 8)
        m.box(4.8, 20.2, z - s * 0.35 - 0.2, 10.8, 20.9, z - s * 0.35 + 0.2, 'blued_steel')
    m.box(5.2, 27.0, 6.4, 6.6, 29.6, 9.6, 'blackstone', turn=('z', -24, (6, 28, 8)))


@model('party_line', grip=(8.0, 4.6), scale=0.9)
def handset(m):
    # A receiver with a cup at each end. Both look the same way, to -X, and the cord hangs from the lower one.
    m.path([(9.6, 2.6), (11.4, 5.4), (12.2, 9.4), (11.4, 13.4), (9.6, 16.2)], 3.0, 3.2, 'enamel_red')
    for y, a in ((1.6, 18), (17.2, -18)):
        for x, w, r, tex in ((8.6, 2.6, 3.0, 'enamel_red'), (6.6, 1.0, 3.5, 'brass'), (5.2, 1.8, 3.3, 'blackstone'), (4.2, 0.6, 2.4, 'dark_iron')):
            drum(m, x, y, 8, r, w, tex, 8, 'x')
    m.box(12.9, 7.0, 6.8, 13.9, 11.8, 9.2, 'brass')
    points = [(9.8, -1.2)]
    for i in range(9):
        points.append((9.8 + (1.5 if i % 2 else -1.5) + i * 0.35, -2.2 - i * 1.15))
    m.path(points, 0.8, 1.6, 'lace_cream')


@model('warming_pan', motion='axe', grip=(8.0, 0.0), scale=0.95)
def pan(m):
    m.rod(8, -4.0, 7.6, 1.9, 'wood_oak')
    m.rod(8, -5.0, -3.6, 2.4, 'dark_iron')
    m.rod(8, 6.8, 8.4, 2.5, 'dark_iron')
    m.rod(8, 8.2, 13.4, 1.4, 'dark_iron', depth=2.2)
    m.box(7.7, -4.4, 7.6, 8.3, -3.8, 8.4, 'silver')
    # The bottom of the pan is on -X, which is the side that rings.
    drum(m, 7.0, 20.4, 8, 7.0, 1.2, 'dark_iron', 16, 'x')
    drum(m, 6.3, 20.4, 8, 5.6, 0.7, 'blackstone', 8, 'x')
    for i in range(16):
        a = math.radians(22.5 * i)
        m.rbox(8.4, 20.4 + 7.2 * math.cos(a), 8 + 7.2 * math.sin(a), 3.0, 1.0, 3.0, 'dark_iron', 'x', 22.5 * i)
        m.rbox(10.0, 20.4 + 7.4 * math.cos(a), 8 + 7.4 * math.sin(a), 0.6, 1.2, 3.1, 'silver', 'x', 22.5 * i)


@model('key_to_the_city', grip=(8.0, 6.4), scale=0.95)
def city_key(m):
    # The bow at the bottom holds the stone, the bit at the top holds the lock.
    m.ring(8, 1.0, 4.4, 1.7, 2.2, 'gold', segs=12)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        m.gem(8 + 5.4 * math.cos(a), 1.0 + 5.4 * math.sin(a), 1.5, 1.7, 'lamp_brass')
    drum(m, 8, 1.0, 8, 2.5, 1.6, 'crystal_blue', 8, glow=True)
    drum(m, 8, 1.0, 8, 3.0, 0.9, 'gold', 8)
    turned_on_lathe(m, [(5.4, 1.9), (6.6, 1.2), (8.4, 1.6), (9.4, 1.05), (22.0, 1.6), (23.0, 1.05), (27.4, 1.5), (28.4, 0.9), (29.2, 0.9)], 'gold')
    # Three towers and a gate, as they stand on the coin of the city.
    for y, w in ((25.4, 5.2), (22.8, 3.6)):
        m.box(8 - w - 0.8, y, 7.1, 8, y + 1.7, 8.9, 'gold')
    m.box(2.0, 24.6, 7.1, 3.4, 27.9, 8.9, 'gold').box(4.4, 21.6, 7.1, 5.6, 23.4, 8.9, 'gold')
    m.box(7.0, 12.0, 6.7, 9.0, 13.0, 9.3, 'crystal_blue', glow=True)
