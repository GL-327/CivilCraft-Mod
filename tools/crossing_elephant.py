"""The elephants of E12: one elephant of the inn sign in D12, painted as big as the sign said it was, forty blocks high at the shoulder with a castle
of thirty on its back. He is a jointed board, the way a pasteboard man on strings is: a body, a head, two ears, a trunk in four pieces, a tail and
legs that bend at the knee, each pinned to the next with a brass rivet.

    python tools/crossing_elephant.py               writes models/item/crossing, items/crossing and textures/item/crossing
    python tools/crossing_elephant.py --look DIR    also draws him large, standing and walking

A part is only ever shown by a display. Its pin is at 8 8 8 of its model, sixteen units are a block at scale 1 and he is shown at scale 16, so a
unit is a block here. He walks towards +X, up is +Y and his right side is +Z. {@code Elephant.java} knows where each pin sits and how he walks.
"""

import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from crossing_paint import (BAYER, Board, GESSO, GOLD, HIDE, IRON, LINE, PINK, RED, S, STONE, WHITE, WOOD, bleed, cells, distance, noise, rgb, spline)  # noqa: E402

# What is dyed is painted in greys and gets its colour from whoever shows it.
DYED = np.array([[v, v, v] for v in (52, 76, 100, 124, 148, 170, 192, 212, 232, 250)], float)
ASSETS = os.path.join(os.path.dirname(HERE), 'src', 'main', 'resources', 'assets', 'civilcraft')

# where the pins are, in blocks from the middle of him, on the ground

HIP, SHOULDER, KNEE, SHIN, ANKLE = (-10.6, 20.0), (8.4, 20.0), 10.0, 7.4, 2.8
EAR, TAIL, NECK = (13.0, 37.4), (-17.4, 34.2), (13.5, 33.0)
TRUNK, LINKS = (21.6, 29.6), (6.9, 6.4, 5.7, 5.4)


def torso():
    b = Board(-22, 13, 22, 45)
    m = b.shape([(-13.0, 38.8), (-7.5, 40.4), (0, 40.0), (6.5, 40.8), (11, 41.2), (14.5, 39), (15.6, 33.5), (14.6, 26), (12.2, 19.4), (7, 16.2), (0, 15.0), (-7, 15.5), (-12.4, 17.6), (-16.8, 23), (-18.2, 30), (-16.8, 35.6)])
    high = b.dome(m, 11) + b.bulge(-10.8, 26.5, 8.2, 12, 2.6) + b.bulge(8.4, 28, 7.2, 12.5, 2.4) + b.bulge(-1.5, 21, 9, 6, 1.6) - b.bulge(-2, 33, 6, 5, 0.8)
    v = b.light(high, 11)
    v = np.clip(0.5 + (v - 0.52) * 1.18 + 0.10 * np.clip((b.h1 - np.arange(b.h)[:, None] / S - 30) / 10, -1, 1), 0, 1)
    pink = np.clip(0.42 * noise(m.shape, 60, 3) + 0.10 + 0.5 * np.clip((22 - (b.h1 - np.arange(b.h)[:, None] / S)) / 8, 0, 1), 0, 0.6)
    b.lay(m, v, HIDE, PINK, pink)
    b.edge(m, 2.2, 4)
    # Folds where a leg goes into him, and the skin that hangs under a belly.
    for line, wide in ((((-3.4, 31), (-3.0, 25), (-4.6, 19.6)), 0.24), (((2.2, 34), (1.6, 28), (3.2, 21)), 0.24), (((-14.6, 33), (-13.2, 37)), 0.2), (((-15.4, 27), (-12.6, 31.6), (-8.4, 33)), 0.2),
                       (((13.6, 24), (11.2, 28.5), (10.8, 34)), 0.22), (((-6, 17.6), (-1, 16.8), (5, 17.8)), 0.2), (((-4, 19.4), (0.6, 18.6), (4, 19.4)), 0.16), (((-17, 31), (-14.4, 29.4)), 0.16)):
        b.line(line, [0.05, wide, 0.05], much=0.62, on=m, shine=0.5)
    r = random.Random(8)
    for _ in range(46):
        a, h = r.uniform(-16, 13), r.uniform(18, 39)
        x, y = (int(q) for q in b.px(a, h))
        if 0 <= x < b.w and 0 <= y < b.h and m[y, x]:
            lean = r.uniform(-0.5, 0.5) + (0.9 if a > 6 else -0.7 if a < -8 else 0)
            b.line(((a, h), (a + lean, h - r.uniform(0.8, 2.0))), 0.13, much=0.3, on=m)
    b.heat(21)
    return b


def head():
    b = Board(8, 21, 26, 46)
    m = b.shape([(10.4, 38.0), (13.2, 42.2), (16.8, 43.7), (20.2, 41.8), (22.2, 37.6), (23.4, 32), (23.0, 27.4), (20.4, 24.2), (16.4, 23.4), (12.4, 25.2), (10.0, 30)])
    high = b.dome(m, 7.5) + b.bulge(17.4, 40, 5, 4.2, 1.6) + b.bulge(17, 28, 4.6, 4, 1.7) + b.bulge(21, 31, 3.4, 5.4, 1.4) - b.bulge(18.6, 35.2, 2.6, 2, 1.0)
    v = b.light(high, 31)
    y, x = np.mgrid[0:b.h, 0:b.w]
    cheek = np.exp(-(((x - b.px(17.4, 0)[0]) / (4.2 * S)) ** 2 + ((y - b.px(0, 28)[1]) / (3.6 * S)) ** 2))
    b.lay(m, v, HIDE, PINK, 0.12 + 0.75 * cheek + 0.2 * noise(m.shape, 40, 6))
    b.edge(m, 2.2, 5)
    for line, wide in ((((14.2, 41), (17.2, 42.0), (20.4, 40)), 0.14), (((15, 39.6), (17.6, 40.4), (20.4, 38.6)), 0.12), (((20.6, 25.2), (18.4, 26.2), (16.4, 25.8)), 0.22), (((22.6, 34), (20.4, 33.0)), 0.16), (((22.9, 31.4), (20.4, 30.6)), 0.16),
                       (((22.8, 29), (20.8, 28.4)), 0.14)):
        b.line(line, [0.05, wide, 0.05], much=0.6, on=m, shine=0.5)
    # A mouth that has been told to look friendly.
    b.line(((20.9, 26.3), (19.3, 25.2), (17.6, 26.0), (17.1, 27.0)), [0.12, 0.3, 0.26, 0.1], much=0.9, on=m)
    b.tint(b.round_(18.2, 24.9, 1.7, 0.8) & m, 0xC47C7C, 0.5)
    # The eye of somebody he knew, since he had never seen one of these. Small, with a lid, a brow and lashes.
    ball = b.shape([(17.3, 34.3), (18.4, 35.2), (19.8, 35.1), (20.9, 34.0), (19.6, 33.3), (18.2, 33.4)])
    b.tint(b.round_(19.0, 34.3, 2.6, 1.9) & m, 0x5A4654, 0.42)
    b.lay(ball, np.full(ball.shape, 0.86), WHITE)
    iris = b.round_(19.3, 34.3, 0.86) & ball
    b.colour[iris] = rgb(0x6A4A2C)
    b.colour[b.round_(19.4, 34.3, 0.44) & ball] = LINE
    b.colour[b.round_(19.72, 34.62, 0.2)] = 255
    b.line(((17.0, 34.2), (18.3, 35.45), (19.9, 35.4), (21.2, 34.0)), 0.3, much=1, on=m)
    b.line(((17.5, 34.0), (18.6, 33.2), (20.0, 33.2), (20.9, 33.9)), 0.13, much=0.8, on=m)
    for a, h, da, dh in ((18.2, 35.4, -0.5, 0.8), (19.1, 35.6, -0.1, 0.95), (20.0, 35.5, 0.35, 0.9), (20.7, 34.9, 0.7, 0.6)):
        b.line(((a, h), (a + da, h + dh)), 0.13, much=0.9, on=m)
    b.line(((16.9, 37.0), (18.5, 38.2), (20.4, 37.9), (21.5, 36.9)), [0.1, 0.5, 0.42, 0.1], much=0.8, on=m)
    b.heat(33, 0.8, keep=b.round_(19.0, 35, 3.6, 3.8))
    b.rivet(13.5, 33.0, 0.75)
    return b


def tusk():
    b = Board(-2, -3, 8, 6)
    m = b.band(((-0.6, 0.4), (1.6, -0.9), (4.2, -0.6), (6.4, 1.6), (7.0, 4.4)), [2.3, 2.2, 1.7, 1.1, 0.35])
    b.lay(m, b.light(b.dome(m, 1.0), 71, brush=0.05), WHITE)
    b.edge(m, 1.5, 6)
    b.line(((0.2, 1.2), (0.7, -1.0)), 0.18, rgb(0xA89472), 0.7, on=m)
    b.line(((1.2, 0.9), (1.7, -1.7)), 0.14, rgb(0xA89472), 0.6, on=m)
    return b


def ear():
    b = Board(-13, -15, 4, 6)
    m = b.shape([(1.5, 0.6), (0.4, 3.0), (-3.2, 4.2), (-7.2, 3.0), (-10.2, -0.6), (-10.9, -4.8), (-9.4, -8.4), (-7.9, -7.6), (-6.9, -11.2), (-5.3, -9.7), (-3.7, -13.2), (-2.2, -10.4), (-0.4, -11.4), (1.0, -6.6), (1.8, -2.4)])
    y, x = np.mgrid[0:b.h, 0:b.w]
    px, py = b.px(0, 0)
    turn = np.arctan2(y - py, px - x + 1e-6)
    out = np.hypot(x - px, y - py) / S
    # Folds that run out from where it is sewn on, like the ribs of a leaf.
    high = b.dome(m, 2.4) + 0.42 * S * np.sin(turn * 9.0 + 0.4) * np.clip(out / 5, 0, 1)
    v = b.light(high, 41, brush=0.07)
    inside = np.clip(1.15 - np.abs(out - 5.5) / 6.5, 0, 1)
    b.lay(m, v + 0.05, HIDE, PINK, 0.25 + 0.75 * inside)
    b.edge(m, 2.1, 9)
    for i in range(7):
        t = 0.1 + i * 0.28
        far = 9.6 - abs(i - 2.4) * 0.5
        b.line(((-1.2 * math.cos(t), -1.2 * math.sin(t)), (-far * 0.55 * math.cos(t - 0.04), -far * 0.55 * math.sin(t - 0.04)), (-far * math.cos(t + 0.05), -far * math.sin(t + 0.05))), [0.24, 0.2, 0.05], much=0.45, on=m, shine=0.4)
    b.heat(43, 1.1)
    b.rivet(0, 0, 0.7)
    return b


def link(i):
    """A piece of the trunk, from its pin down. The last one opens like the horn of a man who calls the hours."""
    long, wide = LINKS[i], (6.9, 5.8, 4.9, 4.1)[i]
    then = (5.8, 4.9, 4.1, 3.2)[i]
    b = Board(-5, -long - 4, 5, 5)
    if i < 3:
        m = b.band(((0, 0), (0, -long)), [wide, then], smooth=False)
    else:
        m = b.band(((0, 0), (0.2, -long * 0.5), (0.3, -long * 0.8)), [wide, then], smooth=True) | b.shape([(-1.6, -long * 0.55), (1.7, -long * 0.55), (2.1, -long * 0.8), (3.3, -long - 0.6), (2.4, -long - 1.5), (0.6, -long - 1.1), (-1.4, -long - 1.6), (-2.7, -long - 0.5), (-1.9, -long * 0.8)])
    v = b.light(b.dome(m, wide / 2), 51 + i)
    b.lay(m, v, HIDE, PINK, np.clip(0.12 + 0.12 * i + 0.25 * noise(m.shape, 30, 12 + i), 0, 1))
    if i == 3:
        lip = b.shape([(-2.5, -long - 0.5), (0.4, -long + 0.35), (3.1, -long - 0.6), (2.3, -long - 1.35), (0.6, -long - 0.95), (-1.4, -long - 1.45)])
        b.lay(lip & m, np.full(m.shape, 0.42) + 0.2 * noise(m.shape, 9, 3), PINK)
        for a in (-0.7, 1.1):
            b.colour[b.round_(a, -long - 0.45, 0.5, 0.34) & m] = rgb(0x4A2028)
    b.edge(m, 2.0, 14 + i)
    n = int(long / 0.95)
    for k in range(1, n):
        h = -k * long / n
        half = (wide + (then - wide) * -h / long) / 2 - 0.25
        b.line(((-half, h + 0.35), (0, h - 0.28), (half, h + 0.35)), [0.08, 0.2, 0.08], much=0.5, on=m, shine=0.45)
    b.heat(55 + i, 0.6)
    b.rivet(0, 0, 0.62)
    return b


def leg(hind, low):
    """Half a leg from its pin down, thigh or shin. The hind ones are a little heavier and bend the other way."""
    if not low:
        b = Board(-8, -15, 8, 8)
        k = 1.14 if hind else 1.0
        m = b.shape([(-4.6 * k, 3.2), (-1 * k, 5.6 * k), (4.4 * k, 3.6), (5.2 * k, -1.0), (4.3 * k, -6), (3.6, -10.2), (2.4, -12.6), (0, -13.3), (-2.4, -12.6), (-3.6, -10.2), (-4.2 * k, -6), (-5.2 * k, -1.2)])
        high = b.dome(m, 4.4) + b.bulge(-0.6, 0.6, 4.6, 6, 1.4) + b.bulge(0.4, -10.2, 2.8, 2.6, 0.9)
        v = b.light(high, 61 + 7 * hind)
        b.lay(m, v, HIDE, PINK, np.clip(0.14 + 0.3 * noise(m.shape, 30, 5 + hind), 0, 1))
        b.edge(m, 2.1, 23 + hind)
        for h, w in ((-7.6, 2.4), (-9.0, 2.7), (-11.4, 2.2)):
            b.line(((-w, h + 0.5), (0.2, h - 0.35), (w, h + 0.4)), [0.06, 0.2, 0.06], much=0.5, on=m, shine=0.4)
        b.line(((-3.4 * k, 2.6), (-3.0 * k, -2.4), (-2.6 * k, -6)), [0.05, 0.18, 0.05], much=0.4, on=m, shine=0.4)
        b.heat(63 + 7 * hind, 0.9)
        b.rivet(0, 0, 0.95)
        b.rivet(0, -KNEE, 0.8)
        return b
    b = Board(-6, -11, 6, 5)
    bow = -0.6 if hind else 0.3
    m = b.shape([(-3.5, 1.4), (0, 3.5), (3.5, 1.6), (3.6 + bow * 0.4, -2.0), (3.1 + bow, -4.6), (3.2 + bow * 0.4, -6.6), (2.7, -8.2), (0, -8.9), (-2.7, -8.2), (-3.2 + bow * 0.4, -6.6), (-3.1 + bow, -4.6), (-3.6 + bow * 0.4, -2.0)])
    v = b.light(b.dome(m, 3.4) + b.bulge(0.3, 0.2, 2.8, 2.6, 0.8), 81 + 7 * hind)
    b.lay(m, v, HIDE, PINK, np.clip(0.18 + 0.25 * noise(m.shape, 26, 9 + hind), 0, 1))
    b.edge(m, 2.1, 27 + hind)
    for h, w in ((-1.6, 2.5), (-2.8, 2.6), (-5.2, 2.4), (-6.3, 2.5)):
        b.line(((-w + bow, h + 0.4), (0.1 + bow, h - 0.35), (w + bow, h + 0.4)), [0.06, 0.18, 0.06], much=0.5, on=m, shine=0.4)
    b.heat(83 + 7 * hind, 0.9)
    b.rivet(0, -SHIN, 0.6)
    return b


def foot(hind):
    """A foot from the ankle down, flat underneath, with five nails. Somebody had told him that much."""
    b = Board(-7, -4, 7, 4)
    m = b.shape([(-3.3, 1.2), (0, 2.6), (3.4, 1.2), (4.9, -0.4), (5.8, -2.0), (5.7, -4.2), (0, -5), (-4.8, -4.2), (-4.8, -1.7), (-4.2, 0)])
    ys = b.h1 - (np.arange(b.h)[:, None] + 0.5) / S
    m &= ys > -ANKLE
    v = b.light(b.dome(m, 2.6), 85 + 7 * hind) - 0.10 * np.clip((-ys - 0.6) / 2, 0, 1)
    b.lay(m, v, HIDE, PINK, np.clip(0.3 + 0.35 * np.clip((-ys + 0.6) / 2.4, 0, 1) + 0.15 * noise(m.shape, 22, 13 + hind), 0, 1))
    b.edge(m, 2.0, 29 + hind)
    b.line(((-2.6, 0.5), (0.2, -0.3), (2.8, 0.5)), [0.06, 0.2, 0.06], much=0.5, on=m, shine=0.4)
    for a, w in ((-3.2, 0.85), (-1.3, 1.05), (0.9, 1.15), (3.0, 1.05), (4.8, 0.7)):
        nail = b.shape([(a - w, -3.3), (a - w * 0.9, -1.9), (a, -1.1), (a + w * 0.9, -1.9), (a + w, -3.3)]) & m
        b.lay(nail, np.full(m.shape, 0.80) + 0.06 * (ys + 2), PINK)
        b.edge(nail, 1.0, 5, rgb(0x5A3A42), 0.2)
    b.scorch(19 + hind, 14, 0.35)
    return b


def tail():
    b = Board(-6, -17, 3, 2)
    m = b.band(((0, 0.4), (-1.5, -3.4), (-1.7, -7.6), (-2.3, -11.2)), [2.3, 1.6, 1.2, 1.0])
    b.lay(m, b.light(b.dome(m, 0.9), 91), HIDE, PINK, np.full(m.shape, 0.2))
    b.edge(m, 1.5, 31)
    t = b.shape([(-1.6, -10.2), (-1.0, -13.0), (-1.6, -15.0), (-2.2, -13.8), (-2.9, -16.2), (-3.4, -14.0), (-4.3, -14.8), (-3.7, -12.4), (-3.0, -10.2)])
    b.lay(t, 0.28 + 0.4 * b.light(b.dome(t, 1.2), 92), WOOD)
    b.edge(t, 1.3, 32)
    for a, h in ((-1.8, -14.2), (-2.7, -15.0), (-3.3, -13.6)):
        b.line(((-2.4, -10.8), (a, h)), 0.14, much=0.6, on=t)
    b.rivet(0, 0, 0.55)
    return b


# the castle and what it stands on

# What colours they wear.
DYES = (0xD23A2E, 0x2E62B4, 0x2E8A4E, 0x7A3E9C, 0xE08A24, 0x3A3E52)

# How the castle is laid out, in blocks, with the ground at nought. The Java side has the same numbers for the floors.
DECK, WALK, REAR, ROOM, FRONT = 42.0, 50.4, 58.6, 57.4, 65.6
REAR_X, FRONT_X = (-11.2, -4.6), (2.2, 9.0)
DOOR = (-3.1, -0.5, 42.0, 46.2)
LADDER = (-2.55, -1.05)
# The flags: where each stands, from and up to what height and how long it is.
FLAGS = ((-10.6, REAR, 69.0, 5.6), (8.5, FRONT, 77.8, 7.4))
# The galleries at both ends, from which somebody steps over to the next castle.
OUT = 2.1
WINDOWS = ((-8.7, -7.1, 51.5, 54.6), (4.8, 6.4, 51.5, 54.8), (4.8, 6.4, 58.5, 61.6), (-8.5, -7.3, 43.1, 46.2), (5.0, 6.2, 43.1, 46.2))


def stones(b, m, light, seed, row=1.1):
    """Squared stone in courses. Each has a tone of its own, a light upper edge and a dark joint under it."""
    r = random.Random(seed)
    ys = b.h1 - (np.arange(b.h) + 0.5) / S
    xs = b.a0 + (np.arange(b.w) + 0.5) / S
    v = light.copy()
    h = b.h0
    n = 0
    while h < b.h1:
        a = b.a0 - r.uniform(0, 2)
        rows = (ys >= h) & (ys < h + row)
        while a < b.a1:
            w = r.uniform(1.5, 2.7)
            cols = (xs >= a) & (xs < a + w)
            cell = np.outer(rows, cols)
            v[cell] += r.uniform(-0.07, 0.07)
            for edge, much in (((ys >= h + row - 0.14) & rows, 0.10), ((ys < h + 0.13) & rows, -0.17)):
                v[np.outer(edge, cols)] += much
            v[np.outer(rows, cols & (xs < a + 0.13))] -= 0.13
            a += w
        h += row
        n += 1
    return v


def round_tower(b, x0, x1, h0, h1):
    """How light a round tower is from left to right: lit from the front, dark at the back edge."""
    xs = np.clip((b.a0 + (np.arange(b.w) + 0.5) / S - x0) / (x1 - x0), 0, 1)
    side = 2 * xs - 1
    v = 0.60 + 0.24 * np.cos((side - 0.42) * 1.5) - 0.26 * np.clip(-side, 0, 1) ** 2 - 0.10 * np.clip(side - 0.6, 0, 1)
    return np.tile(v, (b.h, 1)) + 0.03 * noise((b.h, b.w), 18, int(x0 * 7) + 99)


def rect(b, x0, x1, h0, h1):
    ys, xs = b.h1 - (np.arange(b.h) + 0.5) / b.s, b.a0 + (np.arange(b.w) + 0.5) / b.s
    return np.outer((ys >= h0) & (ys < h1), (xs >= x0) & (xs < x1))


def crown(b, x0, x1, h, teeth, deep=2.1, out=0.75):
    """The top of a tower: a ring of little arches that leans out and a row of teeth on it."""
    ring = rect(b, x0 - out, x1 + out, h - 0.7, h + 1.15)
    m = ring.copy()
    n = int((x1 - x0 + 2 * out) / 1.35)
    for i in range(n):
        a = x0 - out + (i + 0.5) * (x1 - x0 + 2 * out) / n
        m |= rect(b, a - 0.32, a + 0.32, h - 1.7, h - 0.7)
        m |= b.round_(a, h - 0.75, 0.48, 0.4)
    wide = (x1 - x0 + 2 * out) / (2 * teeth - 1)
    for i in range(teeth):
        m |= rect(b, x0 - out + 2 * i * wide, x0 - out + (2 * i + 1) * wide, h + 1.1, h + 1.15 + deep)
    return m, ring


def cloth(gold):
    """The cloth under the castle. All that is dyed is one picture, nearly white, so that each of them can wear a colour of his own, and the gold, the
    straps and the bells are another that lies over it."""
    b = Board(-14, 14, 10, 42)
    ys, xs = b.h1 - (np.arange(b.h)[:, None] + 0.5) / S, b.a0 + (np.arange(b.w)[None, :] + 0.5) / S
    drop = [(-12.6, 41.8), (-12.9, 34), (-12.7, 28.2)]
    for i in range(7):
        a = -12.7 + i * 3.06
        drop += [(a + 0.5, 26.5), (a + 1.53, 25.4), (a + 2.56, 26.5), (a + 3.0, 27.9)]
    drop += [(8.7, 34), (8.4, 41.8)]
    m = b.shape(drop, smooth=False)
    folds = 0.10 * np.sin(xs * 1.9 + 0.9 * np.sin(ys * 0.3) + 0.6) * np.clip((40 - ys) / 9, 0, 1)
    v = 0.52 + folds + 0.20 * np.clip((ys - 33) / 9, -1, 1) + 0.05 * noise(m.shape, 9, 7)
    if not gold:
        b.lay(m, v + 0.30, DYED)
        b.edge(m, 1.7, 41)
        b.heat(45, 0.7)
        return b
    for a, lean in ((-9.4, 0.6), (4.6, -0.7)):
        strap = b.band(((a, 28), (a + lean * 0.4, 21), (a + lean, 14.4)), 1.25) & ~m
        b.lay(strap, 0.5 + 0.16 * noise(strap.shape, 12, 4) + 0.12 * np.clip((ys - 18) / 10, -1, 1), WOOD)
        b.edge(strap, 1.1, 3)
        for h in (24.4, 22.4, 20.4, 18.4, 16.4):
            b.rivet(a + lean * (30 - h) / 15.6, h, 0.2)
    grid = (np.abs(((xs + ys * 0.86) % 3.6) - 1.8) < 0.13) | (np.abs(((xs - ys * 0.86) % 3.6) - 1.8) < 0.13)
    b.lay(grid & m & (ys < 39.4) & (ys > 29.6), v + 0.12, GOLD)
    for h0, h1 in ((28.0, 29.6), (39.4, 40.6)):
        band = rect(b, -13, 9, h0, h1) & m
        b.lay(band, v + 0.16 + 0.10 * (np.floor(xs * 1.6) % 2), GOLD)
        for h in (h0, h1):
            b.colour[(np.abs(ys - h) < 0.10) & band] *= 0.45
    for i in range(7):
        a = -11.2 + i * 3.06
        b.line(((a, 25.5), (a, 24.5)), 0.24, LINE, 1)
        bell = b.shape([(a - 0.35, 24.7), (a + 0.35, 24.7), (a + 0.62, 23.4), (a + 0.95, 22.9), (a - 0.95, 22.9), (a - 0.62, 23.4)], smooth=False)
        b.lay(bell, 0.5 + 0.34 * np.cos((xs - a - 0.25) * 2.2), GOLD)
        b.edge(bell, 1.0, 3)
        b.lay(b.round_(a, 22.7, 0.28), np.full(bell.shape, 0.3), GOLD)
    return b


def castle():
    b = Board(-15, 40, 13, 72)
    ys, xs = b.h1 - (np.arange(b.h)[:, None] + 0.5) / S, b.a0 + (np.arange(b.w)[None, :] + 0.5) / S
    # the frame it stands on
    sill = rect(b, -12.4, 9.8, 40.6, 42.0)
    b.lay(sill, 0.55 + 0.2 * np.clip((ys - 41.3) * 1.4, -1, 1) + 0.08 * noise(sill.shape, 7, 12), WOOD)
    b.edge(sill, 1.2, 2)
    for a in np.arange(-11.6, 9.6, 2.64):
        b.rivet(a, 41.3, 0.26)
    # a timber gallery out of each end of it
    for x0, x1, foot_ in ((REAR_X[0] - OUT, REAR_X[0] + 0.3, REAR_X[0]), (FRONT_X[1] - 0.3, FRONT_X[1] + OUT, FRONT_X[1])):
        tip = x0 if foot_ == REAR_X[0] else x1
        for m in (b.band(((foot_, 46.6), (tip, WALK - 0.5)), 0.5, smooth=False), rect(b, x0, x1, WALK - 0.62, WALK), rect(b, x0, x1, WALK + 0.86, WALK + 1.2), rect(b, tip - (0.42 if tip > 0 else 0), tip + (0 if tip > 0 else 0.42), WALK, WALK + 1.2),
                  rect(b, (x0 + x1) / 2 - 0.16, (x0 + x1) / 2 + 0.16, WALK, WALK + 0.9)):
            b.lay(m, 0.62 + 0.16 * np.clip((ys - WALK) * 0.8, -1, 1) + 0.05 * noise(m.shape, 6, 15), WOOD)
            b.edge(m, 1.0, 2)
    # the wall between the towers, then the towers
    wall = rect(b, -5, 3, 42, 51.4)
    for i in range(3):
        wall |= rect(b, -4.4 + i * 2.7, -2.9 + i * 2.7, 51.3, 53.2)
    b.lay(wall, stones(b, wall, np.full(wall.shape, 0.60) + 0.04 * noise(wall.shape, 20, 3) - 0.14 * np.exp(-((xs + 4.4) / 0.9) ** 2) - 0.10 * np.exp(-((xs - 2.2) / 0.8) ** 2), 5), STONE)
    b.edge(wall, 1.4, 8)
    course = rect(b, -5, 3, 49.6, 50.1)
    b.lay(course, np.full(wall.shape, 0.78), STONE)
    b.colour[rect(b, -5, 3, 49.45, 49.6)] *= 0.55
    for x0, x1, top, teeth, seed in ((REAR_X[0], REAR_X[1], 58.4, 4, 21), (FRONT_X[0], FRONT_X[1], 65.4, 4, 37)):
        shaft = rect(b, x0, x1, 42, top)
        light = round_tower(b, x0, x1, 42, top)
        b.lay(shaft, stones(b, shaft, light, seed), STONE)
        b.edge(shaft, 1.6, seed)
        for h in (49.6,) if top < 60 else (49.6, 56.7):
            band = rect(b, x0 - 0.25, x1 + 0.25, h, h + 0.62)
            b.lay(band, light + 0.13, STONE)
            b.colour[rect(b, x0 - 0.25, x1 + 0.25, h - 0.16, h)] *= 0.5
            b.colour[rect(b, x0 - 0.25, x1 + 0.25, h + 0.5, h + 0.62)] *= 1.08
        head, ring = crown(b, x0, x1, top, teeth)
        light = round_tower(b, x0 - 0.8, x1 + 0.8, 42, top)
        b.lay(head, stones(b, head, light + 0.05, seed + 1, 0.95), STONE)
        b.edge(head, 1.4, seed + 2)
        b.colour[rect(b, x0, x1, top - 2.1, top - 1.55)] *= 0.62
    # a door over the ladder and windows, all of them open
    for x0, x1, h0, h1 in (DOOR,) + WINDOWS:
        rim = rect(b, x0 - 0.42, x1 + 0.42, h0 - (0.35 if h0 > 42.5 else 0), h1 + 0.1) | b.round_((x0 + x1) / 2, h1, (x1 - x0) / 2 + 0.42, (x1 - x0) / 2 + 0.5)
        b.lay(rim, 0.74 + 0.10 * (np.floor((xs + ys) * 1.1) % 2) - 0.1 * np.clip((x0 - xs) * 3, -1, 1), STONE)
        b.edge(rim, 1.0, 3)
        hole = rect(b, x0, x1, h0, h1) | (b.round_((x0 + x1) / 2, h1, (x1 - x0) / 2, (x1 - x0) / 2 + 0.08) & (ys >= h1 - 0.1))
        around = distance(~hole, False) <= 1.6
        b.colour[around & ~hole & rim] = LINE
        b.colour[hole] = rgb(0x1A1418)
        b.holes = getattr(b, 'holes', np.zeros_like(hole)) | hole
    for a, h in ((-3.7, 47.4), (1.3, 47.0), (-9.9, 47.6), (-5.8, 55.8), (3.4, 60.4), (7.9, 55.4), (7.8, 47.2)):
        slit = rect(b, a - 0.17, a + 0.17, h - 1.1, h + 1.1) | rect(b, a - 0.5, a + 0.5, h - 0.1, h + 0.24)
        b.lay(distance(~slit, False) < 2.4, np.full(slit.shape, 0.80), STONE)
        b.colour[slit] = rgb(0x1A1418)
    b.heat(101, 0.8, keep=distance(~b.holes, False) < 5)
    # snow that has not been shaken off
    r = random.Random(6)
    tops = []
    for x0, x1, h, teeth in ((REAR_X[0] - 0.75, REAR_X[1] + 0.75, 58.4 + 3.25, 4), (FRONT_X[0] - 0.75, FRONT_X[1] + 0.75, 65.4 + 3.25, 4)):
        wide = (x1 - x0) / (2 * teeth - 1)
        tops += [(x0 + 2 * i * wide, x0 + (2 * i + 1) * wide, h) for i in range(teeth)] + [(x0 + (2 * i + 1) * wide, x0 + (2 * i + 2) * wide, h - 2.1) for i in range(teeth - 1)]
    tops += [(-4.4 + i * 2.7, -2.9 + i * 2.7, 53.2) for i in range(3)] + [(-2.9, -1.7, 51.35), (-0.2, 1.0, 51.35), (-12.4, -11.2, 42.0), (9.0, 9.8, 42.0)]
    for x0, x1, h in tops:
        mid, half, deep = (x0 + x1) / 2, (x1 - x0) / 2, r.uniform(0.3, 0.62)
        cap = b.shape([(x0 - 0.1, h - 0.25), (x0 + 0.1, h + deep * 0.7), (mid, h + deep), (x1 - 0.1, h + deep * 0.6), (x1 + 0.1, h - 0.3), (mid + half * 0.4, h - 0.05 - deep * r.uniform(0, 0.7)), (mid - half * 0.4, h - 0.12)])
        b.lay(cap, 0.84 + 0.12 * np.clip((ys - h) * 2, -1, 1), WHITE)
        b.tint(cap & (ys < h), 0xA8C4E4, 0.4)
    b.alpha &= ~b.holes
    return b


TANKARD = ('..######....', '.########...', '.########...', '.#######.##.', '.#.#.#.#..#.', '.#.#.#.#..#.', '.#.#.#.#..#.', '.#.#.#.#.##.', '.#######....', '.########...')


def flag(frame, gold, frames=8):
    """A swallow tailed flag in the wind. The cloth of it is dyed, the hem and the tankard of an inn on it are gold and lie over that."""
    w, h = 64, 40
    out = np.zeros((h, w, 4), np.uint8)
    t = frame / frames * math.tau
    ys, xs = np.mgrid[0:h, 0:w]
    u = xs / (w - 1)
    wave = np.sin(u * 7.4 - t) * (0.5 + 3.0 * u)
    slope = np.cos(u * 7.4 - t) * (0.25 + 0.75 * u)
    v = (ys - wave - 5 - 3.2 * u) / (28 - 5 * u)
    inside = (v >= 0) & (v < 1) & (u < 1 - 0.34 * (1 - 2 * np.abs(v - 0.5)))
    dots = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    tone = np.clip(np.floor(np.clip(0.72 + 0.28 * slope, 0, 1) * 6 + 0.5 * dots) / 6, 0.2, 1)
    if gold:
        hem = inside & ((v < 0.10) | (v > 0.90) | (u < 0.05))
        bx, by = ((u - 0.20) * 26).astype(int), ((v - 0.20) * 16.5).astype(int)
        mark = np.zeros_like(inside)
        for y, row in enumerate(TANKARD):
            for x, c in enumerate(row):
                if c == '#':
                    mark |= (bx == x) & (by == y) & (u >= 0.20) & (v >= 0.20)
        on = hem | mark & inside
        out[..., :3] = GOLD[np.clip((tone * 9).astype(int), 0, 9)]
        out[..., 3] = on * 255
    else:
        out[..., :3] = (255 * tone)[..., None]
        out[..., 3] = inside * 255
    return Image.fromarray(out)


def inner():
    """The castle from inside: bare boards, battens and braces. Nobody was ever meant to stand here."""
    outer = castle()
    b = Board(-15, 40, 13, 72, 2 * S)
    ys, xs = b.h1 - (np.arange(b.h)[:, None] + 0.5) / b.s, b.a0 + (np.arange(b.w)[None, :] + 0.5) / b.s
    cut = np.kron(outer.alpha, np.ones((2, 2), bool))
    m = cut & (ys > 41.9)
    # Boards on end, each with its own tone, a dark joint and a knot or two.
    r = random.Random(3)
    v = np.zeros((b.h, b.w))
    a = b.a0
    while a < b.a1:
        w = r.uniform(0.8, 1.3)
        cols = (xs[0] >= a) & (xs[0] < a + w)
        v[:, cols] = r.uniform(0.44, 0.60)
        v[:, cols] += 0.09 * np.repeat(noise((b.h // 6 + 1, b.w), 2.2, r.randrange(1 << 20)), 6, 0)[:b.h][:, cols] + 0.05 * np.sin(ys * 1.3 + r.uniform(0, 6))
        v[:, (xs[0] >= a) & (xs[0] < a + 0.07)] -= 0.26
        v[:, (xs[0] >= a + 0.07) & (xs[0] < a + 0.14)] += 0.07
        a += w
    b.lay(m, v, WOOD)
    for _ in range(26):
        a, h = r.uniform(-14, 12), r.uniform(42, 70)
        knot = b.round_(a, h, 0.26, 0.36) & m
        b.colour[knot] *= 0.62
    for h in (45.6, 49.2, 53.6, 56.4, 61.8, 64.4):
        rail = rect(b, -15, 13, h, h + 0.62) & m
        b.lay(rail, 0.66 + 0.05 * noise(m.shape, 5, int(h)), WOOD)
        b.colour[rect(b, -15, 13, h - 0.14, h) & m] *= 0.5
        b.colour[rect(b, -15, 13, h + 0.5, h + 0.62) & m] *= 1.12
    for p0, p1 in (((-10.8, 46.2), (-5.2, 49.2)), ((2.6, 49.2), (8.4, 46.2)), ((-10.8, 54.2), (-5.2, 56.4)), ((2.6, 54.2), (8.4, 56.4)), ((2.6, 64.4), (8.4, 62.3))):
        brace = b.band((p0, p1), 0.62, smooth=False) & m
        b.lay(brace, np.full(m.shape, 0.62), WOOD)
        b.edge(brace, 0.8, 2, WOOD[1], 0.1)
    for h in (45.9, 49.5, 53.9, 56.7, 62.1, 64.7):
        for a in np.arange(-10.6, 9, 1.9):
            nail = b.round_(a, h, 0.09) & m
            b.colour[nail] = IRON[2]
    # Somebody kept count.
    for i in range(23):
        if i % 5 == 4:
            b.line(((-1.95 + (i // 5) * 1.05 - 0.05, 47.0), (-1.95 + (i // 5) * 1.05 + 0.72, 47.8)), 0.09, rgb(0xE9DFC8), 0.9, smooth=False, on=m)
        else:
            x = -1.9 + (i // 5) * 1.05 + (i % 5) * 0.19
            b.line(((x, 46.95), (x + 0.02, 47.85)), 0.07, rgb(0xE9DFC8), 0.9, smooth=False, on=m)
    b.edge(m, 1.2, 5, WOOD[1], 0.2)
    b.alpha &= cut
    return b


def planks(across):
    """Rough boards sixteen blocks each way, for floors and for the ends of the castle, which the painter left alone."""
    n = 256
    im = np.zeros((n, n, 4), np.uint8)
    r = random.Random(17 + across)
    y = 0
    while y < n:
        w = r.choice((11, 13, 14, 16))
        tone = r.uniform(0.42, 0.62)
        g = np.repeat(noise((n, n // 5 + 1), 2.2, r.randrange(1 << 20)), 5, 1)[:, :n]
        for k in range(y, min(n, y + w)):
            v = tone + 0.10 * g[k] + (0.10 if k == y else -0.28 if k >= min(n, y + w) - 1 else 0)
            im[k, :, :3] = WOOD[np.clip((v * 10).astype(int), 0, 9)]
        for _ in range(5):
            x, k = r.randrange(4, n - 8), min(n - 3, y + r.randrange(3, w - 3))
            im[k, x:x + 3, :3] = WOOD[1]
            im[k - 1, x + 1, :3] = im[k + 1, x + 1, :3] = WOOD[2]
        for cut in sorted(r.sample(range(20, n - 20), 2)):
            im[y:y + w - 1, cut, :3] = WOOD[1]
            for d in (-3, 3):
                for k in (y + 3, y + w - 4):
                    if k < n:
                        im[k, cut + d, :3] = IRON[4]
        y += w
    im[..., 3] = 255
    out = Image.fromarray(im)
    return out if across else out.rotate(90)


def edge(lying):
    """The edge of the board he is cut from: three layers glued together, with drips of paint over them. Four blocks across and sixteen along."""
    im = np.zeros((128, 32, 4), np.uint8)
    g = noise((128, 32), 2.4, 8) * 0.10 + noise((128, 32), 17, 9) * 0.06
    for x in range(32):
        layer = (x // 4) % 3
        v = (0.58, 0.46, 0.66)[layer] + g[:, x] - (0.2 if x % 4 == 3 else 0)
        im[:, x, :3] = WOOD[np.clip((v * 10).astype(int), 0, 9)]
    run = noise((128, 32), 5, 12)
    paint = run > 0.62
    im[paint, :3] = HIDE[6]
    im[(run > 0.56) & ~paint, :3] = GESSO
    im[..., 3] = 255
    out = Image.fromarray(im)
    return out.rotate(90, expand=True) if lying else out


def goods():
    """What stands about in a castle, sixteen pixels to a block like everything else in the game: eight pictures across and eight down."""
    sheet = Image.new('RGBA', (128, 128))

    def tile(col, row, f):
        im = Image.new('RGBA', (16, 16))
        for y in range(16):
            for x in range(16):
                c = f(x, y)
                if c is not None:
                    im.putpixel((x, y), tuple(int(v) for v in (rgb(c) if isinstance(c, int) else c)) + (255,))
        sheet.paste(im, (col * 16, row * 16))

    r = random.Random(4)
    rough = [[r.random() for _ in range(16)] for _ in range(16)]

    def tone(ramp_, v):
        return ramp_[max(0, min(9, int(v * 10)))]
    tile(0, 0, lambda x, y: tone(IRON, 0.36 + 0.14 * (y in (2, 12))) if y in (2, 3, 12, 13) else tone(WOOD, 0.62 - 0.05 * abs(x - 6) + 0.08 * rough[y // 4][x] - (0.2 if x % 4 == 3 else 0)))
    tile(1, 0, lambda x, y: tone(IRON, 0.4) if math.hypot(x - 7.5, y - 7.5) > 7 and math.hypot(x - 7.5, y - 7.5) < 8.4 else tone(WOOD, 0.5 + 0.08 * rough[y][x // 4] - (0.18 if y % 4 == 3 else 0)))
    tile(2, 0, lambda x, y: tone(WOOD, 0.72 if x in (0, 1, 14, 15) or y in (0, 1, 14, 15) else 0.70 if abs(x - y) < 2 else 0.46 + 0.1 * rough[y // 3][x] - (0.14 if y % 4 == 3 else 0)))
    tile(3, 0, lambda x, y: tone(STONE, 0.66 - 0.03 * abs(x - 6) - 0.02 * y + 0.10 * rough[y // 2][x // 2]) if not 7 <= y <= 8 or x % 5 else tone(WOOD, 0.3))
    tile(4, 0, lambda x, y: tone(WOOD, 0.62 if x in (2, 3, 12, 13) else 0.5) if x in (2, 3, 12, 13) or y % 5 in (1, 2) and 1 < x < 14 else None)
    tile(5, 0, lambda x, y: tone(IRON, 0.34 + 0.12 * rough[y][x]) if y < 3 or y > 12 or x % 5 == 0 else None)
    tile(6, 0, lambda x, y: (0xFFF2B0, 0xFFC84A, 0xF08A28, 0x9A3414, 0x3A1C14)[min(4, int(rough[y][x] * 4.6))])
    tile(7, 0, lambda x, y: 0xFFE9A0 if 5 <= x <= 10 and 5 <= y <= 12 else tone(IRON, 0.3) if 3 <= x <= 12 and 3 <= y <= 14 else None)
    tile(0, 1, lambda x, y: tone(GOLD, 0.62 + 0.3 * rough[y][x] - (0.3 if (x + y * 3) % 7 == 0 else 0)))
    tile(1, 1, lambda x, y: tone(RED, 0.5 + 0.1 * rough[y // 2][x // 2]) if (x // 4 + y // 4) % 2 else tone(STONE, 0.72 + 0.1 * rough[y // 2][x // 2]))
    tile(2, 1, lambda x, y: tone(WOOD, 0.74 + 0.1 * math.sin((x + y) * 1.5)) if (x + y) % 4 else tone(WOOD, 0.42))
    tile(3, 1, lambda x, y: tone(WOOD, 0.8 - 0.25 * (y > 9) + 0.1 * rough[y][x]))
    tile(4, 1, lambda x, y: tone(WHITE, 0.86 + 0.1 * rough[y][x]))
    tile(5, 1, lambda x, y: tone(IRON, 0.5 + 0.14 * rough[y][x]))
    return sheet


PARTS = {'torso': (torso, (0, 26)), 'head': (head, NECK), 'tusk': (tusk, (0, 0)), 'ear': (ear, (0, 0)), 'trunk0': (lambda: link(0), (0, 0)), 'trunk1': (lambda: link(1), (0, 0)), 'trunk2': (lambda: link(2), (0, 0)),
         'trunk3': (lambda: link(3), (0, 0)), 'thigh_fore': (lambda: leg(0, 0), (0, 0)), 'thigh_hind': (lambda: leg(1, 0), (0, 0)), 'shin_fore': (lambda: leg(0, 1), (0, 0)), 'shin_hind': (lambda: leg(1, 1), (0, 0)), 'foot_fore': (lambda: foot(0), (0, 0)),
         'foot_hind': (lambda: foot(1), (0, 0)), 'tail': (tail, (0, 0)), 'castle': (castle, (0, 56)),
         'cloth': (lambda: cloth(False), (0, 26)), 'gold': (lambda: cloth(True), (0, 26))}


# how he looks put together, to judge him by

def stride(phase, hind):
    """The angles of thigh, shin and foot at a moment of the walk, forward and up counted from hanging down, as Elephant.java has them."""
    stand, long, lift = 0.64, 5.2, 2.6
    phase %= 1
    tip = 0.0
    if phase < stand:
        x, y = long * (1 - 2 * phase / stand), 0.0
    else:
        t = (phase - stand) / (1 - stand)
        e = t * t * (3 - 2 * t)
        x, y, tip = long * (2 * e - 1), lift * math.sin(math.pi * t), -0.5 * math.sin(math.pi * min(1, t * 1.3))
    down = 20.0 - 0.1 - ANKLE - y
    d = min(KNEE + SHIN - 0.02, math.hypot(x, down))
    # The three sides of the leg say how far the knee is out.
    top = math.acos((KNEE ** 2 + d ** 2 - SHIN ** 2) / (2 * KNEE * d))
    bend = math.acos((KNEE ** 2 + SHIN ** 2 - d ** 2) / (2 * KNEE * SHIN))
    side = -1 if hind else 1
    thigh = math.atan2(x, down) + side * top
    return thigh, thigh - side * (math.pi - bend), tip


def turned(im, pivot, turn):
    """A picture turned about its pin, and where the pin is then."""
    big = 2 * int(math.hypot(*im.size)) + 4
    at = Image.new('RGBA', (big, big))
    at.paste(im, (big // 2 - int(round(pivot[0])), big // 2 - int(round(pivot[1]))))
    return at.rotate(math.degrees(turn), Image.NEAREST), big // 2


def together(boards, time=0.0, walk=True, castle=None, only=None, still=False, sides=(False, True)):
    """All of him, or only the parts whose names begin with one of those given. ``still`` leaves everything but his legs as it hangs at rest."""
    a0, h1 = -30, 82
    loose = 0.0 if still else time
    out = Image.new('RGBA', (66 * S, 84 * S))

    def put(name, a, h, turn=0.0, dark=1.0, dye=None):
        if only is not None and not name.startswith(only):
            return
        b, pin = boards[name], PARTS[name][1]
        im = b.image()
        if dye is not None:
            q = np.asarray(im).copy()
            q[..., :3] = q[..., :3] * rgb(dye) / 255
            im = Image.fromarray(q)
        if dark < 1:
            q = np.asarray(im).copy()
            q[..., :3] = q[..., :3] * dark
            im = Image.fromarray(q)
        im, mid = turned(im, b.px(*pin), turn)
        paste(out, im, int(round((a - a0) * S)) - mid, int(round((h1 - h) * S)) - mid)

    def paste(base, im, x, y):
        tmp = Image.new('RGBA', base.size)
        tmp.paste(im, (x, y))
        base.alpha_composite(tmp)

    def legs(near):
        for hind, base, offs in ((True, HIP, 0.0), (False, SHOULDER, 0.25)):
            phase = time + offs + (0 if near else 0.5)
            t, k, f = stride(phase, hind) if walk else (0, 0, 0)
            kind = 'hind' if hind else 'fore'
            dark = 1 if near else 0.74
            kx, ky = base[0] + math.sin(t) * KNEE, base[1] - math.cos(t) * KNEE
            put('foot_' + kind, kx + math.sin(k) * SHIN, ky - math.cos(k) * SHIN, f, dark)
            put('shin_' + kind, kx, ky, k, dark)
            put('thigh_' + kind, base[0], base[1], t, dark)
    if False in sides:
        legs(False)
    sway = math.sin(loose * math.tau * 2)
    put('tail', *TAIL, 0.10 * math.sin(loose * math.tau))
    x, y, total = TRUNK[0], TRUNK[1], 0.24 + 0.05 * sway
    pins = []
    for i in range(4):
        pins.append((x, y, total))
        x, y = x + math.sin(total) * LINKS[i], y - math.cos(total) * LINKS[i]
        total += (-0.22, -0.16, 0.62, 0)[i] + 0.05 * math.sin(loose * math.tau * 2 - i)
    for i in (3, 2, 1, 0):
        put('trunk%d' % i, *pins[i])
    put('torso', 0, 26)
    if castle:
        put('cloth', 0, 26, dye=castle)
        put('gold', 0, 26)
    if True in sides:
        legs(True)
    if castle:
        put('castle', 0, 56)
    put('head', *NECK, 0.02 * sway)
    put('tusk', 21.2, 27.4)
    put('ear', *EAR, 0.05 * math.sin(loose * math.tau + 1))
    return out


# models

PLACED = {'fixed': {'rotation': [0, 180, 0]}}
NS = 'civilcraft:item/crossing/'


def save(kind, name, data):
    path = os.path.join(ASSETS, *kind.split('/'), name + '.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, separators=(',', ':'))
        f.write('\n')


def picture(name, image, frames=None):
    path = os.path.join(ASSETS, 'textures', 'item', 'crossing', name + '.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.save(path, optimize=True)
    if frames:
        with open(path + '.mcmeta', 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps({'animation': frames}, separators=(',', ':')) + '\n')
    return NS + name


def model(name, textures, elements, tinted=False):
    for e in elements:
        for key in ('from', 'to'):
            e[key] = [round(v, 3) for v in e[key]]
            assert all(-16 <= v <= 32 for v in e[key]), (name, e)
        for face in e['faces'].values():
            face['uv'] = [round(v, 3) for v in face['uv']]
    save('models/item/crossing', name, {'textures': {**textures, 'particle': next(iter(textures.values()))}, 'elements': elements, 'display': PLACED})
    shown = {'type': 'minecraft:model', 'model': NS + name}
    if tinted:
        shown['tints'] = [{'type': 'minecraft:custom_model_data', 'index': 0, 'default': -1}]
    save('items/crossing', name, {'model': shown})


def flat(x0, y0, x1, y1, z, tex, side='south', uv=(0, 0, 16, 16), mirror=False, tint=False, **more):
    """A picture standing up, seen from one side only. ``mirror`` turns it round, which is what the left side of him needs."""
    u0, v0, u1, v1 = uv
    face = {'uv': [u1, v0, u0, v1] if mirror else [u0, v0, u1, v1], 'texture': tex}
    if tint:
        face['tintindex'] = 0
    return {'from': [x0, y0, z], 'to': [x1, y1, z], 'faces': {side: face}, **more}


def both(board, pin, z, tex, tint=False):
    """What is painted on both sides of a board, so that he walks the same way whichever side he is seen from."""
    x0, y0, x1, y1 = 8 + board.a0 - pin[0], 8 + board.h0 - pin[1], 8 + board.a1 - pin[0], 8 + board.h1 - pin[1]
    return [flat(x0, y0, x1, y1, 8 + z, tex, 'south', tint=tint), flat(x0, y0, x1, y1, 8 - z, tex, 'north', mirror=True, tint=tint)]


def rims(mask, a0, h0, a1, h1, pin, z0, z1, q, up='#edge', lie='#lie'):
    """The edges of a board cut out along a picture, as strips of bare wood. The wood ends a little inside the paint."""
    h, w = mask.shape
    nx, ny = int(round((a1 - a0) / q)), int(round((h1 - h0) / q))
    px, py = w / nx, h / ny
    solid = np.zeros((nx + 2, ny + 2), bool)
    for i in range(nx):
        for j in range(ny):
            solid[i + 1, j + 1] = mask[int(h - (j + 1) * py):int(h - j * py), int(i * px):int((i + 1) * px)].mean() > 0.9
    out = []

    def runs(line):
        start = None
        for k, on in enumerate(list(line) + [False]):
            if on and start is None:
                start = k
            elif not on and start is not None:
                yield start, k
                start = None
    zu = [(z0 + 2) * 4, (z1 + 2) * 4]
    for i in range(nx + 1):
        for face, line in (('east', solid[i, 1:-1] & ~solid[i + 1, 1:-1]), ('west', ~solid[i, 1:-1] & solid[i + 1, 1:-1])):
            for s, e in runs(line):
                x = 8 + a0 - pin[0] + i * q
                y0, y1 = 8 + h0 - pin[1] + s * q, 8 + h0 - pin[1] + e * q
                v = (s * q) % 6
                out.append({'from': [x, y0, 8 + z0], 'to': [x, y1, 8 + z1], 'faces': {face: {'uv': [zu[0], v, zu[1], min(16, v + (e - s) * q)], 'texture': up}}})
    for j in range(ny + 1):
        for face, line in (('up', solid[1:-1, j] & ~solid[1:-1, j + 1]), ('down', ~solid[1:-1, j] & solid[1:-1, j + 1])):
            for s, e in runs(line):
                y = 8 + h0 - pin[1] + j * q
                x0, x1 = 8 + a0 - pin[0] + s * q, 8 + a0 - pin[0] + e * q
                u = (s * q) % 6
                out.append({'from': [x0, y, 8 + z0], 'to': [x1, y, 8 + z1], 'faces': {face: {'uv': [u, zu[0], min(16, u + (e - s) * q), zu[1]], 'texture': lie}}})
    return out


def whole(x0, y0, z0, x1, y1, z1, faces, **more):
    return {'from': [x0, y0, z0], 'to': [x1, y1, z1], 'faces': faces, **more}


def good(col, row, x0=0, y0=0, x1=16, y1=16, **more):
    """A piece of the sheet of goods."""
    return {'uv': [col * 2 + x0 / 8, row * 2 + y0 / 8, col * 2 + x1 / 8, row * 2 + y1 / 8], 'texture': '#goods', **more}


SIDES = ('north', 'south', 'east', 'west')


def thing(x, y, z, sx, sy, sz, side, top, **more):
    """Something with a side and a top that stands on y with its middle at x and z."""
    return whole(x - sx / 2, y, z - sz / 2, x + sx / 2, y + sy, z + sz / 2, {**{f: dict(side) for f in SIDES}, 'up': dict(top), 'down': dict(top)}, **more)


def boards_of(x0, y0, z0, x1, y1, z1, tex='#planks', **more):
    """A box of bare boards. The picture is sixteen blocks each way, so a unit of it is a block."""
    dx, dy, dz = min(16, x1 - x0), min(16, y1 - y0), min(16, z1 - z0)
    f = {'up': [0, 0, dx, dz], 'down': [0, 4, dx, 4 + dz], 'north': [0, 2, dx, 2 + dy], 'south': [0, 6, dx, 6 + dy], 'east': [0, 1, dz, 1 + dy], 'west': [3, 1, 3 + dz, 1 + dy]}
    return whole(x0, y0, z0, x1, y1, z1, {k: {'uv': [min(16, q) for q in v], 'texture': tex} for k, v in f.items()}, **more)


def castle_model(outer):
    """The castle: two painted boards a few steps apart with floors, ladders and somebody's things between them."""
    pin = PARTS['castle'][1]
    x = lambda a: 8 + a - pin[0]  # noqa: E731
    y = lambda h: 8 + h - pin[1]  # noqa: E731
    x0, y0, x1, y1 = x(outer.a0), y(outer.h0), x(outer.a1), y(outer.h1)
    out = [flat(x0, y0, x1, y1, 8 + 2.5, '#out', 'south'), flat(x0, y0, x1, y1, 8 - 2.5, '#out', 'north', mirror=True),
           flat(x0, y0, x1, y1, 8 + 2.12, '#in', 'north', mirror=True), flat(x0, y0, x1, y1, 8 - 2.12, '#in', 'south')]
    for z0, z1 in ((2.12, 2.48), (-2.48, -2.12)):
        out += rims(outer.alpha, outer.a0, outer.h0, outer.a1, outer.h1, pin, z0, z1, 0.5)
    low, high = 8 - 2.12, 8 + 2.12
    # Floors, each with a hole where a ladder comes up.
    out.append(boards_of(x(-12.4), y(40.7), low, x(9.8), y(DECK), high))
    for h, a0, a1, hole in ((WALK, REAR_X[0] - OUT, FRONT_X[1] + OUT, (-4.5, -3.3)), (REAR, REAR_X[0] - 0.7, REAR_X[1] + 0.7, (-6.6, -5.4)), (ROOM, FRONT_X[0], FRONT_X[1], (2.6, 3.8)), (FRONT, FRONT_X[0] - 0.7, FRONT_X[1] + 0.7, (7.2, 8.4))):
        side = -1 if h != REAR else 1
        out.append(boards_of(x(a0), y(h - 0.35), low, x(hole[0]), y(h), high))
        out.append(boards_of(x(hole[1]), y(h - 0.35), low, x(a1), y(h), high))
        out.append(boards_of(x(hole[0]), y(h - 0.35), low if side > 0 else 8 - 0.9, x(hole[1]), y(h), 8 + 0.9 if side > 0 else high))
        at = 8 + side * 2.06
        below = {WALK: DECK, FRONT: ROOM}.get(h, WALK)
        step = below
        while step < h + 0.9:
            top = min(step + 1, h + 1.0)
            up = 16 - 16 * (top - step)
            out.append(flat(x(hole[0]) + 0.1, y(step), x(hole[1]) - 0.1, y(top), at, '#goods', 'south' if side < 0 else 'north', uv=(8, up / 8, 10, 2)))
            step += 1
    # The two ends were never painted. They are open where somebody steps across to the next one.
    for a, top in ((REAR_X[0], 59.5), (FRONT_X[1], 66.5)):
        d = 0.18
        for h0, h1, z0, z1 in ((DECK, WALK, low, high), (WALK, WALK + 4.0, low, 8 - 1.15), (WALK, WALK + 4.0, 8 + 1.15, high), (WALK + 4.0, top, low, high)):
            out.append(boards_of(x(a) - d, y(h0), z0, x(a) + d, y(h1), z1, '#upright'))
    # The rail round each gallery, open towards the sides, where the next one goes by.
    for a, way in ((REAR_X[0], -1), (FRONT_X[1], 1)):
        tip = a + way * OUT
        for z in (low, 8, high):
            out.append(boards_of(x(tip) - 0.12, y(WALK), z - 0.12, x(tip) + 0.12, y(WALK + 1.1), z + 0.12, '#upright'))
        out.append(boards_of(x(tip) - 0.16, y(WALK + 1.0), low - 0.1, x(tip) + 0.16, y(WALK + 1.2), high + 0.1))
        out.append(boards_of(min(x(a), x(tip)), y(WALK - 0.36), low - 0.4, max(x(a), x(tip)), y(WALK - 0.01), low))
        out.append(boards_of(min(x(a), x(tip)), y(WALK - 0.36), high, max(x(a), x(tip)), y(WALK - 0.01), high + 0.4))
    # what stands about in it
    barrel, lid, crate, sack, straw, cloth_, rope = good(0, 0), good(1, 0), good(2, 0), good(3, 0), good(0, 1), good(1, 1), good(2, 1)
    d = y(DECK)
    for a, z, up in ((-10.2, -1.2, 0), (-9.0, -1.35, 0), (-9.7, -1.25, 1.12), (7.9, 1.3, 0), (6.7, 1.35, 0)):
        out.append(thing(x(a), d + up, 8 + z, 0.98, 1.1, 0.98, barrel, lid))
    out.append(thing(x(-10.1), d, 8 + 1.2, 1.5, 1.1, 1.3, crate, crate))
    out.append(thing(x(-10.0), d + 1.1, 8 + 1.25, 1.0, 0.9, 1.0, crate, crate))
    for a, z in ((-8.3, 1.35), (-7.4, 1.25)):
        out.append(thing(x(a), d, 8 + z, 0.9, 0.75, 0.8, sack, sack))
        out.append(thing(x(a), d + 0.75, 8 + z, 0.34, 0.22, 0.34, rope, rope))
    # The chest somebody opens. It stands against the front end.
    out.append(thing(x(4.6), d, 8 - 1.35, 1.7, 0.75, 1.1, good(2, 0, 0, 4, 16, 16), crate))
    out.append(thing(x(4.6), d + 0.75, 8 - 1.35, 1.76, 0.4, 1.16, good(2, 0, 0, 0, 16, 5), crate))
    out.append(thing(x(4.6), d + 0.55, 8 - 0.76, 0.3, 0.42, 0.12, good(1, 1, 5, 5, 9, 9), good(5, 1)))
    # A bed of straw with a blanket, a brazier with fire in it and a table laid for one.
    out.append(thing(x(7.2), d, 8 - 1.2, 2.6, 0.3, 1.5, good(0, 1, 0, 0, 16, 5), straw))
    out.append(thing(x(6.8), d + 0.3, 8 - 1.2, 1.7, 0.1, 1.4, good(1, 1, 0, 0, 16, 2), cloth_))
    out.append(thing(x(1.0), d, 8 + 1.1, 0.9, 0.9, 0.9, good(5, 0), good(6, 0)))
    out.append(thing(x(1.0), d + 0.62, 8 + 1.1, 0.72, 0.22, 0.72, good(6, 0), good(6, 0), light_emission=15))
    out.append(thing(x(-6.2), d + 0.85, 8 + 1.45, 1.6, 0.12, 0.9, good(2, 0, 0, 0, 16, 2), good(2, 0)))
    for dx in (-0.6, 0.6):
        out.append(thing(x(-6.2) + dx, d, 8 + 1.45, 0.16, 0.85, 0.7, good(2, 0, 0, 0, 2, 16), good(2, 0)))
    out.append(thing(x(-6.5), d + 0.97, 8 + 1.45, 0.5, 0.26, 0.3, good(3, 1), good(3, 1)))
    out.append(thing(x(-5.8), d + 0.97, 8 + 1.5, 0.24, 0.32, 0.24, good(5, 1), good(5, 1)))
    # Lanterns, one to a floor.
    for a, h, z in ((-0.6, WALK - 0.35, 0), (-7.9, REAR - 0.35, 0), (5.6, ROOM - 0.35, 0), (5.2, FRONT - 0.35, 0)):
        out.append(thing(x(a), y(h) - 1.0, 8 + z, 0.42, 0.5, 0.42, good(7, 0, 4, 4, 12, 14), good(5, 1), light_emission=15))
        out.append(thing(x(a), y(h) - 0.5, 8 + z, 0.08, 0.5, 0.08, good(5, 1), good(5, 1)))
    # A flag on each tower, streaming out behind.
    for a, h0, h1, fly in FLAGS:
        out.append(thing(x(a), y(h0), 8, 0.3, h1 - h0, 0.3, good(2, 0, 0, 0, 4, 16), good(5, 1)))
        out.append(thing(x(a), y(h1), 8, 0.6, 0.5, 0.6, good(6, 0, 0, 0, 4, 4), good(6, 0)))
        fx0, fx1, fy0, fy1 = x(a) - fly, x(a), y(h1) - fly * 0.62, y(h1)
        for tex, off, tint in (('#flag', 0.02, True), ('#gild', 0.05, False)):
            out.append(flat(fx0, fy0, fx1, fy1, 8 + off, tex, 'south', mirror=True, tint=tint))
            out.append(flat(fx0, fy0, fx1, fy1, 8 - off, tex, 'north', tint=tint))
    return out


def ladders(pin):
    """A rope ladder down each side of him, from the door of the castle to where somebody can reach it."""
    out = []
    x0, x1 = 8 + LADDER[0] - pin[0], 8 + LADDER[1] - pin[0]
    for side in (-1, 1):
        for h in range(3, 42):
            y = 8 + h - pin[1]
            for face in ('south', 'north'):
                out.append(flat(x0, y, x1, y + 1, 8 + side * 2.8, '#goods', face, uv=(8, 0, 10, 2)))
        y = 8 + DECK - pin[1]
        out.append(boards_of(x0 - 0.35, y - 0.4, 8 + 2.5 if side > 0 else 8 - 3.1, x1 + 0.35, y, 8 + 3.1 if side > 0 else 8 - 2.5))
    return out


def export(boards):
    pics = {name: picture(name, bleed(b.image())) for name, b in boards.items()}
    pics['castle_in'] = picture('castle_in', bleed(inner().image()))
    wood = {'edge': picture('edge', edge(False)), 'lie': picture('edge_lie', edge(True))}
    for name, gold in (('flag', False), ('flag_gold', True)):
        strip = Image.new('RGBA', (64, 40 * 8))
        for i in range(8):
            strip.paste(bleed(flag(i, gold), 3), (0, 40 * i))
        pics[name] = picture(name, strip, {'width': 64, 'height': 40, 'frametime': 3})
    planks_, upright, sheet = picture('planks', planks(True)), picture('planks_up', planks(False)), picture('goods', goods())

    def cut(name, half, q=0.5):
        b = boards[name]
        return rims(b.alpha, b.a0, b.h0, b.a1, b.h1, PARTS[name][1], -half, half, q)
    pin = PARTS['torso'][1]
    model('torso', {'0': pics['torso'], '1': pics['cloth'], '2': pics['gold'], 'goods': sheet, 'planks': planks_, **wood}, both(boards['torso'], pin, 1.2, '#0') + both(boards['cloth'], pin, 1.3, '#1', True) + both(boards['gold'], pin, 1.38, '#2') + cut('torso', 1.12, 1.0) + ladders(pin), True)
    tusk_ = boards['tusk']
    tusks = [dict(e) for e in both(tusk_, (NECK[0] - 21.2, NECK[1] - 27.4), 1.9, '#1')]
    for e in both(tusk_, (NECK[0] - 21.2, NECK[1] - 27.4), 1.62, '#1'):
        # The backs of the tusks, which show past his face.
        side, face = next(iter(e['faces'].items()))
        u = face['uv']
        tusks.append({**e, 'faces': {'north' if side == 'south' else 'south': {'uv': [u[2], u[1], u[0], u[3]], 'texture': '#1'}}})
    model('head', {'0': pics['head'], '1': pics['tusk'], **wood}, both(boards['head'], NECK, 1.5, '#0') + tusks + cut('head', 1.4))
    ears = both(boards['ear'], (0, 0), 1.86, '#0')
    for e in both(boards['ear'], (0, 0), 1.68, '#0'):
        side, face = next(iter(e['faces'].items()))
        u = face['uv']
        ears.append({**e, 'faces': {'north' if side == 'south' else 'south': {'uv': [u[2], u[1], u[0], u[3]], 'texture': '#0'}}})
    model('ear', {'0': pics['ear']}, ears)
    for i in range(4):
        model('trunk%d' % i, {'0': pics['trunk%d' % i], **wood}, both(boards['trunk%d' % i], (0, 0), 1.12 - 0.06 * i, '#0') + cut('trunk%d' % i, 1.0 - 0.06 * i))
    for part, half in (('thigh', 0.50), ('shin', 0.42), ('foot', 0.34)):
        for kind in ('fore', 'hind'):
            name = part + '_' + kind
            model(name, {'0': pics[name], **wood}, both(boards[name], (0, 0), half, '#0') + cut(name, half - 0.06))
    model('tail', {'0': pics['tail']}, both(boards['tail'], (0, 0), 0.22, '#0'))
    model('castle', {'out': pics['castle'], 'in': pics['castle_in'], 'planks': planks_, 'upright': upright, 'goods': sheet, 'flag': pics['flag'], 'gild': pics['flag_gold'], **wood}, castle_model(boards['castle']), True)


def small(im, scale):
    """The same picture with fewer pixels to a block, for somebody further off. An edge stays an edge."""
    n = S // scale
    a = np.asarray(im).astype(float)
    h, w = a.shape[0] // n, a.shape[1] // n
    a = a[:h * n, :w * n].reshape(h, n, w, n, 4)
    m = a[..., 3:] / 255
    full = m.sum((1, 3))
    c = (a[..., :3] * m).sum((1, 3)) / np.maximum(full, 1e-6)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = np.clip(c, 0, 255)
    out[..., 3] = np.where(full[..., 0] / (n * n) > 0.42, 255, 0)
    return Image.fromarray(out)


def pennants(gold):
    """The two flags as they are seen from far off, on their poles."""
    im = Image.new('RGBA', (66 * S, 84 * S))
    for a, h0, h1, fly in FLAGS:
        if gold:
            pole = Image.new('RGBA', (max(1, int(0.35 * S)), int((h1 - h0) * S)), (96, 66, 40, 255))
            im.paste(pole, (int((a + 30 - 0.17) * S), int((82 - h1) * S)))
        f = flag(2, gold).transpose(Image.FLIP_LEFT_RIGHT).resize((int(fly * S), int(fly * 0.62 * S)), Image.NEAREST)
        im.alpha_composite(f, (int((a + 30 - fly) * S), int((82 - h1) * S)))
    return im


def distant(boards):
    """Him as he is shown from further off: with few parts and then with one, whose legs go round by themselves."""
    body = ('torso', 'gold', 'castle', 'head', 'tusk', 'ear', 'trunk', 'tail')
    plain = together(boards, only=body, castle=0xFFFFFF, still=True)
    plain.alpha_composite(pennants(True))
    dyed = together(boards, only=('cloth',), castle=0xFFFFFF, still=True)
    gold = np.asarray(together(boards, only=('gold', 'ear', 'head', 'castle'), castle=0xFFFFFF, still=True))[..., 3] > 0
    q = np.asarray(dyed).copy()
    q[gold] = 0
    dyed = Image.fromarray(q)
    dyed.alpha_composite(pennants(False))
    pin = (0, 41)
    x0, y0, x1, y1 = 8 - 30 - pin[0] + 0, 8 - 2 - pin[1], 8 + 36 - pin[0], 8 + 82 - pin[1]
    # A model reaches 24 units from its pin, so what is shown at half the size again needs a unit to be more than a block.
    k = 0.5

    def sheets(tex, z, tint=False):
        a, b, c, d = (8 + (v - 8) * k for v in (x0, y0, x1, y1))
        return [flat(a, b, c, d, 8 + z * k, tex, 'south', tint=tint), flat(a, b, c, d, 8 - z * k, tex, 'north', mirror=True, tint=tint)]
    model('mid_body', {'0': picture('mid_body', bleed(small(plain, 4))), '1': picture('mid_dyed', bleed(small(dyed, 4)))}, sheets('#0', 1.0) + sheets('#1', 1.2, True), True)
    for kind, hip in (('hind', HIP), ('fore', SHOULDER)):
        leg_ = Image.new('RGBA', (20 * S, 28 * S))
        for name, down in (('foot', KNEE + SHIN), ('shin', KNEE), ('thigh', 0)):
            b = boards[name + '_' + kind]
            px, py = b.px(0, 0)
            leg_.alpha_composite(b.image(), (int(10 * S - px), int((6 + down) * S - py)))
        t = picture('mid_leg_' + kind, bleed(small(leg_, 4)))
        model('mid_leg_' + kind, {'0': t}, [flat(8 - 10 * k, 8 - 22 * k, 8 + 10 * k, 8 + 6 * k, 8 + 0.4 * k, '#0', 'south'), flat(8 - 10 * k, 8 - 22 * k, 8 + 10 * k, 8 + 6 * k, 8 - 0.4 * k, '#0', 'north', mirror=True)])
    frames = 12
    first = small(plain, 2)
    strip = Image.new('RGBA', (first.width, first.height * frames))
    for i in range(frames):
        one = Image.new('RGBA', first.size)
        for layer in (False, None, True):
            one.alpha_composite(first if layer is None else small(together(boards, i / frames, only=('thigh', 'shin', 'foot'), still=True, sides=(layer,)), 2))
        strip.paste(bleed(one, 3), (0, i * first.height))
    walk = picture('far', strip, {'width': first.width, 'height': first.height, 'frametime': 9})
    model('far', {'0': walk, '1': picture('far_dyed', bleed(small(dyed, 2)))}, sheets('#0', 1.0) + sheets('#1', 1.4, True), True)


# the same in blocks

LEDGER = {'hide': 'gray_concrete light_gray_concrete light_gray_wool stone andesite polished_andesite tuff light_gray_terracotta white_terracotta pink_terracotta pink_wool pink_concrete purple_terracotta magenta_terracotta deepslate smooth_stone cyan_terracotta gray_wool',
          'castle': 'smooth_stone stone_bricks diorite calcite white_concrete snow_block sandstone smooth_sandstone cobblestone andesite black_concrete oak_planks spruce_planks white_terracotta', 'gold': 'gold_block yellow_concrete yellow_terracotta oak_planks spruce_planks'}


def average(name):
    import io
    import zipfile
    jar = zipfile.ZipFile(os.path.join(os.path.expanduser('~'), '.gradle', 'caches', 'fabric-loom', '26.4', 'minecraft-client.jar'))
    picture_ = {'snow_block': 'snow', 'smooth_sandstone': 'sandstone_top'}.get(name, name)
    im = Image.open(io.BytesIO(jar.read('assets/minecraft/textures/block/%s.png' % picture_))).convert('RGB')
    return np.asarray(im.crop((0, 0, 16, 16)), float).mean((0, 1))


def blocks(boards):
    """Him in whole blocks, one for each step of the drawing, for somebody whose game knows no displays. His legs are laid by the Java, since they move.
    A big D is cloth in his own colour and a small one the same in shade."""
    names = {kind: line.split() for kind, line in LEDGER.items()}
    tones = {kind: np.array([average(n) for n in each]) for kind, each in names.items()}
    letters, key = {}, {}
    body = small(together(boards, only=('torso', 'head', 'tusk', 'ear', 'trunk', 'tail'), castle=0xFFFFFF, still=True), 1)
    keep = small(together(boards, only=('castle',), castle=0xFFFFFF, still=True), 1)
    gold = small(together(boards, only=('gold',), castle=0xFFFFFF, still=True), 1)
    cloth_ = small(together(boards, only=('cloth',), castle=0xFFFFFF, still=True), 1)
    over = small(together(boards, only=('head', 'ear', 'tusk'), castle=0xFFFFFF, still=True), 1)
    rows = []
    for y in range(body.height - 2):
        row = ''
        for x in range(body.width):
            pick = None
            for im, kind in ((over, 'hide'), (keep, 'castle'), (gold, 'gold'), (cloth_, 'dye'), (body, 'hide')):
                p = im.getpixel((x, y))
                if p[3]:
                    pick = (kind, p[:3])
                    break
            if pick is None:
                row += '.'
                continue
            if pick[0] == 'dye':
                row += 'D' if sum(pick[1]) > 560 else 'd'
                continue
            c = np.array(pick[1], float)
            # Paint is lighter from far off than from near by, and pink is what tells him from a rock.
            d = tones[pick[0]] - c
            name = names[pick[0]][int(np.argmin((d * np.array([1.0, 1.15, 0.9])) ** 2 @ np.ones(3)))]
            if name not in letters:
                letters[name] = 'abcefghijklmnopqrstuvwxyzABCEFGHIJKLMNOPQRSTUVWXYZ'[len(letters)]
                key[letters[name]] = 'minecraft:' + name
            row += letters[name]
        rows.append(row)
    data = {'left': -30, 'top': 81, 'key': key, 'rows': rows}
    path = os.path.join(os.path.dirname(HERE), 'src', 'main', 'resources', 'civilcraft', 'crossing_elephant.json')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, indent='\t')
        f.write('\n')
    return data


def main():
    boards = {name: make() for name, (make, _) in PARTS.items()}
    export(boards)
    distant(boards)
    blocks(boards)
    if '--look' in sys.argv:
        folder = sys.argv[sys.argv.index('--look') + 1]
        back = Image.new('RGBA', (66 * S * 2, 84 * S), (176, 204, 232, 255))
        ground = Image.new('RGBA', (66 * S * 2, 2 * S + 1), (240, 246, 250, 255))
        back.paste(ground, (0, 82 * S))
        back.alpha_composite(together(boards, walk=False, castle=DYES[0]), (0, 0))
        back.alpha_composite(together(boards, 0.1, castle=DYES[1]), (66 * S, 0))
        back.save(os.path.join(folder, 'elephant.png'))
        w = Image.new('RGBA', (1500, 900), (120, 150, 180, 255))
        x = y = row = 0
        for name, b in boards.items():
            im = b.image()
            if x + im.width > 1500:
                x, y, row = 0, y + row + 6, 0
            w.alpha_composite(im, (x, y))
            x, row = x + im.width + 6, max(row, im.height)
        w.save(os.path.join(folder, 'parts.png'))


if __name__ == '__main__':
    main()
