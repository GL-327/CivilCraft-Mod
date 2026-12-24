"""The sign painter's hand for E12: how something flat is painted until it looks round.

A shape is drawn as a line through a few points. How far each place lies from its edge says how far it would bulge out if it were stuffed, that
says which way it faces, and that says how much light it gets. The strokes of the brush run round the form. Then the heat gets at it: the paint
cracks, lifts in blisters and comes off in places down to the white ground and the board.

Everything here works on arrays with the top row first. Places are given in blocks, a along and h up, and a Board knows where they lie."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

S = 8  # pixels for one block
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16 - 0.5


def rgb(v):
    return np.array([v >> 16 & 255, v >> 8 & 255, v & 255], float)


def ramp(*colours):
    return np.array([rgb(c) for c in colours])


HIDE = ramp(0x2A2430, 0x3E3544, 0x544A5A, 0x6B606F, 0x837884, 0x9A8F98, 0xB1A6AA, 0xC6BCBB, 0xD9D0CA, 0xEAE2D8)
PINK = ramp(0x4A2832, 0x6B3C48, 0x8C5460, 0xAA6E78, 0xC48890, 0xD6A2A5, 0xE4BAB8, 0xEECFCA, 0xF5E0DA, 0xFAEDE6)
STONE = ramp(0x3A3638, 0x544E4C, 0x6F6860, 0x8A8276, 0xA49B8B, 0xBCB29F, 0xD0C7B3, 0xE1D9C6, 0xEEE8D8, 0xF8F4E8)
RED = ramp(0x3A0E12, 0x561418, 0x761C1E, 0x962824, 0xB2362C, 0xC84A38, 0xD8644C, 0xE48468, 0xEEA68C, 0xF6C8B0)
GOLD = ramp(0x4A2E0E, 0x6C4614, 0x8E601C, 0xAE7C26, 0xCA9832, 0xDEB248, 0xECC866, 0xF5DB8C, 0xFBEAB4, 0xFFF6D8)
WHITE = ramp(0x6A5E54, 0x85786A, 0xA09382, 0xB9AD9A, 0xCEC4B0, 0xDFD7C4, 0xEBE5D5, 0xF4F0E4, 0xFAF7EF, 0xFFFEFA)
WOOD = ramp(0x2C1C10, 0x422A17, 0x5A3B20, 0x734D2A, 0x8C6135, 0xA37642, 0xB98C54, 0xCCA36A, 0xDDBA84, 0xEBD1A2)
IRON = ramp(0x1C1C22, 0x2A2B33, 0x3A3C46, 0x4C4F5A, 0x60646F, 0x767A85, 0x8E929B, 0xA7ABB2, 0xC1C5CA, 0xDCDFE2)
LINE = rgb(0x1E161C)
GESSO = rgb(0xEFE6D2)


def spline(points, closed=True, steps=14):
    """A smooth line through the points."""
    p = [np.array(q, float) for q in points]
    n = len(p)
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (p[(i + k) % n] if closed else p[min(n - 1, max(0, i + k))] for k in (-1, 0, 1, 2))
        for j in range(steps):
            t = j / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return out


def distance(mask, rim=True):
    """For every place inside how many pixels it is to the nearest one outside. With ``rim`` what lies past the edge of the picture is outside."""
    h, w = mask.shape
    big = 1e6
    up = np.where(mask, big, 0.0)
    for y in range(1, h):
        up[y] = np.minimum(up[y], up[y - 1] + 1)
    for y in range(h - 2, -1, -1):
        up[y] = np.minimum(up[y], up[y + 1] + 1)
    if rim:
        rows = np.arange(h)[:, None]
        up = np.minimum(np.minimum(up, rows + 1), h - rows)
    xs = np.arange(-1, w + 1)
    padded = np.zeros((h, w + 2)) if rim else np.full((h, w + 2), big)
    padded[:, 1:-1] = up
    out = np.empty((h, w))
    for x in range(w):
        out[:, x] = np.min(padded ** 2 + (xs - x) ** 2, axis=1)
    return np.sqrt(out) * mask


def noise(shape, size, seed):
    """Soft noise from -1 to 1 with features about so many pixels wide."""
    h, w = shape
    r = np.random.default_rng(seed)
    gh, gw = int(h / size) + 3, int(w / size) + 3
    g = r.uniform(-1, 1, (gh, gw))
    y, x = np.arange(h) / size, np.arange(w) / size
    iy, ix = y.astype(int), x.astype(int)
    ty, tx = y - iy, x - ix
    ty, tx = (ty * ty * (3 - 2 * ty))[:, None], (tx * tx * (3 - 2 * tx))[None, :]
    a, b, c, d = g[iy][:, ix], g[iy][:, ix + 1], g[iy + 1][:, ix], g[iy + 1][:, ix + 1]
    return a + (b - a) * tx + (c - a) * ty + (a - b - c + d) * tx * ty


def cells(shape, size, seed):
    """How much nearer the nearest of some scattered points is than the next one: nought on the line between two."""
    h, w = shape
    r = random.Random(seed)
    points = []
    for gy in range(-1, int(h / size) + 2):
        for gx in range(-1, int(w / size) + 2):
            points.append(((gx + r.random()) * size, (gy + r.random()) * size))
    y, x = np.mgrid[0:h, 0:w]
    best = np.full(shape, 1e9)
    second = np.full(shape, 1e9)
    for px, py in points:
        d = np.hypot(x - px, y - py)
        nearer = d < best
        second = np.where(nearer, best, np.minimum(second, d))
        best = np.where(nearer, d, best)
    return second - best


def soften(f, times=1):
    for _ in range(times):
        p = np.pad(f, 1, mode='edge')
        f = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * p[1:-1, 1:-1]) / 8
    return f


def strokes(high, seed, length=9, grain=1.7):
    """Fine noise drawn out along the lines of equal height: the marks of a brush that goes round the form."""
    gy, gx = np.gradient(soften(high, 6))
    tx, ty = -gy, gx
    n = np.hypot(tx, ty) + 1e-6
    # Where the form is flat the brush goes level.
    flat = np.clip(n * 6, 0, 1)
    tx, ty = tx / n * flat + (1 - flat), ty / n * flat
    base = noise(high.shape, grain, seed)
    h, w = high.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    total = base.copy()
    for way in (-1, 1):
        x, y = xx.copy(), yy.copy()
        for _ in range(length):
            ix, iy = np.clip(x.round().astype(int), 0, w - 1), np.clip(y.round().astype(int), 0, h - 1)
            x += way * tx[iy, ix]
            y += way * ty[iy, ix]
            ix, iy = np.clip(x.round().astype(int), 0, w - 1), np.clip(y.round().astype(int), 0, h - 1)
            total += base[iy, ix]
    total -= total.mean()
    return total / (np.abs(total).max() + 1e-6)


class Board:
    """A picture of the ground from a0 to a1 and from h0 to h1, in blocks. What is painted is kept as light and colour until it is finished."""

    def __init__(self, a0, h0, a1, h1, scale=S):
        self.a0, self.h0, self.a1, self.h1, self.s = a0, h0, a1, h1, scale
        self.w, self.h = int(round((a1 - a0) * scale)), int(round((h1 - h0) * scale))
        self.colour = np.zeros((self.h, self.w, 3))
        self.alpha = np.zeros((self.h, self.w), bool)

    def px(self, a, h):
        return (a - self.a0) * self.s, (self.h1 - h) * self.s

    def shape(self, points, smooth=True, closed=True):
        """The inside of a line through some points, true or false for each pixel."""
        line = spline(points) if smooth else points
        big = 4
        im = Image.new('L', (self.w * big, self.h * big))
        ImageDraw.Draw(im).polygon([tuple(v * big for v in self.px(*p)) for p in line], fill=255)
        return np.asarray(im.resize((self.w, self.h), Image.BOX), float) > 127

    def band(self, points, wide, smooth=True):
        """A line with a width, given once or as a list along it."""
        line = spline(points, closed=False, steps=10) if smooth else [np.array(p, float) for p in points]
        big = 4
        im = Image.new('L', (self.w * big, self.h * big))
        d = ImageDraw.Draw(im)
        n = len(line)
        for i, p in enumerate(line):
            t = i / max(1, n - 1)
            r = (wide if isinstance(wide, (int, float)) else float(np.interp(t, np.linspace(0, 1, len(wide)), wide))) / 2 * self.s * big
            x, y = (v * big for v in self.px(*p))
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
            if i:
                px, py = (v * big for v in self.px(*line[i - 1]))
                dx, dy = x - px, y - py
                m = math.hypot(dx, dy) or 1
                nx, ny = -dy / m * r, dx / m * r
                d.polygon(((px + nx, py + ny), (x + nx, y + ny), (x - nx, y - ny), (px - nx, py - ny)), fill=255)
        return np.asarray(im.resize((self.w, self.h), Image.BOX), float) > 127

    def round_(self, a, h, ra, rh=None):
        rh = ra if rh is None else rh
        y, x = np.mgrid[0:self.h, 0:self.w]
        cx, cy = self.px(a, h)
        return ((x + 0.5 - cx) / (ra * self.s)) ** 2 + ((y + 0.5 - cy) / (rh * self.s)) ** 2 <= 1

    def bulge(self, a, h, ra, rh, high):
        """A swelling on something: the height of half an egg there, nought outside it."""
        y, x = np.mgrid[0:self.h, 0:self.w]
        cx, cy = self.px(a, h)
        d = ((x + 0.5 - cx) / (ra * self.s)) ** 2 + ((y + 0.5 - cy) / (rh * self.s)) ** 2
        return high * self.s * np.clip(1 - d, 0, 1) ** 0.8

    def dome(self, mask, wide):
        """How far a stuffed shape stands out: round at the edge over so many blocks and level further in."""
        r = wide * self.s
        t = np.clip(distance(mask) / r, 0, 1)
        return r * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))

    def light(self, high, seed, sun=(0.42, -0.74, 0.53), low=0.16, brush=0.085):
        """How light each place is, from 0 to 1, once the sun is on it and the brush has been over it."""
        gy, gx = np.gradient(soften(high, 2))
        n = np.stack((-gx, -gy, np.ones_like(gx)), -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        s = np.array(sun) / np.linalg.norm(sun)
        lit = np.clip((n * s).sum(-1), 0, 1)
        # A little light comes back up off the snow, so that a belly is not black.
        back = np.clip((n * np.array([-0.1, 0.86, 0.5])).sum(-1), 0, 1)
        v = low + (1 - low) * (0.82 * lit ** 0.9 + 0.13 * back)
        return v + brush * strokes(high, seed) + 0.05 * noise(high.shape, 22, seed + 1)

    def lay(self, mask, light, colours, other=None, share=None):
        """Puts paint on: light picks the tone out of a ramp, in steps and with a little of the next one worked in. ``share`` mixes in the same tone of another ramp."""
        n = len(colours)
        dots = np.tile(BAYER, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w]
        i = np.clip(np.floor(np.clip(light, 0, 0.999) * n + 0.42 * dots), 0, n - 1).astype(int)
        c = colours[i]
        if other is not None:
            m = np.clip(np.floor(np.clip(share, 0, 1) * 4 + 0.6 * dots + 0.5) / 4, 0, 1)[..., None]
            c = c + (other[i] - c) * m
        self.colour[mask] = c[mask]
        self.alpha |= mask

    def tint(self, mask, colour, much):
        """A thin wash of one colour."""
        much = np.broadcast_to(np.asarray(much, float), mask.shape)[..., None]
        self.colour = np.where(mask[..., None], self.colour + (rgb(colour) - self.colour) * much, self.colour)

    def edge(self, mask, wide, seed, colour=LINE, heavy=0.55):
        """The dark line a sign painter draws round everything, a little thicker where he leaned on the brush."""
        d = distance(mask)
        w = wide * (1 + heavy * noise(mask.shape, 26, seed))
        on = mask & (d <= w)
        self.colour[on] = colour
        soft = mask & (d > w) & (d <= w + 1.2)
        self.colour[soft] = self.colour[soft] * 0.6 + colour * 0.4

    def line(self, points, wide, colour=LINE, much=1.0, smooth=True, on=None, shine=0.0):
        """A line of paint, and with ``shine`` a light one below it, which makes a fold of it."""
        m = self.band(points, wide, smooth)
        if on is not None:
            m &= on
        if shine:
            low = np.zeros_like(m)
            k = max(1, int(round((wide if isinstance(wide, (int, float)) else max(wide)) * self.s * 0.7)))
            low[k:] = m[:-k]
            low &= ~m & (self.alpha if on is None else on)
            self.colour[low] = np.clip(self.colour[low] * (1 + shine * 0.5) + 60 * shine, 0, 255)
        self.colour[m] = self.colour[m] * (1 - much) + np.asarray(colour, float) * much
        self.alpha |= m & (much >= 1) & (on is None)

    def rivet(self, a, h, r=0.62):
        """A round brass head where two boards are pinned together."""
        m = self.round_(a, h, r)
        y, x = np.mgrid[0:self.h, 0:self.w]
        cx, cy = self.px(a, h)
        v = 0.55 - 0.5 * ((x - cx) * -0.5 + (y - cy) * 0.8) / (r * self.s)
        self.lay(m, v, GOLD)
        self.edge(m, 1.0, 3)

    def heat(self, seed, much=1.0, keep=None):
        """What the fire in that lane did to the paint: a net of cracks, blisters, places where it came off and a brown edge at the bottom."""
        mask = self.alpha.copy()
        d = distance(mask)
        r = random.Random(seed)
        shape = mask.shape
        worn = noise(shape, 40, seed + 5)
        crack = (cells(shape, 15, seed) < 1.1) & mask & (worn > -0.15) & (d > 3)
        fine = (cells(shape, 7, seed + 1) < 0.8) & mask & (worn > 0.42) & (d > 3)
        safe = np.zeros(shape, bool) if keep is None else keep
        for m, v in ((crack, 0.80), (fine, 0.86)):
            self.colour[m & ~safe] *= v
        y, x = np.mgrid[0:self.h, 0:self.w]
        area = mask.sum() / self.s ** 2
        spots = np.argwhere(mask & (d > 4) & ~safe)
        if len(spots) == 0:
            return
        for _ in range(int(area * 0.05 * much)):
            cy, cx = spots[r.randrange(len(spots))]
            rad = r.uniform(1.8, 4.6)
            q = np.hypot(x - cx, (y - cy) * 1.15) / rad
            m = (q < 1) & mask & ~safe
            side = ((x - cx) * 0.45 - (y - cy) * 0.9) / rad
            f = 1 + 0.30 * np.clip(side, -1, 1) * np.clip(q * 1.4, 0, 1)
            self.colour[m] = np.clip(self.colour[m] * f[m][:, None] + 14 * np.clip(side, 0, 1)[m][:, None], 0, 255)
            rim = (np.abs(q - 1.05) < 0.22) & (side < 0.1) & mask & ~safe
            self.colour[rim] *= 0.72
        for _ in range(int(area * 0.012 * much) + (1 if much > 0.6 else 0)):
            cy, cx = spots[r.randrange(len(spots))]
            # More of it comes off near an edge.
            if d[cy, cx] > 26 and r.random() < 0.6:
                continue
            rad = r.uniform(2.6, 7.5)
            wild = noise(shape, 5, r.randrange(1 << 30))
            q = np.hypot((x - cx) * r.uniform(0.7, 1.3), y - cy) / rad + 0.42 * wild
            bare = (q < 1) & mask & ~safe
            wood = (q < 0.52) & bare
            self.colour[bare] = GESSO * (0.93 + 0.07 * np.random.default_rng(seed).random((bare.sum(), 1)))
            grain = np.clip(0.62 + 0.2 * noise((shape[0], shape[1]), 3, seed + 9), 0, 0.99)
            self.colour[wood] = WOOD[(grain[wood] * 10).astype(int)]
            lift = np.zeros_like(bare)
            lift[:-1] = bare[1:] & ~bare[:-1]
            lift |= np.roll(bare, 1, 1) & ~bare
            self.colour[lift & mask] *= 0.55
            low = np.zeros_like(bare)
            low[1:] = bare[:-1] & ~bare[1:]
            low &= mask
            self.colour[low] = np.clip(self.colour[low] * 1.18 + 16, 0, 255)

    def scorch(self, seed, reach=16, much=0.5, side='low'):
        """Brown where the flames stood nearest."""
        ys = np.arange(self.h)[:, None] / self.h
        f = np.clip((ys if side == 'low' else 1 - ys) - (1 - reach / self.h), 0, 1) * self.h / reach
        f = np.clip(f + 0.35 * noise((self.h, self.w), 14, seed) - 0.1, 0, 1) * much
        self.tint(self.alpha, 0x3A2210, f)

    def image(self):
        out = np.zeros((self.h, self.w, 4), np.uint8)
        out[..., :3] = np.clip(self.colour, 0, 255)
        out[..., 3] = self.alpha * 255
        out[~self.alpha] = 0
        return Image.fromarray(out)


def bleed(image, times=8):
    """Carries the colour of the edge out into what is clear, so that nothing dark shows round it when it is seen small."""
    a = np.asarray(image).astype(float)
    c, m = a[..., :3].copy(), a[..., 3] > 0
    for _ in range(times):
        p, q = np.pad(c * m[..., None], ((1, 1), (1, 1), (0, 0))), np.pad(m.astype(float), 1)
        s = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
        n = q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]
        new = ~m & (n > 0)
        c[new] = (s[new] / n[new][:, None])
        m = m | new
    out = np.asarray(image).copy()
    out[..., :3] = np.clip(c, 0, 255)
    return Image.fromarray(out)
