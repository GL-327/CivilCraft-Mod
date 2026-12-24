"""The Songbird's Requiem (SongbirdGear.java): a cage on a long dark haft, its door hanging open, a pale bird on the top
with its head bowed and one amber note still glowing inside. Held upright with the middle at x 8, z 8."""

from models import *  # noqa: F401,F403

BARS = 'brass'
# Radius of the cage at each height: narrow at the foot, full at the belly, closing toward the bird.
CAGE = [(14.6, 2.0), (17.6, 3.7), (20.8, 3.5), (23.6, 1.7)]


@model('songbirds_requiem', grip=(8, 1), motion='hammer')
def songbirds_requiem(m):
    # The haft: dark oak, black cloth where the hands go, and a brass foot with a short loose strip of the cloth.
    haft(m, -6, 14.0, 1.8, 'wood_dark_oak', 'wrap_black', [(-3.4, -1.8), (-1.0, 0.5), (1.4, 2.9)], cap='brass', bands=(9.6,), band='brass')
    m.rbox(6.4, -1.8, 8.4, 0.5, 3.6, 1.4, 'wrap_black', 'z', 9)
    m.rbox(5.9, -4.3, 8.9, 0.5, 2.2, 1.1, 'wrap_black', 'z', 22)
    # The foot of the cage.
    m.cone(8, 12.6, 14.8, 1.2, 2.6, BARS, steps=3)
    m.rod(8, 13.0, 15.0, 1.6, 'wood_dark_oak')
    # Rings round the belly, one a little out of true, as a hand would bend them.
    for y, r in CAGE:
        m.ring(8, y, r, 0.55, 0.55, BARS, 10, zc=8.0, plane='xz')
    # Bars between the rings, four ways round. The door side is left out between the belly rings.
    for (y0, r0), (y1, r1) in zip(CAGE, CAGE[1:]):
        for s in (-1, 1):
            m.beam((8 + s * r0, y0, 8), (8 + s * r1, y1, 8), 0.6, 0.6, BARS, plane='xy')
        m.beam((8, y0, 8 - r0), (8, y1, 8 - r1), 0.6, 0.6, BARS, plane='yz')
    for a, b in ((0, 1), (2, 3)):
        m.beam((8, CAGE[a][0], 8 + CAGE[a][1]), (8, CAGE[b][0], 8 + CAGE[b][1]), 0.6, 0.6, BARS, plane='yz')
    # The door, swung open on its top hinge and hanging a little crooked.
    m.rbox(8.4, 19.2, 12.9, 0.5, 4.6, 2.6, BARS, 'x', 32)
    m.rbox(8.4, 19.0, 14.2, 0.5, 4.2, 0.5, BARS, 'x', 32)
    # A perch inside, and the last note on it: it is the only light on the thing.
    m.box(5.6, 17.4, 7.4, 10.4, 17.9, 8.6, 'wood_oak')
    m.gem(8.0, 19.4, 1.9, 1.5, 'energy_amber', glow=True)
    m.box(7.6, 18.0, 7.7, 8.4, 18.9, 8.3, 'energy_amber', glow=True)
    # The crown of the cage and the bird on it, head down. Pale as a bone, the wings a grey that has been rained on.
    m.cone(8, 23.4, 24.8, 1.9, 1.0, BARS, steps=3)
    m.rbox(8.0, 26.0, 8.0, 3.8, 2.2, 2.4, 'marble', 'z', -8)
    m.rbox(10.1, 26.3, 8.0, 1.9, 1.9, 1.9, 'marble', 'z', -24)
    m.rbox(12.0, 25.3, 8.0, 1.8, 0.55, 0.55, 'energy_amber', 'z', -38)
    m.rbox(10.9, 26.8, 7.1, 0.45, 0.45, 0.2, 'coal')
    for side in (-1, 1):
        m.rbox(7.6, 26.2, 8.0 + side * 1.35, 3.0, 1.5, 0.5, 'cloth_grey', 'z', -14)
        m.rbox(5.9, 25.6, 8.0 + side * 1.45, 2.0, 0.8, 0.4, 'cloth_grey', 'z', -30)
    m.rbox(5.3, 25.1, 8.0, 2.6, 0.7, 1.1, 'cloth_grey', 'z', 22)
    m.rbox(4.6, 24.7, 8.0, 1.6, 0.5, 0.7, 'wrap_black', 'z', 30)
    m.box(8.4, 24.8, 7.5, 8.9, 25.3, 8.5, 'bone')
    m.box(7.6, 24.8, 7.6, 8.1, 25.1, 8.4, 'bone')
