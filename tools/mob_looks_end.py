"""Looks of the End mobs: the marked ones and the Voidwright. Each is a shell of rigid add-ons riding on the vanilla body."""

import math

from mob_looks import *  # noqa: F401,F403


@shell('gapwalker', 'biped', lift=16)
def gapwalker(k):
    """An enderman that steps through gaps: a broken ring of violet shards hanging about its shoulders and a lit seam at the chest."""
    for i, (x, y, z) in enumerate([(-9, 31, 0), (9, 30, 1), (-7, 36, -3), (7, 37, 2), (0, 40, 4)]):
        k.at(x, y, z, 2.6, 5 + i % 2 * 2, 2.6, 'B070F0', rot=('z', 20 * (i - 2)))
        k.at(x, y, z, 1.2, 3, 1.2, 'FF60C8', glow=True, rot=('z', 20 * (i - 2)))
    k.at(0, 24, -2.4, 0.8, 8, 0.6, 'FF60C8', glow=True)


@shell('lampbearer', 'slime', lift=8)
def lampbearer(k):
    """A shulker with an anchor lamp on its lid: a brass cage of four posts round a white light and a bolt through the top."""
    for sx in (-3, 3):
        for sz in (-3, 3):
            k.at(sx, 27, sz, 1.2, 6, 1.2, '2A2A36')
    k.at(0, 24.4, 0, 8, 1.2, 8, 'C89A3C')
    k.at(0, 30.4, 0, 8, 1.2, 8, 'C89A3C')
    k.at(0, 27.4, 0, 3.4, 3.4, 3.4, 'FFFFFF', glow=True)
    k.at(0, 33, 0, 1.4, 4, 1.4, '5A5A6A')


@shell('threadmite', 'spider')
def threadmite(k):
    """An endermite with a spool of violet thread on its back and a loose end trailing behind it."""
    k.at(0, 4.6, 0, 3, 2.4, 3, '5A3A7A')
    k.at(0, 4.6, 0, 3.8, 0.7, 3.8, 'C89A3C')
    k.at(0, 6.2, 0, 2, 1, 2, 'B070F0')
    k.at(0, 2.6, 3.8, 0.5, 0.5, 4, 'FF60C8', glow=True)


@shell('voidwright', 'enderman', lift=20)
def voidwright(k):
    """The Voidwright, a builder that carries its own tools: a pale end stone mask with two pink slits over the enderman's face, a halo of
    nails behind the head, a brass yoke with stone pauldrons across the shoulders, a long violet coat belling out to the knees, a giant
    nail held like a club in one fist and a lamp hung from the other, and a ring of broken bricks round its feet."""
    cloth, stone, stone2, brass, iron, pink = '3A2A5A', 'E8E4B0', 'B8B488', 'C89A3C', '5A5A6A', 'FF60C8'
    # Mask over the face (the enderman's head is 38 to 46 and 8 wide).
    k.at(0, 42, 4.7, 9.6, 8.8, 1.2, stone)
    k.at(0, 46.6, 4.7, 10.4, 1.2, 1.4, stone2)
    for sx in (-1, 1):
        k.at(sx * 2.3, 43.4, 5.5, 2.8, 1.2, 0.6, pink, glow=True)
        k.at(sx * 3.4, 40.2, 5.5, 0.9, 2, 0.6, '2A2A36')
    k.at(0, 40, 5.5, 5.4, 0.8, 0.6, '2A2A36')
    k.at(0, 41.6, 5.5, 1, 2.8, 0.6, stone2)
    # A halo of nails behind the head, tips lit.
    for deg in range(10, 171, 20):
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        k.beam(6.4 * c, 41.8 + 6.4 * s, 8.2 * c, 41.8 + 8.2 * s, -5.2, 1.3, iron)
        k.at(9 * c, 41.8 + 9 * s, -5.2, 1.5, 1.5, 1.5, pink, glow=True)
    k.at(0, 42, -5, 9.6, 9.6, 1.2, '2A2A36')
    # Yoke, pauldrons and sleeves.
    k.at(0, 39.4, 0, 29, 2.4, 7.2, brass)
    for sx in (-1, 1):
        k.at(sx * 11.6, 41.4, 0, 7, 3, 8.6, stone)
        k.at(sx * 12.4, 43.6, 0, 4.4, 2, 6, stone2)
        k.at(sx * 6, 33, 0, 3.8, 10, 3.8, cloth)
        k.at(sx * 6, 18, 0, 4.2, 5, 4.2, brass)
        k.at(sx * 6, 10.8, 0, 5.2, 5, 5.2, stone)
        for x in (-1, 1):
            k.at(sx * 11.6 + x * 2.4, 43.2, 4.5, 1, 1, 0.8, brass)
    # The coat: a tabard over the chest and a skirt in three layers, brass hem and a lit seam.
    k.at(0, 33, 0, 8.8, 12, 5.2, cloth)
    for top, bottom, w, d in ((32, 27, 5.6, 3.6), (27, 21, 7.6, 4.6), (21, 15, 9.6, 5.6)):
        k.at(0, (top + bottom) / 2, 0, w * 2, top - bottom, d * 2, cloth)
        k.at(0, (top + bottom) / 2, d + 0.25, 1, top - bottom - 1, 0.5, pink, glow=True)
    k.at(0, 14.8, 0, 19.8, 1.6, 11.6, brass)
    # A giant nail held in the right fist, a lamp hung from the left.
    k.at(-6.8, 22, 3.2, 2.2, 26, 2.2, iron)
    k.at(-6.8, 36, 3.2, 6.4, 2, 6.4, '8A8A9A')
    k.at(-6.8, 8.4, 3.2, 1, 2, 1, pink, glow=True)
    k.at(6, 8.4, 0, 0.7, 3, 0.7, iron)
    k.at(6, 6.2, 0, 3.8, 3, 3.8, brass)
    k.at(6, 6.2, 0, 2.2, 2, 2.2, 'FFFFFF', glow=True)
    # Broken bricks round its feet.
    k.ring(5, 11, 2, 3, stone, segs=8)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        k.at(11 * math.cos(a), 7.4, 11 * math.sin(a), 2.4, 1.6, 2.4, stone2)
