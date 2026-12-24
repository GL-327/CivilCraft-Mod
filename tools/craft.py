"""The mason's kit: whole parts for good buildings, drawn on a copykit Build.

    from craft import Craft
    k = Craft(c.build('saltglass_dish_hut', (48, 40, 44), 'why the place is there'))
    k.fill(4, 0, 4, 30, 0, 20, {'stone_bricks': 5, 'andesite': 1})
    k.done()

Blocks are written as the game writes them, states and all: 'spruce_stairs[facing=north]', and 'cc:salt_crust' for one of ours.
Anywhere a block is asked for a mix does too: a list, or a dict of block to weight, and each cell picks its own.
Directions are the words north (z falls), south, west and east (x grows). A stair faces its high side, everything else faces the
way its front looks. y 0 is the ground course and people stand at y 1. All corners given may be in any order.

`python tools/craft.py structures/<name>.json out.png` draws a spec from two corners, from above with the roof off and cut
through the middle, and prints what check() finds: blocks in the air, lamps on nothing, chests nobody can walk to.
"""

import json
import math
import os
import random
import re
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
BACK = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
RIGHT = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
LEFT = {v: k for k, v in RIGHT.items()}
FULL = {'stone_brick': 'stone_bricks', 'brick': 'bricks', 'mossy_stone_brick': 'mossy_stone_bricks', 'deepslate_brick': 'deepslate_bricks', 'deepslate_tile': 'deepslate_tiles',
        'mud_brick': 'mud_bricks', 'tuff_brick': 'tuff_bricks', 'nether_brick': 'nether_bricks', 'red_nether_brick': 'red_nether_bricks', 'end_stone_brick': 'end_stone_bricks',
        'prismarine_brick': 'prismarine_bricks', 'polished_blackstone_brick': 'polished_blackstone_bricks', 'quartz': 'quartz_block', 'purpur': 'purpur_block', 'resin_brick': 'resin_bricks'}
WOODS = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'poplar', 'bamboo', 'crimson', 'warped')


def full(stairs):
    """The whole block a kind of stairs or slab is cut from."""
    stem = re.sub(r'_(stairs|slab|wall)$', '', stairs.split('[')[0])
    return FULL.get(stem, stem + '_planks' if stem in WOODS else stem)


def kin(stairs, kind):
    """The slab, wall or fence that goes with some stairs."""
    return re.sub(r'_(stairs|slab|wall|planks)$', '', stairs.split('[')[0]) + '_' + kind


class Craft:
    def __init__(self, build):
        self.b, self.size = build, build.size
        self.rng = random.Random(build.name)

    # blocks

    def r(self, block):
        if isinstance(block, dict):
            return [self.r(n) for n, w in block.items() for _ in range(w)]
        if isinstance(block, (list, tuple)):
            return [q for n in block for q in ([self.r(n)] if isinstance(n, str) else self.r(n))]
        if block in self.b.palette:
            return block
        role = re.sub(r'[^a-z0-9]+', '_', block.replace('minecraft:', '')).strip('_')
        self.b.use(**{role: block})
        return role

    def set(self, x, y, z, block):
        role = self.r(block)
        self.b.set(x, y, z, role if isinstance(role, str) else self.rng.choice(role))
        return self

    def soft(self, x, y, z, block):
        """Sets a block only where nothing stands yet."""
        return self.set(x, y, z, block) if self.empty(x, y, z) else self

    def get(self, x, y, z):
        """The block at a place without its states, or None."""
        role = self.b.grid.get((int(round(x)), int(round(y)), int(round(z))))
        return None if role in (None, 'air') else self.b.palette[role].split('[')[0].split(':')[1]

    def empty(self, x, y, z):
        return self.b.grid.get((int(round(x)), int(round(y)), int(round(z)))) in (None, 'air')

    def fill(self, x0, y0, z0, x1, y1, z1, block):
        role = self.r(block)
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.b.set(x, y, z, role if isinstance(role, str) else self.rng.choice(role))
        return self

    def air(self, x0, y0, z0, x1, y1, z1):
        return self.fill(x0, y0, z0, x1, y1, z1, 'air')

    def unset(self, x0, y0, z0, x1, y1, z1):
        """Leaves the world's own ground or air there."""
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.b.grid.pop((x, y, z), None)
        return self

    def ring(self, x0, y0, z0, x1, y1, z1, block):
        """Four walls with nothing inside or over them."""
        return self.fill(x0, y0, z0, x1, y1, z0, block).fill(x0, y0, z1, x1, y1, z1, block).fill(x0, y0, z0, x0, y1, z1, block).fill(x1, y0, z0, x1, y1, z1, block)

    def disc(self, cx, y, cz, r, block, inner=0):
        """A round floor, or a ring when inner is given."""
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                d = math.hypot(x - cx, z - cz)
                if d <= r + 0.35 and d > inner - 0.65 if inner else d <= r + 0.35:
                    self.set(x, y, z, block)
        return self

    def drum(self, cx, y0, y1, cz, r, block, inside='air', piers=0, pier=None):
        """A round wall. inside None leaves what is there. piers stand one block out."""
        for y in range(y0, y1 + 1):
            if inside:
                self.disc(cx, y, cz, r - 1, inside)
            self.disc(cx, y, cz, r, block, inner=r)
            for i in range(piers):
                a = math.tau * (i + 0.5) / piers
                self.set(cx + math.cos(a) * (r + 1), y, cz + math.sin(a) * (r + 1), pier or block)
        return self

    def ball(self, cx, cy, cz, r, block, hollow=0, squash=1.0, rough=0.0):
        """rough 0.3 makes it a boulder or a clump of leaves."""
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for y in range(int(cy - r * squash) - 1, int(cy + r * squash) + 2):
                for z in range(int(cz - r) - 1, int(cz + r) + 2):
                    d = math.sqrt((x - cx) ** 2 + ((y - cy) / squash) ** 2 + (z - cz) ** 2) + (self.rng.random() - 0.5) * rough * r
                    if d <= r + 0.2 and (not hollow or d > r - hollow):
                        self.set(x, y, z, block)
        return self

    def line(self, a, b, block, thick=0):
        n = max(1, int(max(abs(b[i] - a[i]) for i in range(3)) * 1.5))
        for i in range(n + 1):
            p = [a[j] + (b[j] - a[j]) * i / n for j in range(3)]
            self.ball(*p, thick, block) if thick else self.set(*p, block)
        return self

    def way(self, facing, a, b=0):
        """dx, dz of a steps along facing and b steps to its right."""
        dx, dz = DIRS[facing]
        rx, rz = DIRS[RIGHT[facing]]
        return dx * a + rx * b, dz * a + rz * b

    # walls and openings

    def wall(self, x0, z0, x1, z1, y, h, out, main, pier=None, every=6, plinth=None, course=None, cornice=None, window=None, foot=None):
        """A wall with depth along x or z. out is the way its face looks.

        Piers stand one block out about every `every` blocks and at both ends. plinth is a whole block one out along the foot with foot (a slab)
        on it, course a slab one out at half height, cornice some stairs upside down one out at the top.
        window(x, y, z, bay) is called for the middle of each bay, bay is its clear width.
        """
        ox, oz = DIRS[out]
        cells = [(x, z0) for x in range(min(x0, x1), max(x0, x1) + 1)] if z0 == z1 else [(x0, z) for z in range(min(z0, z1), max(z0, z1) + 1)]
        n = len(cells)
        bays = max(1, round((n - 1) / every))
        at = sorted({round(i * (n - 1) / bays) for i in range(bays + 1)})
        for i, (x, z) in enumerate(cells):
            self.fill(x, y, z, x, y + h - 1, z, main)
            if plinth:
                self.set(x + ox, y, z + oz, plinth)
                if foot:
                    self.set(x + ox, y + 1, z + oz, foot)
            if course:
                self.set(x + ox, y + h // 2, z + oz, kin(course, 'slab') + '[type=top]')
            if cornice:
                self.set(x + ox, y + h - 1, z + oz, '%s[facing=%s,half=top]' % (cornice, BACK[out]))
            if pier and i in at:
                self.fill(x + ox, y, z + oz, x + ox, y + h - (2 if cornice else 1), z + oz, pier)
        if window:
            for i, j in zip(at, at[1:]):
                x, z = cells[(i + j) // 2]
                window(x, y, z, j - i - 1)
        return self

    def window(self, x, y, z, out, w=2, h=3, glass='glass_pane', sill=None, lintel=None, shutters=None, box=None):
        """An opening w wide and h high, its middle at x, z and its foot at y, in a wall that looks out. sill and lintel are stairs or slabs one
        block out, shutters a kind of trapdoor, box a plant for a flower box under it."""
        a0 = -((w - 1) // 2)
        for i in range(a0, a0 + w):
            dx, dz = self.way(out, 0, i)
            for j in range(h):
                self.set(x + dx, y + j, z + dz, glass)
            ox, oz = self.way(out, 1, i)
            if sill:
                self.set(x + ox, y - 1, z + oz, '%s[facing=%s,half=top]' % (sill, BACK[out]) if sill.endswith('_stairs') else sill)
            if lintel:
                self.set(x + ox, y + h, z + oz, '%s[facing=%s,half=top]' % (lintel, BACK[out]) if lintel.endswith('_stairs') else lintel)
            if box:
                self.set(x + ox, y - 1, z + oz, 'grass_block').set(x + ox, y, z + oz, box)
        if shutters:
            for i in (a0 - 1, a0 + w):
                ox, oz = self.way(out, 1, i)
                for j in range(h):
                    self.set(x + ox, y + j, z + oz, '%s[facing=%s,half=bottom,open=true]' % (shutters, out))
        return self

    def arch(self, x, y, z, out, w, h, depth=1, trim=None, stairs=None, key=None):
        """A way through, w wide and h high to the crown, depth blocks inwards from the face at x, z. stairs round its top corners, trim frames it on the face, key is
        the stone in the middle of the crown."""
        a0 = -((w - 1) // 2)
        right, left = RIGHT[out], LEFT[out]
        for d in range(depth):
            for i in range(-1, w + 1):
                for j in range(h + 1):
                    dx, dz = self.way(out, -d, a0 + i)
                    inside = 0 <= i < w and j < h
                    if inside:
                        self.set(x + dx, y + j, z + dz, 'air')
                        if stairs and w > 2 and i in (0, w - 1) and j == h - 1:
                            self.set(x + dx, y + j, z + dz, '%s[facing=%s,half=top]' % (stairs, left if i == 0 else right))
                    elif trim and d == 0:
                        self.set(x + dx, y + j, z + dz, trim)
        if key:
            self.set(x, y + h, z, key)
        return self

    def door(self, x, y, z, facing, kind='spruce_door', double=False, opened=False):
        """facing is the way somebody inside looks when they walk out of it. A double one takes the cell to the right too."""
        for i in range(2 if double else 1):
            dx, dz = self.way(facing, 0, i)
            for half in ('lower', 'upper'):
                self.set(x + dx, y + (half == 'upper'), z + dz, '%s[facing=%s,half=%s,hinge=%s,open=%s]' % (kind, BACK[facing], half, 'right' if i == 0 else 'left', str(opened).lower()))
        return self

    def colonnade(self, x0, z0, x1, z1, y, h, every, shaft, base=None, cap=None):
        """Columns from one end to the other with a foot and a head."""
        n = max(1, round(max(abs(x1 - x0), abs(z1 - z0)) / every))
        for i in range(n + 1):
            x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n)
            self.fill(x, y, z, x, y + h - 1, z, shaft)
            for block, yy in ((base, y), (cap, y + h - 1)):
                if not block:
                    continue
                self.set(x, yy, z, full(block) if block.endswith('_stairs') else block)
                if block.endswith('_stairs'):
                    for d, (dx, dz) in DIRS.items():
                        self.soft(x + dx, yy, z + dz, '%s[facing=%s,half=%s]' % (block, BACK[d], 'top' if yy > y else 'bottom'))
        return self

    def floor(self, x0, z0, x1, z1, y, block, border=None, inlay=None, every=4):
        """A floor with a border course and an inlay block set in a grid."""
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                self.set(x, y, z, border if border and edge else inlay if inlay and (x - x0) % every == every // 2 and (z - z0) % every == every // 2 else block)
        return self

    def beams(self, x0, z0, x1, z1, y, log, every=3, axis='x'):
        """Ceiling beams that run along an axis, one every few blocks."""
        cross = range(min(z0, z1), max(z0, z1) + 1, every) if axis == 'x' else range(min(x0, x1), max(x0, x1) + 1, every)
        for c in cross:
            self.fill(*((x0, y, c, x1, y, c) if axis == 'x' else (c, y, z0, c, y, z1)), '%s[axis=%s]' % (log, axis))
        return self

    # roofs

    def gable(self, x0, z0, x1, z1, y, stairs, end, axis='x', over=1, ridge=None, steep=False, trim=None):
        """A pitched roof over the box of the outer walls, whose top course is at y - 1. The ends are walled up with end. steep rises two a step. trim is a second kind
        of stairs for the two outer edges. Returns the height of the ridge."""
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        a, b = (z0, z1) if axis == 'x' else (x0, x1)
        p, q = (x0, x1) if axis == 'x' else (z0, z1)
        up, down = ('south', 'north') if axis == 'x' else ('east', 'west')

        def lay(i, j, h, block):
            self.set(*((j, h, i) if axis == 'x' else (i, h, j)), block)
        rise, s, h = 2 if steep else 1, 0, y
        while True:
            lo, hi = a - over + s, b + over - s
            if lo > hi:
                break
            h = y + s * rise
            for j in range(p - over, q + over + 1):
                kind = trim if trim and j in (p - over, q + over) else stairs
                if lo == hi:
                    lay(lo, j, h, ridge or kin(kind, 'slab') + '[type=bottom]')
                    if steep:
                        lay(lo, j, h, full(kind))
                else:
                    if steep:
                        lay(lo, j, h, full(kind))
                        lay(hi, j, h, full(kind))
                    lay(lo, j, h + rise - 1, '%s[facing=%s]' % (kind, up))
                    lay(hi, j, h + rise - 1, '%s[facing=%s]' % (kind, down))
            for i in range(lo + 1, hi):
                if a <= i <= b:
                    for j in (p, q):
                        for hh in range(h, h + rise):
                            lay(i, j, hh, end)
            if s < over:
                for i in (a, b):
                    for j in range(p, q + 1):
                        for hh in range(h, h + rise):
                            lay(i, j, hh, end)
            s += 1
        return h

    def hip(self, x0, z0, x1, z1, y, stairs, over=1, stop=None, cap=None, end=None):
        """A roof that slopes in from all four sides. stop leaves a flat top after that many courses, laid with cap. Returns the top's height."""
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        s = 0
        while True:
            a, b, c, d = x0 - over + s, x1 + over - s, z0 - over + s, z1 + over - s
            if a > b or c > d:
                return y + s - 1
            if stop is not None and s >= stop or a == b or c == d:
                self.fill(a, y + s, c, b, y + s, d, cap or kin(stairs, 'slab') + '[type=bottom]')
                return y + s
            for x in range(a, b + 1):
                self.set(x, y + s, c, stairs + '[facing=south]').set(x, y + s, d, stairs + '[facing=north]')
            for z in range(c + 1, d):
                self.set(a, y + s, z, stairs + '[facing=east]').set(b, y + s, z, stairs + '[facing=west]')
            if s < over:
                self.ring(x0, y + s, z0, x1, y + s, z1, end or full(stairs))
            s += 1

    def dome(self, cx, y, cz, r, block, ribs=0, rib=None, eye=0, squash=1.0, band=None):
        """Half a hollow ball on a drum of the same radius. ribs of another block run up it, eye leaves a hole at the top, band is its lowest course."""
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                for j in range(int(r * squash) + 2):
                    d = math.sqrt((x - cx) ** 2 + (z - cz) ** 2 + (j / squash) ** 2)
                    flat = math.hypot(x - cx, z - cz)
                    if r - 0.75 < d <= r + 0.35 and flat >= eye:
                        a = math.atan2(z - cz, x - cx) / math.tau * ribs if ribs else 0.5
                        self.set(x, y + j, z, band if band and j == 0 else rib if ribs and abs(a - round(a)) * math.tau / ribs * flat < 0.6 else block)
        return self

    def spire(self, cx, cz, y, r, h, block, tip='lightning_rod', flare=0.0, round_=True):
        """A hollow cone, or a pyramid when round_ is false. flare spreads its foot like a bell."""
        for j in range(h):
            t = j / h
            rr = r * (1 - t) + flare * max(0, 1 - t * 4) ** 2
            if round_:
                self.disc(cx, y + j, cz, rr, block, inner=max(0.7, rr) if rr >= 1 else 0)
            else:
                k = round(rr)
                self.ring(cx - k, y + j, cz - k, cx + k, y + j, cz + k, block)
        if tip:
            self.set(cx, y + h, cz, tip)
        return self

    def vault(self, x0, z0, x1, z1, y, block, axis='x', squash=1.0, ribs=0, rib=None, ends=None):
        """A half round roof that springs from two walls at y. ends walls up both openings."""
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        a, b = (z0, z1) if axis == 'x' else (x0, x1)
        p, q = (x0, x1) if axis == 'x' else (z0, z1)
        mid, r = (a + b) / 2, (b - a) / 2
        for i in range(a, b + 1):
            for j in range(int(r * squash) + 2):
                d = math.hypot(i - mid, j / squash)
                for u in range(p, q + 1):
                    at = (u, y + j, i) if axis == 'x' else (i, y + j, u)
                    if r - 0.8 < d <= r + 0.35:
                        self.set(*at, rib if ribs and (u - p) % ribs == 0 else block)
                    elif ends and d <= r - 0.8 and u in (p, q):
                        self.set(*at, ends)
        return self

    def parapet(self, x0, z0, x1, z1, y, block, merlon=None, every=2):
        """A low wall round a flat roof with teeth on it."""
        self.ring(x0, y, z0, x1, y, z1, block)
        if merlon:
            for x in range(min(x0, x1), max(x0, x1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    if (x in (x0, x1) or z in (z0, z1)) and (x + z) % every == 0:
                        self.set(x, y + 1, z, merlon)
        return self

    def chimney(self, x, z, y0, y1, block, w=1, cap=None, smoke=True):
        """A stack from the hearth to over the roof, hollow when w is 3 or more, with a smoking fire in its mouth."""
        e = w - 1
        self.fill(x, y0, z, x + e, y1, z + e, block)
        if w > 2:
            self.air(x + 1, y0 + 1, z + 1, x + e - 1, y1, z + e - 1)
        if cap:
            for i in range(-1, w + 1):
                for j in range(-1, w + 1):
                    if i in (-1, w) or j in (-1, w):
                        d = 'east' if i == -1 else 'west' if i == w else 'south' if j == -1 else 'north'
                        self.set(x + i, y1 - 1, z + j, '%s[facing=%s,half=top]' % (cap, d))
        if smoke:
            self.set(x + e // 2, y1 + (w < 3), z + e // 2, 'campfire[lit=true,signal_fire=%s]' % str(w > 2).lower())
        return self

    # ways up

    def flight(self, x, y, z, way, n, width, stairs, under=None, rail=None, head=4):
        """n steps up along way. The first stands at x, y, z and the width goes to the right of somebody walking up. Headroom is cleared. under fills what is below, else one
        block carries each step. rail is a fence or wall along both edges. Returns the first cell past the top."""
        for i in range(n):
            for w in range(width):
                dx, dz = self.way(way, i, w)
                self.air(x + dx, y + i + 1, z + dz, x + dx, y + i + head, z + dz)
                self.set(x + dx, y + i, z + dz, '%s[facing=%s]' % (stairs, way))
                if i:
                    if under:
                        self.fill(x + dx, y, z + dz, x + dx, y + i - 1, z + dz, under)
                    else:
                        self.set(x + dx, y + i - 1, z + dz, '%s[facing=%s,half=top]' % (stairs, BACK[way]))
            if rail:
                for w in (-1, width):
                    dx, dz = self.way(way, i, w)
                    self.fill(x + dx, y + (0 if under is None else i), z + dz, x + dx, y + i, z + dz, under or full(stairs)).set(x + dx, y + i + 1, z + dz, rail)
        dx, dz = self.way(way, n, 0)
        return x + dx, y + n, z + dz

    def spiral(self, cx, cz, y0, y1, slab, post, r=2, turn=0.0):
        """A stair of half steps round a post, four blocks to a turn. The first step is at y0 and the last top is level with the floor whose blocks are at y1. Clears its own
        shaft. turn, 0 to 1, moves the foot round."""
        kind = kin(slab, 'slab')
        for y in range(y0, y1 + 4):
            self.disc(cx, y, cz, r, 'air')
        self.fill(cx, y0, cz, cx, y1 + 1, cz, post)
        for x in range(cx - r - 1, cx + r + 2):
            for z in range(cz - r - 1, cz + r + 2):
                if (x, z) == (cx, cz) or math.hypot(x - cx, z - cz) > r + 0.35:
                    continue
                a = (math.atan2(z - cz, x - cx) / math.tau + turn) % 1.0
                k = 0
                while (a + k) * 4 < y1 - y0 + 1:
                    half = int((a + k) * 8)
                    self.set(x, y0 + half // 2, z, '%s[type=%s]' % (kind, 'top' if half % 2 else 'bottom'))
                    k += 1
        return self

    def ladder(self, x, z, y0, y1, facing, back=None):
        """A ladder whose climber looks away from facing. back is laid behind it where nothing stands."""
        dx, dz = self.way(facing, -1)
        for y in range(y0, y1 + 1):
            if back:
                self.soft(x + dx, y, z + dz, back)
            self.set(x, y, z, 'ladder[facing=%s]' % facing)
        return self

    def rail(self, points, y, block):
        """A railing through corner points (x, z)."""
        for (x0, z0), (x1, z1) in zip(points, points[1:]):
            self.fill(x0, y, z0, x1, y, z1, block)
        return self

    # things in rooms. way is where the front looks

    def chair(self, x, y, z, way, stairs='spruce_stairs'):
        return self.set(x, y, z, '%s[facing=%s]' % (stairs, BACK[way]))

    def bench(self, x, y, z, way, n, stairs='spruce_stairs'):
        for i in range(n):
            dx, dz = self.way(way, 0, i)
            self.chair(x + dx, y, z + dz, way, stairs)
        return self

    def table(self, x, y, z, w, d, wood='spruce', things=(), chairs=None):
        """A table w by d with legs, some things on it, and chairs along both long sides when a kind of stairs is given."""
        for i in range(w):
            for j in range(d):
                corner = i in (0, w - 1) and j in (0, d - 1)
                self.set(x + i, y, z + j, '%s_stairs[facing=%s,half=top]' % (wood, 'west' if i == 0 else 'east') if corner and w > 1 else '%s_slab[type=top]' % wood)
        for t in things:
            at = x + self.rng.randrange(w), y + 1, z + self.rng.randrange(d)
            if t:
                self.soft(*at, t)
        if chairs:
            for i in range(w):
                self.chair(x + i, y, z - 1, 'south', chairs).chair(x + i, y, z + d, 'north', chairs)
        return self

    def bed(self, x, y, z, way, colour='white', post=None):
        """The foot at x, z and the pillow one further along way."""
        dx, dz = DIRS[way]
        self.set(x, y, z, '%s_bed[facing=%s,part=foot]' % (colour, way)).set(x + dx, y, z + dz, '%s_bed[facing=%s,part=head]' % (colour, way))
        if post:
            self.soft(x + dx * 2, y, z + dz * 2, post).soft(x + dx * 2, y + 1, z + dz * 2, post)
        return self

    def shelves(self, x, y, z, way, w, h, gaps=0.15, extra=('barrel', 'decorated_pot')):
        """A wall of books that runs to the right, with a pot, a barrel or a gap here and there."""
        for i in range(w):
            dx, dz = self.way(way, 0, i)
            for j in range(h):
                t = self.rng.random()
                block = 'air' if t < gaps * 0.5 and j == h - 1 else self.rng.choice(extra) if t < gaps else 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true]' % way if t < 0.4 else 'bookshelf'
                self.set(x + dx, y + j, z + dz, 'barrel[facing=%s]' % way if block == 'barrel' else block)
        return self

    def desk(self, x, y, z, way, w=3, wood='dark_oak', things=('candle[candles=2,lit=true]', 'flower_pot')):
        """A desk that runs to the right with its chair in front. way is where somebody sitting at it has their back."""
        for i in range(w):
            dx, dz = self.way(way, 0, i)
            self.set(x + dx, y, z + dz, '%s_stairs[facing=%s,half=top]' % (wood, BACK[way]) if i in (0, w - 1) else '%s_slab[type=top]' % wood)
            if i < len(things):
                self.set(x + dx, y + 1, z + dz, things[i])
        dx, dz = self.way(way, 1, w // 2)
        return self.chair(x + dx, y, z + dz, BACK[way], wood + '_stairs')

    def stove(self, x, y, z, way, pipe=0, kind='smoker'):
        """A stove with a pipe that goes up that many blocks."""
        self.set(x, y, z, '%s[facing=%s,lit=true]' % (kind, way))
        if pipe:
            self.fill(x, y + 1, z, x, y + pipe, z, 'polished_blackstone_wall')
        return self

    def hearth(self, x, y, z, way, block, top=None, w=3, h=3):
        """A fireplace w wide in a wall, its middle at x, z on the wall's own line, one block deep into the room."""
        half = w // 2
        for i in range(-half, half + 1):
            for d in (0, 1):
                dx, dz = self.way(way, d, i)
                self.fill(x + dx, y, z + dz, x + dx, y + h - 1, z + dz, block)
        for i in range(-half + 1, half):
            dx, dz = self.way(way, 1, i)
            self.fill(x + dx, y, z + dz, x + dx, y + h - 2, z + dz, 'air')
            self.set(x + dx, y, z + dz, 'campfire[lit=true]')
        if top:
            for i in range(-half - 1, half + 2):
                dx, dz = self.way(way, 1, i)
                self.set(x + dx, y + h, z + dz, top)
        return self

    def crates(self, x, y, z, n=6, kinds=('barrel[facing=up]', 'barrel[facing=east]', 'barrel[facing=south]', 'composter', 'spruce_planks', 'hay_block'), spread=2):
        """A heap of stores, two high where it can be."""
        for _ in range(n):
            i, j = self.rng.randint(0, spread), self.rng.randint(0, spread)
            yy = y
            while not self.empty(x + i, yy, z + j) and yy < y + 2:
                yy += 1
            if yy < y + 2 and not self.empty(x + i, yy - 1, z + j):
                self.set(x + i, yy, z + j, self.rng.choice(kinds))
        return self

    def chandelier(self, x, y, z, drop=2, r=1, chain='iron_chain[axis=y]', arm='spruce_fence', light='lantern[hanging=true]'):
        """Hangs from the ceiling whose lowest block is at y + 1."""
        self.fill(x, y - drop + 1, z, x, y, z, chain).set(x, y - drop, z, arm)
        for d, (dx, dz) in DIRS.items():
            for i in range(1, r + 1):
                self.set(x + dx * i, y - drop, z + dz * i, arm)
            self.set(x + dx * r, y - drop - 1, z + dz * r, light)
        return self

    def lamp(self, x, y, z, h=4, post='spruce_fence', arm=None, light='lantern', foot='cobblestone_wall'):
        """A lamp post. arm is a direction the light hangs out to, else it stands on top."""
        self.set(x, y, z, foot).fill(x, y + 1, z, x, y + h - 1, z, post)
        if arm:
            dx, dz = DIRS[arm]
            self.set(x + dx, y + h - 1, z + dz, post).set(x + dx, y + h - 2, z + dz, light + '[hanging=true]')
        else:
            self.set(x, y + h, z, light)
        return self

    def rug(self, x0, z0, x1, z1, y, field, edge=None, middle=None):
        """Carpets by colour name, laid on whatever is under them."""
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                rim = x in (x0, x1) or z in (z0, z1)
                centre = abs(x - (x0 + x1) / 2) < 1 and abs(z - (z0 + z1) / 2) < 1
                self.soft(x, y, z, (edge if edge and rim else middle if middle and centre else field) + '_carpet')
        return self

    # outside

    def ground(self, block, reach=None, edge=5, y=0, keep=None):
        """The yard: a floor with a ragged rim, so the world's own ground shows at the corners. reach(x, z) from 0 (middle) to 1 (rim) shapes it, a rounded box by default."""
        sx, _, sz = self.size
        waves = [(self.rng.uniform(0.15, 0.45), self.rng.uniform(0, 6.3), self.rng.uniform(0, 6.3)) for _ in range(4)]
        for x in range(sx):
            for z in range(sz):
                if reach:
                    d = (1 - reach(x, z)) * min(sx, sz) / 2
                else:
                    ex, ez = min(x, sx - 1 - x), min(z, sz - 1 - z)
                    d = min(ex, ez) if ex > edge * 2 or ez > edge * 2 else edge * 2 - math.hypot(max(0, edge * 2 - ex), max(0, edge * 2 - ez))
                d += sum(math.sin(x * f + p) * math.cos(z * f + q) for f, p, q in waves) * edge * 0.22 - edge * 0.55 + (self.rng.random() - 0.5) * 1.6
                if d > 0 and (keep is None or keep(x, z)) and self.b.grid.get((x, y, z)) is None:
                    self.set(x, y, z, block)
        return self

    def mound(self, cx, cz, r, h, block, top=None, y=1, rough=0.5):
        """A low hill people can walk up, top is its last course."""
        for x in range(int(cx - r), int(cx + r) + 1):
            for z in range(int(cz - r), int(cz + r) + 1):
                d = math.hypot(x - cx, z - cz) / r
                if d < 1:
                    n = round(h * (math.cos(d * math.pi) + 1) / 2 + (self.rng.random() - 0.5) * rough)
                    for j in range(n):
                        self.soft(x, y + j, z, top if top and j == n - 1 else block)
        return self

    def rock(self, cx, y, cz, r, block, squash=0.7):
        """A boulder sunk a little into the ground."""
        return self.ball(cx, y + r * squash * 0.4, cz, r, block, squash=squash, rough=0.35)

    def tree(self, x, y, z, h=8, log='oak_log', leaves='oak_leaves', r=3, kind='round', lean=0.0):
        """kind is round, tall (a fir), wide (an old spreading one), willow or dead. y is the first block over the ground."""
        leaf = leaves if '[' in leaves or not leaves else leaves + '[persistent=true]'
        ax, az = math.cos(self.rng.random() * 6.3) * lean * h, math.sin(self.rng.random() * 6.3) * lean * h
        at = lambda t: (x + ax * t * t, y + (h - 1) * t, z + az * t * t)  # noqa: E731
        if kind == 'tall':
            for j in range(2, h + 2):
                t = (j - 2) / h
                rr = max(0.4, r * (1 - t) * (0.72 if j % 2 else 1.0))
                self.disc(x, y + j, z, rr, leaf)
            self.set(x, y + h + 2, z, leaf)
            return self.fill(x, y, z, x, y + h - 1, z, log + '[axis=y]')
        n = 3 if kind == 'round' else 6
        ends = []
        for i in range(n):
            a = math.tau * (i + self.rng.random() * 0.6) / n
            s = at(self.rng.uniform(0.5, 0.75))
            out = r * (0.8 if kind == 'round' else 1.25)
            e = (s[0] + math.cos(a) * out, min(y + h + 1, s[1] + r * self.rng.uniform(0.3, 0.8)), s[2] + math.sin(a) * out)
            ends.append((s, e))
        if leaf and kind != 'dead':
            top = at(1.0)
            self.ball(top[0], top[1] + 1, top[2], r * 0.85, leaf, squash=0.75, rough=0.3)
            for _, e in ends:
                self.ball(*e, r * 0.65, leaf, squash=0.7, rough=0.35)
                if kind == 'willow':
                    for _ in range(5):
                        ex, ez = e[0] + self.rng.uniform(-r, r) * 0.6, e[2] + self.rng.uniform(-r, r) * 0.6
                        for j in range(int(e[1] - y) - self.rng.randint(0, 2)):
                            self.soft(ex, e[1] - j, ez, leaf)
        for s, e in ends:
            self.line(s, e, log + ('[axis=x]' if abs(e[0] - s[0]) > abs(e[2] - s[2]) else '[axis=z]'))
        for j in range(h):
            p = at(j / max(1, h - 1))
            self.set(p[0], y + j, p[2], log + '[axis=y]')
            if h > 11 and j < h // 3:
                for dx, dz in ((1, 0), (0, 1), (1, 1)):
                    self.set(p[0] + dx, y + j, p[2] + dz, log + '[axis=y]')
        return self

    def hedge(self, x0, z0, x1, z1, y, h=2, leaves='oak_leaves'):
        return self.fill(x0, y, z0, x1, y + h - 1, z1, leaves + '[persistent=true]')

    def path(self, points, width, block, y=0):
        """A worn way through points (x, z)."""
        for (x0, z0), (x1, z1) in zip(points, points[1:]):
            n = int(max(abs(x1 - x0), abs(z1 - z0)) * 2) or 1
            for i in range(n + 1):
                px, pz = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n
                self.disc(px, y, pz, max(0.5, width / 2 + (self.rng.random() - 0.6) * 0.7), block)
        return self

    def scatter(self, x0, z0, x1, z1, y, things, share, on=None):
        """Plants, pebbles and dropped things over the ground, only on whole blocks with room above. on limits it to some block names."""
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                under = self.get(x, y - 1, z)
                if self.empty(x, y, z) and under and whole(under) and (not on or under in on) and self.rng.random() < share:
                    self.set(x, y, z, things)
        return self

    def rubble(self, cx, cz, r, block, y=1, h=2):
        """Fallen stone, thick in the middle and thin at the rim."""
        for x in range(int(cx - r), int(cx + r) + 1):
            for z in range(int(cz - r), int(cz + r) + 1):
                d = math.hypot(x - cx, z - cz) / r
                if d < 1 and self.rng.random() < 1.1 - d:
                    for j in range(max(1, round(h * (1 - d) * self.rng.uniform(0.5, 1.3)))):
                        self.soft(x, y + j, z, block)
        return self

    # works and machines

    def pipe(self, points, block, r=0, joint=None, every=0):
        """A pipe through points (x, y, z) that runs along the axes. joint marks its bends and, with every, its length."""
        for a, b in zip(points, points[1:]):
            n = int(max(abs(b[i] - a[i]) for i in range(3)))
            for i in range(n + 1):
                p = [a[j] + (b[j] - a[j]) * i / max(1, n) for j in range(3)]
                axis = [j for j in range(3) if a[j] != b[j]] or [1]
                here = joint if joint and (i in (0, n) or every and i % every == 0) else block
                for u in range(-r, r + 1):
                    for v in range(-r, r + 1):
                        if r and u * u + v * v > r * r + 1:
                            continue
                        q = list(p)
                        s, t = [j for j in range(3) if j != axis[0]]
                        q[s] += u
                        q[t] += v
                        self.set(*q, here)
        return self

    def tank(self, cx, cz, y, h, r, block, band=None, every=4, lid=True, glass=None):
        """A standing tank with bands, a round lid, a hatch and, with glass, a strip that shows how full it is."""
        for j in range(h):
            self.disc(cx, y + j, cz, r + (0.6 if band and j % every == 0 else 0), band if band and j % every == 0 else block, inner=r)
        if glass:
            self.fill(cx, y + 1, round(cz + r), cx, y + h - 2, round(cz + r), glass)
        if lid:
            self.dome(cx, y + h, cz, r, block, squash=0.45).set(cx, y + h + int(r * 0.45), cz, 'iron_trapdoor[half=bottom,open=false]')
        return self

    def wheel(self, cx, cy, cz, r, axis, rim, spoke, hub=None, teeth=0, tooth=None, thick=1):
        """A wheel or gear whose axle runs along axis x, y or z."""
        def at(u, v, w):
            return (cx + w, cy + v, cz + u) if axis == 'x' else (cx + u, cy + v, cz + w) if axis == 'z' else (cx + u, cy + w, cz + v)
        for w in range(thick):
            for i in range(int(r * 9)):
                a = math.tau * i / int(r * 9)
                self.set(*at(math.cos(a) * r, math.sin(a) * r, w), rim)
            for i in range(teeth):
                a = math.tau * i / teeth
                self.set(*at(math.cos(a) * (r + 1), math.sin(a) * (r + 1), w), tooth or rim)
            for i in range(4 if r < 6 else 8):
                a = math.tau * i / (4 if r < 6 else 8) + 0.01
                for d in range(1, int(r)):
                    self.set(*at(math.cos(a) * d, math.sin(a) * d, w), spoke)
        for w in range(-1, thick + 1):
            self.set(*at(0, 0, w), hub or rim)
        return self

    def console(self, x, y, z, way, w=3, body='polished_deepslate', face='deepslate_tile_stairs', screens=('redstone_lamp[lit=true]', 'black_stained_glass', 'sea_lantern', 'observer')):
        """A control desk that runs to the right: a slope with switches in front and screens behind. way is where somebody at it stands."""
        for i in range(w):
            dx, dz = self.way(way, 0, i)
            self.set(x + dx, y, z + dz, '%s[facing=%s]' % (face, BACK[way]))
            bx, bz = self.way(way, -1, i)
            self.set(x + bx, y, z + bz, body).set(x + bx, y + 1, z + bz, self.rng.choice(screens)).set(x + bx, y + 2, z + bz, '%s[facing=%s]' % (face, BACK[way]))
            self.set(x + bx, y + 3, z + bz, self.rng.choice(['air', 'air', 'end_rod[facing=up]', 'daylight_detector']))
        return self

    def truss(self, a, b, block, h=3, brace=None, every=3):
        """A lattice girder between two points on one level, h high, along x or z."""
        n = int(max(abs(b[0] - a[0]), abs(b[2] - a[2])))
        for i in range(n + 1):
            x, z = a[0] + (b[0] - a[0]) * i / n, a[2] + (b[2] - a[2]) * i / n
            self.set(x, a[1], z, block).set(x, a[1] + h, z, block)
            if i % every == 0:
                self.fill(round(x), a[1] + 1, round(z), round(x), a[1] + h - 1, round(z), brace or block)
            else:
                t = (i % every) / every
                self.set(x, a[1] + round(h * (t if (i // every) % 2 else 1 - t)), z, brace or block)
        return self

    def mast(self, x, z, y, h, block='iron_bars', leg='iron_block', w=3, rings=5, light='redstone_lamp[lit=true]'):
        """A lattice mast w wide at the foot that thins to a rod."""
        for j in range(h):
            k = max(0, round((w - 1) / 2 * (1 - j / h)))
            for dx in (-k, k):
                for dz in (-k, k):
                    self.set(x + dx, y + j, z + dz, leg)
            if k and j % rings == 0:
                self.ring(x - k, y + j, z - k, x + k, y + j, z + k, leg)
            elif k and j % 2:
                self.set(x, y + j, z - k, block).set(x, y + j, z + k, block).set(x - k, y + j, z, block).set(x + k, y + j, z, block)
        return self.set(x, y + h, z, light).set(x, y + h + 1, z, 'lightning_rod')

    def cable(self, a, b, sag=2, block='polished_blackstone_wall'):
        """A wire that hangs between two points."""
        n = int(max(abs(b[0] - a[0]), abs(b[2] - a[2]), 1)) * 2
        for i in range(n + 1):
            t = i / n
            self.set(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - math.sin(t * math.pi) * sag, a[2] + (b[2] - a[2]) * t, block)
        return self

    # years

    def age(self, turns, low=None):
        """turns maps a block to (what it wears into, its share). With low the share falls to nothing by that height, for damp and moss."""
        for at, role in sorted(self.b.grid.items()):
            name = self.b.palette[role].split('[')[0].split(':')[1]
            if name in turns:
                to, share = turns[name]
                if self.rng.random() < share * (1 if low is None else max(0.0, 1 - at[1] / low)):
                    self.set(*at, to)
        return self

    def breach(self, cx, cy, cz, r, rubble=None):
        """A hole knocked through whatever is there with a ragged rim. rubble falls under it."""
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for y in range(max(1, int(cy - r) - 1), int(cy + r) + 2):
                for z in range(int(cz - r) - 1, int(cz + r) + 2):
                    if math.dist((x, y, z), (cx, cy, cz)) + (self.rng.random() - 0.5) * r * 0.5 < r and not self.empty(x, y, z):
                        self.set(x, y, z, 'air')
        return self.rubble(cx, cz, r * 1.2, rubble) if rubble else self

    def hang(self, share, block, under=None, n=3, seed=0):
        """Strings of something under ceilings and eaves: vines, roots, chains."""
        r = random.Random('%s%s%d' % (self.b.name, block, seed))
        for (x, y, z), role in sorted(self.b.grid.items()):
            if role != 'air' and y > 4 and self.b.grid.get((x, y - 1, z)) == 'air' and (not under or self.get(x, y, z) in under) and whole(self.get(x, y, z)) and r.random() < share:
                for j in range(1, r.randint(1, n) + 1):
                    if self.empty(x, y - j, z):
                        self.set(x, y - j, z, block)
        return self

    # passed on to the Build

    def loot(self, x, y, z, facing='south', table=None, kind='chest'):
        self.b.loot(x, y, z, facing, table, kind)
        return self

    def note(self, x, y, z, title, *pages, facing='south'):
        self.b.note(x, y, z, title, *pages, facing=facing)
        return self

    def stand(self, x, y, z, yaw=0, look='plate'):
        self.b.stand(x, y, z, yaw, look)
        return self

    def zone(self, name, *box):
        self.b.zone(name, *box)
        return self

    def lair(self, boss, tunnel):
        self.b.lair(boss, tunnel)
        return self

    def done(self):
        """Prints what is wrong with it."""
        for line in check(self.b.spec()):
            print('  %s: %s' % (self.b.name, line))
        return self.b


# shapes, for drawing and for walking

THIN = ('_carpet', 'rail', '_pressure_plate', '_button', 'lever', 'tripwire_hook', 'leaf_litter', 'pink_petals', 'lily_pad', 'moss_carpet', 'redstone_wire', 'snow')
PLANT = ('allium', 'azure_bluet', 'blue_orchid', 'cornflower', 'dandelion', 'dead_bush', 'fern', 'grass', 'hanging_roots', 'lily_of_the_valley', 'poppy', '_tulip', 'oxeye_daisy', 'rose_bush', 'lilac', 'peony',
         'sunflower', 'sugar_cane', 'sweet_berry_bush', 'wheat', 'carrots', 'potatoes', 'beetroots', 'cobweb', 'cave_vines', 'vine', '_sapling', 'torch', 'candle', '_fan', 'cluster', 'seagrass', 'kelp', 'mangrove_propagule',
         '_mushroom', 'spore_blossom', '_roots', '_sign', '_banner', 'fire', 'bush', 'flower', 'dry_grass', 'eyeblossom', '_bud', 'nether_sprouts', 'glow_lichen', 'bubble_column')
SOLID_GRASS = ('grass_block', 'mangrove_roots', 'muddy_mangrove_roots', 'campfire', 'soul_campfire', 'chorus_flower', 'flower_pot')


def plant(name):
    return name not in SOLID_GRASS and not name.startswith('potted_') and name not in ('bush_block',) and any(name.endswith(p) or name == p.strip('_') for p in PLANT)


def whole(name):
    """Whether a block fills its cell."""
    return bool(name) and not plant(name) and not any(name.endswith(t) or name == t for t in THIN) and not any(name.endswith(e) for e in (
        '_stairs', '_slab', '_fence', '_fence_gate', '_wall', '_pane', '_bars', '_chain', '_door', '_trapdoor', '_bed', 'lantern', 'end_rod', 'lightning_rod', 'ladder', 'flower_pot', '_head', '_skull', 'chain', 'bell',
        'grindstone', 'water', 'lava', 'campfire', 'cauldron', 'hopper', 'sea_pickle', 'anvil', 'lectern', 'scaffolding', 'structure_void')) and not name.startswith('potted_') or name in ('sea_lantern', 'jack_o_lantern')


def _states(block):
    name, _, rest = block.partition('[')
    return name, dict(p.split('=') for p in rest.rstrip(']').split(',') if '=' in p)


def _turn(box, facing):
    """A box drawn for facing north, turned to another facing."""
    x0, y0, z0, x1, y1, z1 = box
    for _ in range(('north', 'east', 'south', 'west').index(facing)):
        x0, z0, x1, z1 = 16 - z1, x0, 16 - z0, x1
    return x0, y0, z0, x1, y1, z1


def boxes(block, near=0):
    """The boxes of a block in sixteenths. near is a bit for each side something joins: north 1, east 2, south 4, west 8."""
    name, st = _states(block)
    name = name.split(':')[1]
    f = st.get('facing', 'north')
    if name.endswith('_slab'):
        t = st.get('type', 'bottom')
        return [(0, 8 if t == 'top' else 0, 0, 16, 8 if t == 'bottom' else 16, 16)]
    if name.endswith('_stairs'):
        top = st.get('half') == 'top'
        return [(0, 8 if top else 0, 0, 16, 16 if top else 8, 16), _turn((0, 0 if top else 8, 0, 16, 8 if top else 16, 8), f)]
    if name.endswith(('_fence', '_pane', '_bars', '_fence_gate')) or name.endswith('_wall') and not name.endswith('sign'):
        a, b = (6, 10) if 'fence' in name else (7, 9) if not name.endswith('_wall') else (4, 12)
        out = [(a, 0, a, b, 16, b)]
        h = (6, 15) if 'fence' in name else (0, 16) if not name.endswith('_wall') else (0, 14)
        for i, d in enumerate(('north', 'east', 'south', 'west')):
            if near >> i & 1:
                out.append(_turn((a + 1 if b - a > 2 else a, h[0], 0, b - 1 if b - a > 2 else b, h[1], a), d))
        return out
    if name.endswith('_trapdoor'):
        if st.get('open') == 'true':
            return [_turn((0, 0, 13, 16, 16, 16), f)]
        return [(0, 13, 0, 16, 16, 16) if st.get('half') == 'top' else (0, 0, 0, 16, 3, 16)]
    if name.endswith('_door'):
        side = f if st.get('open') != 'true' else (RIGHT if st.get('hinge') == 'left' else LEFT)[f]
        return [_turn((0, 0, 13, 16, 16, 16), side)]
    if name == 'ladder':
        return [_turn((0, 0, 14, 16, 16, 16), f)]
    if any(name.endswith(t) or name == t for t in THIN):
        return [(0, 0, 0, 16, 1, 16)] if 'button' not in name and name not in ('lever', 'tripwire_hook') else [(5, 0, 5, 11, 2, 11)]
    if name.endswith('_bed'):
        return [(0, 3, 0, 16, 9, 16)]
    if name in ('lantern', 'soul_lantern') or name.endswith('copper_lantern'):
        return [(5, 1, 5, 11, 8, 11), (7, 8, 7, 9, 16 if st.get('hanging') == 'true' else 10, 9)]
    if name.endswith(('chain', 'end_rod', 'lightning_rod')):
        ax = st.get('axis') or {'up': 'y', 'down': 'y', 'north': 'z', 'south': 'z', 'east': 'x', 'west': 'x'}.get(st.get('facing', 'up'), 'y')
        return [{'y': (7, 0, 7, 9, 16, 9), 'x': (0, 7, 7, 16, 9, 9), 'z': (7, 7, 0, 9, 9, 16)}[ax]]
    if name.endswith('candle'):
        return [(6, 0, 6, 10, 6, 10)]
    if name == 'flower_pot' or name.startswith('potted_'):
        return [(5, 0, 5, 11, 6, 11)] + ([(4, 6, 4, 12, 14, 12)] if name != 'flower_pot' else [])
    if name.endswith('campfire'):
        return [(0, 0, 0, 16, 5, 16), (4, 5, 4, 12, 13, 12)]
    if name in ('chest', 'barrel', 'trapped_chest', 'decorated_pot'):
        return [(1, 0, 1, 15, 14 if 'chest' in name else 16, 15)]
    if name == 'bell':
        return [(5, 4, 5, 11, 12, 11)]
    if plant(name):
        return [(3, 0, 3, 13, 12, 13)]
    if name in ('dirt_path', 'farmland', 'water', 'lava'):
        return [(0, 0, 0, 16, 15, 16)]
    return [(0, 0, 0, 16, 16, 16)]


def grid_of(spec):
    grid, palette = {}, spec['palette']
    for op in spec['ops']:
        x0, y0, z0, x1, y1, z1 = op['pos'] * 2 if op['op'] == 'set' else op['box']
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    grid[(x, y, z)] = palette.get(op['block'], op['block'])
    for l in spec.get('loot', []):
        grid[tuple(l['pos'])] = 'minecraft:%s[facing=%s]' % (l['kind'], l['facing'])
    for n in spec.get('notes', []):
        grid[tuple(n['pos'])] = 'minecraft:lectern[facing=%s]' % n['facing']
    return {p: b for p, b in grid.items() if b not in ('air', 'minecraft:air')}


def check(spec):
    """What is wrong with a place, as lines of text."""
    grid = grid_of(spec)
    names = {p: b.split('[')[0].split(':')[1] for p, b in grid.items()}
    sx, sy, sz = spec['size']
    out = []
    # What hangs in the air: flood from the ground course through touching blocks, corners too.
    seen, todo = set(), [p for p in grid if p[1] <= 0]
    seen.update(todo)
    while todo:
        x, y, z = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    q = (x + dx, y + dy, z + dz)
                    if q in grid and q not in seen:
                        seen.add(q)
                        todo.append(q)
    loose = [p for p in grid if p not in seen]
    if loose:
        out.append('%d blocks hang in the air, the first at %s %s' % (len(loose), min(loose), names[min(loose)]))
    # What needs something under or over it.
    bad = []
    for (x, y, z), n in names.items():
        below, above = names.get((x, y - 1, z)), names.get((x, y + 1, z))
        if n in ('lantern', 'soul_lantern'):
            ok = bool(above) if 'hanging=true' in grid[(x, y, z)] else bool(below)
        elif n.endswith('_carpet') or n.endswith('_pressure_plate') or plant(n) and n not in ('cave_vines', 'cave_vines_plant', 'hanging_roots', 'vine', 'cobweb', 'spore_blossom', 'glow_lichen', 'fire') and not n.endswith(('_sign', '_banner', '_wall_torch', 'wall_torch', 'cluster', '_fan', '_bud')):
            ok = bool(below) or y == 0
        else:
            continue
        if not ok:
            bad.append(((x, y, z), n))
    if bad:
        out.append('%d things stand on nothing, the first %s at %s' % (len(bad), bad[0][1], bad[0][0]))
    # Where a player can walk from outside: step up one, half steps, ladders, drops of three.
    def height(p):
        b = grid.get(p)
        if b is None:
            return 0
        n = names[p]
        if plant(n) or any(n.endswith(t) or n == t for t in THIN) or n.endswith(('_door', '_fence_gate')) or n == 'ladder' or n.endswith('_trapdoor') and 'open=true' in b or n in ('water',):
            return 0
        if n.endswith(('_fence', '_wall')) and not n.endswith('sign'):
            return 24
        return max(q[4] for q in boxes(b))
    def climbable(p):
        return names.get(p) in ('ladder', 'scaffolding', 'vine')
    def free(x, y, z):
        return height((x, y, z)) == 0
    stands = {}
    def spot(x, y, z):
        """Feet at y. Their height in sixteenths over the cell's foot, or None."""
        key = (x, y, z)
        if key in stands:
            return stands[key]
        got = None
        h = height(key)
        if h in (0,) and free(x, y + 1, z):
            below = height((x, y - 1, z))
            if below == 16 or y <= 1 and y == 1 and (x, 0, z) not in grid or climbable(key) or names.get(key) == 'water':
                got = 0
        elif 0 < h <= 9 and free(x, y + 1, z) and height((x, y + 2, z)) in (0, 16) and (free(x, y + 2, z) or 'type=top' in grid.get((x, y + 2, z), '')):
            got = h
        elif 9 < h < 16 and free(x, y + 1, z) and free(x, y + 2, z):
            got = h
        elif h == 16 and names[key].endswith('_stairs') and free(x, y + 1, z) and free(x, y + 2, z):
            got = 8
        stands[key] = got
        return got
    start = [(x, 1, z) for x in range(sx) for z in range(sz) if (x in (0, sx - 1) or z in (0, sz - 1)) and spot(x, 1, z) is not None]
    reach, todo = set(start), list(start)
    while todo:
        x, y, z = todo.pop()
        steps = [(x, y + 1, z), (x, y - 1, z)] if climbable((x, y, z)) or climbable((x, y - 1, z)) or climbable((x, y + 1, z)) else []
        for dx, dz in DIRS.values():
            a, c = x + dx, z + dz
            if not (0 <= a < sx and 0 <= c < sz):
                continue
            for dy in (1, 0, -1, -2, -3):
                if dy == 1 and not free(x, y + 2, z):
                    continue
                if dy < 0 and not all(free(a, y + j, c) for j in range(dy + 1, 2)):
                    break
                q = (a, y + dy, c)
                if spot(*q) is not None and not (dy == 1 and height((a, y + 1, c)) + 16 > 20 + (spot(x, y, z) or 0) + 0 and height((a, y + 1, c)) > 4):
                    steps.append(q)
                    if dy <= 0:
                        break
        for q in steps:
            if q not in reach and (spot(*q) is not None or climbable(q)):
                reach.add(q)
                todo.append(q)
    for kind, what in (('loot', 'a chest'), ('notes', 'a note')):
        for l in spec.get(kind, []):
            x, y, z = l['pos']
            if not any((x + dx, y + dy, z + dz) in reach for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (-1, 0, 1)):
                out.append('%s at %s cannot be walked to' % (what, (x, y, z)))
    for name, zone in spec.get('zones', {}).items():
        x0, y0, z0, x1, y1, z1 = zone['box']
        if not any(x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1 and z0 - 1 <= z <= z1 + 1 for x, y, z in reach):
            out.append('zone %s cannot be walked to' % name)
    inside = [p for p in reach if any((p[0], p[1] + j, p[2]) in grid for j in range(3, 14))]
    levels = {}
    for x, y, z in reach:
        levels[y] = levels.get(y, 0) + 1
    out.append('%dx%dx%d, %d blocks, %d cells to walk on, %d of them under a roof, levels %s' % (
        sx, sy, sz, len(grid), len(reach), len(inside), ' '.join('%d:%d' % (y, n) for y, n in sorted(levels.items()) if n > 11)))
    # Big flat faces: a run of one block 9 by 7 or more with nothing in front of it.
    for (dx, dz), side in (((0, -1), 'north'), ((0, 1), 'south'), ((-1, 0), 'west'), ((1, 0), 'east')):
        face = {(z if dx else x, y, x if dx else z) for (x, y, z), n in names.items() if y > 0 and whole(n) and (x + dx, y, z + dz) not in grid and (x + dx * 2, y, z + dz * 2) not in grid}
        worst = 0
        for u, y, w in face:
            if (u - 1, y, w) in face or (u, y - 1, w) in face:
                continue
            a = 0
            while all((u + a, y + j, w) in face for j in range(7)):
                a += 1
            worst = max(worst, a)
        if worst >= 9:
            out.append('a flat wall %d wide and 7 high looks %s' % (worst, side))
    return out


# pictures

_faces, _sprites = {}, {}


def _texture(block):
    """top, side and whether a block is a plant, as 16 by 16 pictures."""
    import copykit
    name = block.split('[')[0]
    if name in _faces:
        return _faces[name]
    space, short = name.split(':')
    got = None
    if space == 'minecraft':
        zipf = copykit.jar()
        try:
            state = json.loads(zipf.read('assets/minecraft/blockstates/%s.json' % short))
            first = next(iter(state['variants'].values())) if 'variants' in state else state['multipart'][0]['apply']
            model = (first[0] if isinstance(first, list) else first)['model'].split(':')[-1]
            tex = {}
            while model and not model.startswith('builtin'):
                m = json.loads(zipf.read('assets/minecraft/models/%s.json' % model))
                tex = {**{k: v['sprite'] if isinstance(v, dict) else v for k, v in m.get('textures', {}).items()}, **tex}
                model = (m.get('parent') or '').split(':')[-1]
            def find(*keys):
                for k in keys:
                    v = tex.get(k)
                    while v and v.startswith('#'):
                        v = tex.get(v[1:])
                    if v:
                        return Image.open(__import__('io').BytesIO(zipf.read('assets/minecraft/textures/%s.png' % v.split(':')[-1]))).convert('RGBA').crop((0, 0, 16, 16))
            got = find('top', 'end', 'all', 'texture', 'up', 'platform', 'cross', 'particle', 'plant'), find('side', 'front', 'all', 'wall', 'texture', 'pane', 'cross', 'crop', 'south', 'particle', 'plant')
        except (KeyError, StopIteration):
            got = None
    else:
        path = os.path.join(copykit.ASSETS, 'textures', 'block', short + '.png')
        if os.path.exists(path):
            im = Image.open(path).convert('RGBA').crop((0, 0, 16, 16))
            top = path.replace('.png', '_top.png')
            got = Image.open(top).convert('RGBA').crop((0, 0, 16, 16)) if os.path.exists(top) else im, im
    if not got or not got[0] or not got[1]:
        colour = {'water': (60, 110, 220, 170), 'lava': (230, 110, 20, 255)}.get(short) or (tuple(int(short.split('_')[0] == c) * 160 + 60 for c in ('red', 'green', 'blue')) + (255,))
        im = Image.new('RGBA', (16, 16), colour)
        got = im, im
    tint = (122, 176, 84) if short in ('grass_block', 'short_grass', 'fern', 'tall_grass', 'large_fern', 'sugar_cane') else (92, 140, 60) if short.endswith('_leaves') and not short.startswith(('azalea', 'flowering', 'cherry', 'pale', 'orange', 'red')) or short == 'vine' else None
    if tint:
        def dye(im):
            r, g, b, a = im.split()
            grey = Image.merge('RGB', (r, g, b)).convert('L')
            return Image.merge('RGBA', tuple(grey.point(lambda v, t=t: min(255, v * t // 150)) for t in tint) + (a,))
        got = (dye(got[0]), got[1] if short == 'grass_block' else dye(got[1]))
    _faces[name] = got
    return got


def _sprite(block, near, s):
    """One block seen from the south east and above. s is half its width."""
    key = block, near, s
    if key in _sprites:
        return _sprites[key]
    top, side = _texture(block)
    tp, sp = top.load(), side.load()
    im = Image.new('RGBA', (2 * s, 2 * s), (0, 0, 0, 0))
    px = im.load()
    flower = plant(block.split('[')[0].split(':')[1])
    for v in range(2 * s):
        for u in range(2 * s):
            # A ray through the pixel. Screen: across = x - z, down = (x + z) / 2 - y, all in sixteenths. It comes from the +x +y +z corner.
            across, down = (u + 0.5 - s) * 16 / s, (v + 0.5) * 16 / s - 16
            if flower:
                fx, fy = int((u + 0.5) * 8 / s), int((v + 0.5 - s * 0.5) * 8 / s)
                if 0 <= fy < 16 and sp[fx, fy][3] > 100:
                    px[u, v] = sp[fx, fy]
                continue
            best, colour = -1e9, None
            for x0, y0, z0, x1, y1, z1 in _parts(block, near):
                # top face: y = y1, x + z = 2 * (down + y1), x - z = across
                total = 2 * (down + y1)
                x, z = (total + across) / 2, (total - across) / 2
                if x0 <= x < x1 and z0 <= z < z1 and x + z + y1 > best:
                    c = tp[min(15, max(0, int(x))), min(15, max(0, int(z)))]
                    if c[3] > 60:
                        best, colour = x + z + y1, (c, 1.08)
                # the face that looks east: x = x1
                z = x1 - across
                y = (x1 + z) / 2 - down
                if z0 <= z < z1 and y0 <= y < y1 and x1 + z + y > best:
                    c = sp[min(15, max(0, 15 - int(z))), min(15, max(0, 15 - int(y)))]
                    if c[3] > 60:
                        best, colour = x1 + z + y, (c, 0.66)
                # the face that looks south: z = z1
                x = z1 + across
                y = (x + z1) / 2 - down
                if x0 <= x < x1 and y0 <= y < y1 and x + z1 + y > best:
                    c = sp[min(15, max(0, int(x))), min(15, max(0, 15 - int(y)))]
                    if c[3] > 60:
                        best, colour = x + z1 + y, (c, 0.86)
            if colour:
                c, light = colour
                px[u, v] = tuple(min(255, int(q * light)) for q in c[:3]) + (c[3],)
    _sprites[key] = im
    return im


_part = {}


def _parts(block, near):
    if (block, near) not in _part:
        _part[(block, near)] = boxes(block, near)
    return _part[(block, near)]


TURN = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}


def _turned(grid, sx, sz):
    """The grid a quarter turn round, states and all."""
    names = {}
    def spin(b):
        if b not in names:
            q = re.sub(r'facing=(north|east|south|west)', lambda m: 'facing=' + TURN[m.group(1)], b)
            names[b] = re.sub(r'axis=([xz])', lambda m: 'axis=' + ('z' if m.group(1) == 'x' else 'x'), q)
        return names[b]
    return {(sz - 1 - z, y, x): spin(b) for (x, y, z), b in grid.items()}, sz, sx


def view(grid, size, s=5):
    """The place seen from its south east corner."""
    sx, sy, sz = size
    im = Image.new('RGBA', ((sx + sz) * s + 8, (sx + sz) * s // 2 + sy * s + s + 8), (150, 178, 205, 255))
    def opaque(p):
        b = grid.get(p)
        return b is not None and whole(b.split('[')[0].split(':')[1]) and 'glass' not in b and 'leaves' not in b and 'ice' not in b
    for (x, y, z) in sorted(grid, key=lambda p: (p[0] + p[2] + p[1], p[1])):
        if opaque((x + 1, y, z)) and opaque((x, y + 1, z)) and opaque((x, y, z + 1)):
            continue
        b = grid[(x, y, z)]
        near = 0
        if b.split('[')[0].endswith(('_fence', '_pane', '_bars', '_wall', '_fence_gate')):
            for i, d in enumerate(('north', 'east', 'south', 'west')):
                dx, dz = DIRS[d]
                o = grid.get((x + dx, y, z + dz))
                if o and (opaque((x + dx, y, z + dz)) or o.split('[')[0].rsplit('_', 1)[-1] == b.split('[')[0].rsplit('_', 1)[-1]):
                    near |= 1 << i
        sp = _sprite(b, near, s)
        im.alpha_composite(sp, ((x - z) * s + (sz - 1) * s + 4, (x + z) * s // 2 + (sy - 1 - y) * s + 4))
    return im.convert('RGB')


def sheet(spec, cut=None, s=None):
    """Two corners, the plan with the roof off, and a cut through the middle."""
    grid = grid_of(spec)
    sx, sy, sz = spec['size']
    s = s or max(3, min(8, 900 // (sx + sz)))
    one = view(grid, (sx, sy, sz), s)
    g, a, c = _turned(*_turned(grid, sx, sz))
    two = view(g, (a, sy, c), s)
    cut = cut or next((y for y in range(4, sy) if sum(1 for p in grid if p[1] == y) > sum(1 for p in grid if p[1] == 0) * 0.35), min(6, sy - 1))
    low = {p: b for p, b in grid.items() if p[1] < cut}
    plan = view(low, (sx, cut, sz), s)
    half = {p: b for p, b in grid.items() if p[2] <= sz // 2}
    section = view(half, (sx, sy, sz // 2 + 1), s)
    w = max(one.width, plan.width) + 10 + max(two.width, section.width)
    h = max(one.height, two.height) + 10 + max(plan.height, section.height)
    im = Image.new('RGB', (w, h), (30, 32, 38))
    left = max(one.width, plan.width) + 10
    lower = max(one.height, two.height) + 10
    im.paste(one, (0, 0))
    im.paste(two, (left, 0))
    im.paste(plan, (0, lower))
    im.paste(section, (left, lower))
    if im.width > 1900:
        im = im.resize((1900, im.height * 1900 // im.width), Image.LANCZOS)
    return im


def main():
    path, out = sys.argv[1], sys.argv[2]
    spec = json.load(open(path, encoding='utf-8'))
    for line in check(spec):
        print(line)
    sheet(spec, int(sys.argv[3]) if len(sys.argv) > 3 else None).save(out)


if __name__ == '__main__':
    main()
