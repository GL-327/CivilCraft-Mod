"""The workshop batch: ten maces, a few weapons and tools of the same trades, charms and supplies.

Held things stand upright with the middle at x 8, z 8. Every mace is a different shape on the same kind of haft: a stack, a pot, a
bellows, a sledge, a skull, a skep, a magnet, a heat sink, a bollard and a stirrup.
"""

from models import *  # noqa: F401,F403


def disc(m, cx, y0, y1, r, tex, zc=8.0, **more):
    """A round slice the way blocks make one: a square with a long plate through it each way."""
    m.box(cx - r, y0, zc - r * 0.45, cx + r, y1, zc + r * 0.45, tex, **more)
    m.box(cx - r * 0.45, y0, zc - r, cx + r * 0.45, y1, zc + r, tex, **more)
    m.box(cx - r * 0.75, y0, zc - r * 0.75, cx + r * 0.75, y1, zc + r * 0.75, tex, **more)


def hand_haft(m, top, tex='wood_oak', wrap='wrap_cord', cap='dark_iron', width=1.9):
    """The haft all ten share, so only the heads differ: a rod from the pommel to the head with three grip wraps."""
    haft(m, -6, top, width, tex, wrap, [(-3.3, -1.9), (-1.0, 0.4), (1.3, 2.7)], cap=cap)


# maces

@model('cairn_mace', grip=(8, 1))
def cairn_mace(m):
    # Three flat stones that were stacked when they were found, and a cord that keeps them from falling.
    hand_haft(m, 14.0, 'wood_oak', 'wrap_cord', 'stone_polished')
    m.rod(8, 13.0, 15.4, 1.0, 'wood_dark_oak')
    m.box(2.6, 14.0, 4.4, 13.4, 17.2, 11.6, 'cobble')
    m.box(3.4, 14.8, 3.6, 12.6, 17.2, 12.4, 'cobble')
    m.box(4.2, 17.2, 4.6, 12.2, 20.0, 10.8, 'stone')
    m.box(4.8, 17.9, 4.0, 11.6, 19.6, 11.4, 'stone')
    m.box(5.6, 20.0, 5.4, 10.8, 22.4, 10.2, 'slate')
    m.box(6.1, 20.6, 4.9, 10.4, 22.0, 10.7, 'slate')
    m.box(6.8, 22.4, 6.4, 9.8, 23.8, 9.6, 'stone_polished')
    # cord round the waist of each stone, knotted on the near face
    for y in (15.4, 18.6, 21.1):
        m.box(2.2 + (y - 15.4) * 0.5, y, 3.8 + (y - 15.4) * 0.3, 13.8 - (y - 15.4) * 0.5, y + 0.55, 12.2 - (y - 15.4) * 0.3, 'wrap_cord')
    m.gem(7.0, 16.6, 1.1, 0.6, 'wrap_cord', zc=3.3)
    # a chip that has come off the top one, and moss in the cracks
    m.box(10.3, 22.4, 6.8, 11.4, 23.0, 8.0, 'cobble')
    m.box(3.0, 14.2, 7.0, 4.8, 15.0, 9.0, 'moss')
    m.box(11.2, 17.2, 5.8, 12.6, 17.9, 7.4, 'moss')


@model('pitchpot_mace', grip=(8, 1))
def pitchpot_mace(m):
    # A fired pot of tar on a pole, tarred over and still dripping. The glow is the wick in its mouth.
    hand_haft(m, 15.0, 'wood_dark_oak', 'wrap_black', 'dark_iron')
    for y, tex in ((8.0, 'coal'), (4.4, 'coal'), (11.0, 'coal')):
        m.rod(8, y, y + 2.0, 2.3, tex)
    m.box(6.4, 3.0, 7.2, 7.2, 8.0, 8.8, 'coal')
    m.cone(8, 14.0, 15.6, 1.8, 3.4, 'clay_brown', steps=2)
    m.cone(8, 15.6, 19.6, 3.4, 5.4, 'clay_brown', steps=4)
    m.cone(8, 19.6, 23.0, 5.4, 3.0, 'clay_brown', steps=4)
    m.cone(8, 23.0, 24.4, 3.0, 2.2, 'clay_brown', steps=2)
    m.rod(8, 24.4, 25.4, 3.2, 'clay_orange')
    # the tar over the shoulder and down the side, thick at the lip
    m.cone(8, 21.4, 23.6, 4.5, 2.7, 'coal', steps=3)
    m.box(4.0, 17.0, 6.6, 6.0, 21.4, 9.4, 'coal')
    m.box(10.2, 14.6, 6.8, 11.8, 20.4, 9.2, 'coal')
    m.box(5.6, 13.8, 6.8, 7.0, 17.0, 9.2, 'coal')
    m.box(8.2, 15.4, 3.1, 9.6, 21.8, 4.2, 'coal')
    # a rope sling round the neck, and a wick of tarred rag with an ember at its tip
    m.ring(8, 24.2, 2.7, 0.8, 0.8, 'wrap_cord', 8, plane='xz')
    m.rbox(8, 26.6, 8, 0.9, 2.4, 0.9, 'cloth_black', 'z', 8)
    m.gem(8.4, 28.0, 1.1, 0.6, 'energy_amber', glow=True)
    m.gem(9.3, 29.0, 0.6, 0.4, 'energy_amber', zc=8.4, glow=True)


@model('bellows_mace', grip=(8, 1))
def bellows_mace(m):
    # A forge bellows turned upright: two boards with the folds of leather between them and a brass nozzle on top.
    hand_haft(m, 14.0, 'wood_oak', 'leather_dark', 'brass')
    m.rod(8, 13.2, 15.0, 3.2, 'brass')
    m.box(3.6, 14.8, 4.6, 12.4, 16.0, 11.4, 'wood_oak')
    m.box(3.2, 15.6, 4.2, 12.8, 16.4, 11.8, 'wood_dark_oak')
    folds = [(16.4, 17.6, 4.6, 'leather_brown'), (17.6, 18.8, 5.4, 'leather_tan'), (18.8, 20.0, 4.7, 'leather_brown'),
             (20.0, 21.2, 5.5, 'leather_tan'), (21.2, 22.4, 4.8, 'leather_brown'), (22.4, 23.4, 4.2, 'leather_tan')]
    for y0, y1, r, tex in folds:
        disc(m, 8, y0, y1, r, tex)
    m.box(3.6, 23.4, 4.6, 12.4, 24.6, 11.4, 'wood_oak')
    m.box(3.2, 24.2, 4.2, 12.8, 25.0, 11.8, 'wood_dark_oak')
    # stitching and a strap on the near side
    for y in (17.0, 19.4, 21.8):
        m.box(7.4, y, 3.2, 8.6, y + 0.45, 3.6, 'wrap_cord')
    m.box(6.8, 16.4, 2.7, 9.2, 24.0, 3.3, 'leather_dark')
    for y in (17.2, 20.2, 23.0):
        m.box(7.5, y, 2.4, 8.5, y + 0.7, 2.8, 'brass')
    # the nozzle with a bead of hot air coming off it, and a hinge pin through the boards
    m.cone(8, 25.0, 28.4, 2.1, 0.7, 'brass', steps=4)
    m.rod(8, 28.2, 28.8, 1.6, 'brass')
    m.rod(3.0, 15.4, 24.8, 0.7, 'steel')
    m.box(2.2, 15.0, 7.4, 3.0, 25.2, 8.6, 'steel')
    m.gem(8.0, 30.2, 1.2, 0.5, 'energy_white', glow=True)
    m.gem(10.0, 29.2, 0.8, 0.4, 'energy_white', zc=8.4, glow=True)


@model('crosscut_mace', grip=(8, 1))
def crosscut_mace(m):
    # A sledge off a mine face. The head is a block of iron with a crosscut sunk in each end, a lode of copper through it.
    hand_haft(m, 16.0, 'wood_dark_oak', 'leather_dark', 'dark_iron', 2.1)
    m.rod(8, 14.0, 15.6, 3.0, 'rusted')
    m.box(1.8, 16.0, 4.4, 14.2, 23.2, 11.6, 'dark_iron')
    m.box(1.0, 16.8, 5.0, 15.0, 22.4, 11.0, 'riveted_iron')
    m.box(2.6, 23.2, 5.4, 13.4, 24.0, 10.6, 'steel')
    m.box(2.6, 15.2, 5.4, 13.4, 16.0, 10.6, 'steel')
    # a lode of copper running through the face, and the crosscut: two grooves cut across the striking ends
    m.rbox(8, 20.0, 3.9, 6.0, 1.3, 0.5, 'copper', 'z', 24)
    m.rbox(6.0, 18.4, 3.9, 2.0, 0.9, 0.5, 'copper_patina', 'z', -30)
    m.rbox(10.4, 21.7, 3.9, 2.2, 0.9, 0.5, 'copper', 'z', 40)
    m.rbox(8, 20.0, 12.1, 7.0, 1.2, 0.5, 'copper', 'z', -18)
    for x in (0.7, 15.3):
        m.box(x - 0.4, 17.2, 6.0, x + 0.4, 21.8, 10.0, 'stone')
        m.box(x - 0.45, 19.2, 5.4, x + 0.45, 19.8, 10.6, 'dark_iron')
    # a collar the head is wedged on, and a lamp hook welded to the top
    m.box(6.6, 24.0, 6.6, 9.4, 25.0, 9.4, 'steel')
    m.ring(8, 26.6, 1.6, 0.6, 0.6, 'brass', 8)
    m.gem(8, 26.6, 0.9, 0.4, 'energy_amber', glow=True)
    for x, z in ((3.2, 3.9), (12.8, 3.9), (3.2, 12.1), (12.8, 12.1)):
        m.box(x - 0.45, 21.6, z - 0.3, x + 0.45, 22.4, z + 0.3, 'steel')


@model('ram_mace', grip=(8, 1))
def ram_mace(m):
    # A ram's skull cast in iron on a haft, horns curled round the cheeks. It was made for people who like a run up.
    hand_haft(m, 15.0, 'wood_oak', 'leather_dark', 'steel')
    m.rod(8, 14.0, 16.0, 3.2, 'dark_iron')
    # the skull: a wedge of iron with the brow pushed forward
    m.box(5.2, 16.0, 5.0, 10.8, 22.0, 11.0, 'steel')
    m.box(4.6, 19.0, 4.4, 11.4, 23.4, 11.6, 'dark_iron')
    m.box(5.4, 23.4, 5.4, 10.6, 25.0, 10.6, 'steel')
    m.box(6.6, 14.8, 3.8, 9.4, 18.0, 5.2, 'steel')
    m.box(7.0, 13.6, 3.4, 9.0, 15.2, 4.4, 'dark_iron')
    # eye sockets and a nose bridge cut into the near face
    m.box(5.8, 20.6, 3.9, 7.4, 21.8, 4.5, 'coal')
    m.box(8.6, 20.6, 3.9, 10.2, 21.8, 4.5, 'coal')
    m.box(7.5, 17.4, 3.6, 8.5, 20.0, 4.4, 'steel')
    # horns that curl out and round, one each side, with a ridge of bone showing where the casting was sanded
    for side in (-1, 1):
        cx = 8 + side * 4.6
        m.arc(cx, 20.4, 3.2, 90 if side < 0 else -90, 330 if side < 0 else -330, 1.5, 2.2, 'bone', segs=9, taper=0.55)
        m.arc(cx, 20.4, 3.2, 90 if side < 0 else -90, 330 if side < 0 else -330, 0.5, 1.0, 'dark_iron', segs=9, taper=0.55, zc=8.0)
    m.box(7.6, 24.8, 7.0, 8.4, 25.8, 9.0, 'steel')
    # brass studs along the brow, and a band of riveted plate under the jaw
    for x in (5.6, 7.0, 9.0, 10.4):
        m.box(x - 0.35, 23.0, 3.7, x + 0.35, 23.7, 4.3, 'brass')
    m.box(5.8, 14.0, 6.0, 10.2, 15.0, 10.0, 'riveted_iron')


@model('hive_mace', grip=(8, 1))
def hive_mace(m):
    # A straw skep that grew round a handle and set. Honey has run down the haft and gone hard.
    hand_haft(m, 14.0, 'wood_birch', 'wrap_cord', 'brass')
    m.box(7.2, 2.0, 7.2, 8.6, 9.0, 8.6, 'honey')
    m.box(6.7, 8.0, 6.8, 8.1, 11.2, 8.2, 'honey')
    m.rod(8, 13.2, 14.8, 3.4, 'hay')
    rings = [(14.8, 16.6, 4.8), (16.6, 18.6, 5.9), (18.6, 20.8, 5.5), (20.8, 22.8, 4.5), (22.8, 24.6, 3.4), (24.6, 25.8, 2.2), (25.8, 26.6, 1.1)]
    for i, (y0, y1, r) in enumerate(rings):
        disc(m, 8, y0, y1, r, 'hay' if i % 2 == 0 else 'honey')
    # the straw coils standing proud of the skep, and a dark doorway at the foot
    for y, r in ((17.4, 6.1), (21.6, 5.7)):
        m.box(8 - r, y, 7.0, 8 + r, y + 0.5, 9.0, 'clay_yellow')
        m.box(7.0, y, 8 - r, 9.0, y + 0.5, 8 + r, 'clay_yellow')
    m.box(6.4, 15.0, 3.0, 9.6, 17.4, 3.8, 'coal')
    # honey over the shoulder and down one face
    m.box(9.4, 20.0, 3.0, 11.8, 23.6, 3.8, 'honey')
    m.box(10.6, 15.8, 3.0, 11.8, 20.4, 3.6, 'honey')
    m.box(4.2, 22.4, 4.6, 5.6, 24.4, 5.2, 'honey')
    m.gem(11.2, 14.2, 1.1, 0.8, 'honey')
    # one bee that has not left
    m.box(11.6, 25.0, 7.2, 13.0, 26.0, 8.8, 'clay_yellow')
    m.box(12.0, 25.2, 7.6, 12.4, 25.8, 8.4, 'coal')
    m.rbox(12.6, 26.6, 7.2, 1.2, 0.3, 0.9, 'glass', 'z', 20)


@model('lodestone_mace', grip=(8, 1))
def lodestone_mace(m):
    # A horseshoe magnet the size of a head with the filings still on it. Nails hang in the air where they were caught.
    hand_haft(m, 15.0, 'wood_dark_oak', 'wrap_black', 'silver', 2.0)
    m.rod(8, 14.0, 16.4, 3.4, 'silver')
    m.arc(8, 21.4, 5.6, 180, 360, 2.6, 4.0, 'enamel_red', segs=12)
    m.box(2.0, 21.4, 6.0, 4.4, 25.6, 10.0, 'enamel_red')
    m.box(11.6, 21.4, 6.0, 14.0, 25.6, 10.0, 'enamel_red')
    m.box(1.7, 24.8, 5.7, 4.7, 27.8, 10.3, 'silver')
    m.box(11.3, 24.8, 5.7, 14.3, 27.8, 10.3, 'silver')
    m.box(2.1, 27.8, 6.1, 4.3, 28.6, 9.9, 'steel')
    m.box(11.7, 27.8, 6.1, 13.9, 28.6, 9.9, 'steel')
    # a band across the bend where the lodestone is set, and the pole marks cut into the arms
    m.box(5.8, 15.6, 6.0, 10.2, 17.0, 10.0, 'dark_iron')
    m.box(7.0, 14.0, 3.4, 9.0, 16.0, 4.2, 'steel')
    m.gem(8, 18.6, 1.6, 0.6, 'energy_blue', zc=5.9, glow=True)
    m.box(2.4, 22.0, 3.9, 4.0, 22.7, 4.6, 'silver')
    m.box(12.0, 22.0, 3.9, 13.6, 22.7, 4.6, 'silver')
    # nails and filings held in the gap between the poles
    for x, y, a in ((6.0, 24.6, 14), (8.0, 27.2, -8), (10.0, 25.0, -20), (7.4, 22.4, 32)):
        m.rbox(x, y, 8, 0.5, 2.6, 0.5, 'steel', 'z', a)
        m.box(x - 0.45, y + 1.2, 7.6, x + 0.45, y + 1.6, 8.4, 'steel')
    m.gem(8, 23.6, 0.8, 0.4, 'energy_blue', glow=True)


@model('sinkhead_mace', grip=(8, 1), motion='hammer')
def sinkhead_mace(m):
    # A spent heat sink on a cable haft: a stack of fins round a core that has not gone cold.
    hand_haft(m, 14.0, 'dark_iron', 'wrap_black', 'steel', 1.9)
    for y in (4.0, 8.0, 12.0):
        m.rod(8, y, y + 0.8, 2.7, 'cloth_orange')
    m.rod(8, 13.0, 15.4, 3.4, 'riveted_iron')
    for k in range(9):
        y0 = 15.4 + k * 1.55
        m.box(3.0, y0, 3.6, 13.0, y0 + 0.8, 12.4, 'steel' if k % 2 == 0 else 'dark_iron')
    m.box(5.6, 15.4, 5.6, 10.4, 29.2, 10.4, 'dark_iron')
    m.box(7.0, 16.4, 2.7, 9.0, 28.6, 3.5, 'energy_amber', glow=True)
    m.box(7.0, 16.4, 12.5, 9.0, 28.6, 13.3, 'energy_amber', glow=True)
    # cables wound over the fins and a plug hanging off the corner
    m.path([(2.6, 16.4), (3.2, 20.0), (2.4, 24.0), (3.0, 28.0)], 0.8, 0.8, 'wrap_black', zc=4.2)
    m.path([(13.4, 17.0), (12.8, 21.0), (13.6, 25.0), (13.0, 28.4)], 0.8, 0.8, 'cloth_red', zc=11.8)
    m.box(1.0, 12.4, 6.8, 2.6, 15.2, 9.2, 'riveted_iron')
    m.box(1.4, 11.6, 7.2, 2.2, 12.4, 8.8, 'brass')
    # hazard stripe on the top plate and a single hot vent
    m.box(3.0, 29.4, 3.6, 13.0, 30.2, 12.4, 'riveted_iron')
    for x in (4.0, 6.4, 8.8, 11.2):
        m.box(x, 29.4, 3.6, x + 1.0, 30.3, 12.4, 'cloth_yellow')
    m.gem(8, 31.4, 1.2, 0.5, 'energy_amber', glow=True)


@model('mooring_mace', grip=(8, 1))
def mooring_mace(m):
    # A bollard with the rope still on it. Whatever it was tied to has gone, so it hits what is nearest.
    hand_haft(m, 14.0, 'wood_oak', 'wrap_cord', 'dark_iron')
    m.rod(8, 13.0, 15.0, 3.4, 'dark_iron')
    m.rod(8, 15.0, 20.4, 5.2, 'dark_iron')
    m.rod(8, 20.4, 22.4, 7.4, 'dark_iron')
    m.rod(8, 22.0, 23.0, 8.2, 'riveted_iron')
    m.rod(8, 15.0, 16.0, 6.4, 'rusted')
    # the rope: turns round the waist and a loose end down the near face to a knot
    for k in range(4):
        y = 16.4 + k * 1.1
        m.rod(8, y, y + 0.8, 5.9 + (0.2 if k % 2 else 0), 'wrap_cord')
    m.box(6.8, 16.0, 2.4, 8.0, 20.8, 3.2, 'wrap_cord')
    m.box(8.6, 14.4, 2.4, 9.6, 19.0, 3.2, 'wrap_brown')
    m.gem(8.4, 13.8, 1.6, 0.9, 'wrap_cord', zc=3.0)
    # an iron ring through the flange and a length of chain swinging from it
    m.ring(12.6, 21.0, 1.6, 0.6, 0.7, 'steel', 8)
    m.chain([(13.6, 19.8), (14.2, 18.0), (14.0, 16.2)], 'steel', link=1.4, thick=0.4)
    m.box(13.4, 14.2, 7.3, 14.8, 16.2, 8.7, 'rusted')
    # a top cap, a streak of verdigris on the shoulder
    m.rod(8, 23.0, 24.0, 5.6, 'steel')
    m.box(4.6, 21.6, 4.8, 6.2, 22.4, 11.2, 'copper_patina')
    m.box(11.0, 20.6, 4.9, 12.0, 21.8, 6.2, 'copper_patina')


@model('outrider_mace', grip=(8, 1))
def outrider_mace(m):
    # A stirrup iron with a weight cast in the tread. A strap hangs off it that went to a saddle which was never found.
    hand_haft(m, 15.0, 'wood_dark_oak', 'leather_brown', 'brass', 2.0)
    m.rod(8, 14.0, 16.6, 3.0, 'steel')
    # the loop: an eye at the top, two arms and a broad tread
    m.arc(8, 22.0, 5.0, 0, 180, 1.8, 2.8, 'steel', segs=10)
    m.box(2.2, 18.6, 6.6, 4.0, 22.2, 9.4, 'steel')
    m.box(12.0, 18.6, 6.6, 13.8, 22.2, 9.4, 'steel')
    m.box(2.0, 16.4, 4.8, 14.0, 18.6, 11.2, 'dark_iron')
    m.box(2.6, 17.0, 4.2, 13.4, 17.8, 11.8, 'brass')
    for x in (3.6, 6.0, 8.0, 10.0, 12.4):
        m.box(x - 0.3, 18.6, 4.4, x + 0.3, 19.2, 11.6, 'steel')
    # the slot for the strap at the top, with the strap and its buckle
    m.box(6.6, 26.6, 6.4, 9.4, 28.0, 9.6, 'steel')
    m.box(7.2, 27.0, 7.0, 8.8, 27.6, 9.0, 'coal')
    m.box(7.2, 24.0, 7.2, 8.8, 27.2, 8.8, 'leather_brown')
    m.box(6.7, 24.4, 6.9, 9.3, 25.8, 9.1, 'brass')
    m.box(7.5, 24.8, 6.7, 8.5, 25.4, 9.3, 'coal')
    m.box(7.3, 29.0, 7.3, 8.7, 31.0, 8.7, 'leather_brown')
    # worn on the outside edge where a boot has rubbed it
    m.box(1.7, 19.4, 7.2, 2.3, 21.4, 8.8, 'brass')
    m.box(13.7, 19.4, 7.2, 14.3, 21.4, 8.8, 'brass')


# weapons

dagger('wedge_knife', 'steel', 'wrap_black', 'dark_iron', accent='coal', length=12, style='straight', guard='none')
bow('scatterbow', 'wood_oak', 'leather_tan', 'brass', accent='wrap_cord', length=34, style='recurve')
staff('wick_staff', 'cloth_white', 'wood_oak', 'brass', glow='energy_amber', length=34, style='orb')


@model('peg_spear', grip=(8, 2), motion='polearm')
def peg_spear(m):
    # A surveyor's peg that is pointed at both ends. The red end is for finding things and the iron one is for the rest.
    haft(m, -11, 22.0, 1.7, 'wood_oak', 'wrap_cord', [(-1.6, 0.2), (1.5, 3.3), (4.6, 6.4)])
    m.cone(8, -13.4, -11, 0.3, 1.15, 'steel', steps=3)
    for y in (-6.6, 12.2):
        m.rod(8, y, y + 0.9, 2.3, 'enamel_red')
    for y in (14.4, 16.2, 18.0, 19.8):
        m.rod(8, y, y + 0.9, 2.1, 'enamel_white' if (y // 1.8) % 2 else 'enamel_red')
    m.rod(8, 21.4, 23.0, 2.6, 'steel')
    m.blade(23.0, 31.6, 3.4, 0.5, 1.2, 'steel', steps=7, edge='silver')
    m.rbox(8, 18.0, 6.6, 1.6, 2.4, 0.5, 'cloth_red', 'z', 8)
    m.rbox(8.4, 16.2, 9.4, 1.4, 2.0, 0.5, 'cloth_red', 'z', -12)
    m.gem(8, 26.5, 1.1, 0.6, 'energy_amber', glow=True)


# tools

pickaxe('gad_pick', 'steel', 'wood_oak', 'dark_iron', accent='copper', length=22, style='straight')
toolaxe('barrel_axe', 'steel', 'wood_oak', 'dark_iron', accent='wrap_cord', style='broad')
hoe('dibber', 'wood_birch', 'wood_oak', 'steel', style='hoe')
shovel('trail_spade', 'steel', 'wood_dark_oak', 'leather_brown', style='square')

# charms and supplies

charm('plumb_nail', 'steel', 'wrap_cord', accent='dark_iron', style='tooth')
charm('knuckle_ring', 'dark_iron', 'wrap_black', accent='steel', style='disc')
charm('heat_ward', 'copper', 'wrap_black', accent='dark_iron', glow='energy_amber', style='tag')
charm('stirrup_charm', 'brass', 'leather_brown', accent='gold', style='knot')

plate('whetting_block', 'slate', trim='stone_polished', accent='sand', style='ingot')
case('smoke_pot', 'clay_brown', 'coal', accent='wrap_cord', glow='energy_amber', style='satchel')
plate('trail_biscuit', 'leather_tan', trim='clay_brown', accent='hay', style='disc')
