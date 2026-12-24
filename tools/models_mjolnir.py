"""Mjolnir (MjolnirGear.java): a maul with a drum head and one blunt pick, on a short handle wound in cord.

Held things stand upright: X runs across the flat of the item, Y from pommel to tip, Z through it. The head is a drum with a
stepped end on the left and a pick on the right, so it reads from the side as a hammer and from the front as a drum with
three struck strokes on it. The marks are tally strokes and a zigzag, written for this hammer and nobody else's.
"""

from models import model

IRON, DARK, TRIM, BAND, COIL, HAFT, GLOW = 'steel', 'netherite', 'brass', 'damascus', 'brown_wool', 'dark_oak_log', 'sea_lantern'


def _marks(m, z0, z1):
    """Three strokes and a zigzag cut into one face of the head."""
    for x, top in ((6.4, 22.6), (8.0, 23.4), (9.6, 22.6)):
        m.box(x - 0.35, 17.2, z0, x + 0.35, top, z1, GLOW, glow=True)
    # The zigzag lies under the strokes: four short bars on a slant.
    zig = [(5.6, 16.4), (7.0, 15.4), (8.4, 16.4), (9.8, 15.4), (11.0, 16.2)]
    for (xa, ya), (xb, yb) in zip(zig, zig[1:]):
        m.bar(xa, ya, xb, yb, 0.55, abs(z1 - z0), GLOW, zc=(z0 + z1) / 2, glow=True)


@model('mjolnir', grip=(8, 3), motion='hauler')
def mjolnir(m):
    # The handle: short, dark wood, wound in cord from the collar down, with a loose end.
    m.rod(8, -7, 14.6, 1.9, HAFT)
    for i in range(11):
        m.rbox(8, -5.8 + i * 0.95, 8, 2.5, 0.7, 2.5, COIL, 'z', 9 if i % 2 else -9)
    m.path([(9.2, -5.6), (10.4, -7), (10.2, -8.8), (11, -10)], 0.55, 0.55, COIL, taper=0.6)
    m.cone(8, -10.5, -7, 1.0, 2.1, TRIM, steps=4)
    m.gem(8, -10.8, 1.5, 1.3, GLOW, glow=True)
    m.rod(8, 13.2, 15, 3.4, TRIM)

    # The head: a drum across the handle, plated top and bottom.
    m.box(2.8, 15, 4.2, 13.2, 25, 11.8, IRON)
    m.box(3.4, 25, 4.9, 12.6, 26.1, 11.1, DARK)
    m.box(3.4, 13.9, 4.9, 12.6, 15, 11.1, DARK)
    # Left end: stepped in, three times, like a drum that was turned on a lathe.
    m.box(1.8, 16.2, 5, 2.8, 23.8, 11, IRON)
    m.box(0.9, 17.4, 5.8, 1.8, 22.6, 10.2, BAND)
    m.box(0.2, 18.4, 6.5, 0.9, 21.6, 9.5, DARK)
    # Right end: a blunt pick that leans a little upward.
    m.box(13.2, 16.2, 5, 14.2, 23.8, 11, IRON)
    m.spike(14.2, 19.2, 19.4, 21.6, 3.4, DARK, depth=3.0, steps=5)
    m.box(14.2, 17.6, 5.8, 15.0, 22.4, 10.2, BAND)
    # Bands round the head, over the shoulders.
    for x in (4.2, 11.0):
        m.box(x, 14.6, 4.0, x + 0.9, 25.4, 12.0, TRIM)
    # Studs on the plates.
    for x in (5.6, 8.0, 10.4):
        m.gem(x, 26.3, 0.9, 0.9, TRIM)
    # The strokes, front and back.
    _marks(m, 4.0, 4.25)
    _marks(m, 11.75, 12.0)
