"""The giant's workbench: solids given by a rule and turned any way, light for the rooms inside them and a last look over everything that has to hang or stand
on something. Used by the places of The Morning, Welcome To, Low Tide, Margin, Pane and Windowsill, where one thing out of a drawer is as large as a house."""

import math
import random

import numpy as np

import craft
from craft import BACK, DIRS, LEFT, RIGHT, Craft, whole  # noqa: F401
from places_forms import festoon, letters, pixels, sheet, winding  # noqa: F401
from places_local import Local, helix  # noqa: F401
from places_sculpt import big_chain, carve, cells, dish, hung, layers, lerp, pipe, ribbon, smooth, spill  # noqa: F401

craft.FULL.update({'smooth_quartz': 'smooth_quartz', 'cut_copper': 'cut_copper', 'waxed_cut_copper': 'waxed_cut_copper', 'waxed_oxidized_cut_copper': 'waxed_oxidized_cut_copper'})
TAU = math.tau
SIX = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
LIGHT = {'lantern': 15, 'soul_lantern': 10, 'sea_lantern': 15, 'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15, 'glowstone': 15, 'shroomlight': 15, 'campfire': 15,
         'soul_campfire': 10, 'end_rod': 14, 'torch': 14, 'wall_torch': 14, 'soul_torch': 10, 'jack_o_lantern': 15, 'beacon': 15, 'conduit': 15, 'crying_obsidian': 10, 'magma_block': 3}
SHEER = ('glass', 'pane', 'bars', 'chain', 'fence', 'door', 'sign', 'lantern', 'ladder', 'carpet', 'rod', 'candle', 'banner', 'rail', 'button', 'plate', 'lectern', 'pot', 'bell', 'cobweb', 'scaffolding', 'head',
         'lever', 'leaves', 'water', 'light', 'cauldron', 'chest', 'campfire', 'bed', 'cake', 'hook', 'cluster', 'bud', 'sensor', 'anvil', 'hopper', 'grindstone', 'stonecutter', 'azalea', 'snow')
SHUT = ('snow_block', 'powder_snow', 'bedrock')
FALLS = ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel', 'anvil', 'chipped_anvil', 'damaged_anvil')


def sheer(name):
    """Whether light goes through a block by its name. Light blue and light grey are colours and no lamps."""
    return name not in SHUT and any(w in name.replace('light_gray_', '').replace('light_blue_', '') for w in SHEER)


# rules for solids. Each gives how far a place is outside it, so 0 and less is in

def turned(o, yaw=0.0, pitch=0.0, roll=0.0):
    """The way from the world into the frame of a thing that stands at o. yaw turns it about its own height, then pitch tips its top towards +z and roll its top towards +x, all in degrees."""
    a, b, c = (math.radians(v) for v in (yaw, pitch, roll))
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)

    def into(x, y, z):
        x, y, z = x - o[0], y - o[1], z - o[2]
        x, y = x * cc - y * sc, x * sc + y * cc
        z, y = z * cb - y * sb, z * sb + y * cb
        return x * ca + z * sa, y, -x * sa + z * ca
    return into


def outof(o, yaw=0.0, pitch=0.0, roll=0.0):
    """The way back: from the frame of a thing into the world."""
    a, b, c = (math.radians(v) for v in (yaw, pitch, roll))
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)

    def out(u, v, w):
        x, y, z = u * ca - w * sa, v, u * sa + w * ca
        z, y = z * cb + y * sb, -z * sb + y * cb
        x, y = x * cc + y * sc, -x * sc + y * cc
        return x + o[0], y + o[1], z + o[2]
    return out


def brick(p, a, b, c, r=0.0):
    """A box of half sizes a, b, c round the middle with its edges rounded off by r."""
    q = [abs(v) - h + r for v, h in zip(p, (a, b, c))]
    return math.sqrt(sum(max(0.0, v) ** 2 for v in q)) + min(max(q), 0.0) - r


def rod(p, a, b, r, r2=None):
    """A round bar from a to b with round ends. r2 is its radius at b."""
    d = [b[i] - a[i] for i in range(3)]
    n = sum(v * v for v in d) or 1e-9
    t = max(0.0, min(1.0, sum((p[i] - a[i]) * d[i] for i in range(3)) / n))
    return math.sqrt(sum((p[i] - a[i] - d[i] * t) ** 2 for i in range(3))) - (r if r2 is None else r + (r2 - r) * t)


def spun(p, table):
    """A thing turned on a lathe: table gives (height, radius) from the foot up. The axis is the thing's own height."""
    if p[1] < table[0][0] or p[1] > table[-1][0]:
        return max(table[0][0] - p[1], p[1] - table[-1][0]) + 0.01
    return math.hypot(p[0], p[2]) - lerp(table, p[1])


def inside(points, u, v):
    """Whether a place lies inside a flat outline."""
    odd, j = False, len(points) - 1
    for i in range(len(points)):
        (x0, y0), (x1, y1) = points[i], points[j]
        if (y0 > v) != (y1 > v) and u < (x1 - x0) * (v - y0) / (y1 - y0) + x0:
            odd = not odd
        j = i
    return odd


def rounded(points, n=6):
    """A closed outline through some marks that bends softly."""
    out, m = [], len(points)
    for i in range(m):
        p0, p1, p2, p3 = (points[(i + j) % m] for j in (-1, 0, 1, 2))
        for q in range(n):
            t = q / n
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    return out


# a stair for whatever stands crooked

def twine(k, axis, r0, r1, y0, y1, per, a0, slab, under=None, clear=3):
    """A stair of half steps round something that leans: axis(y) is its middle at a height. per is how far one turn climbs and a0 where the foot is, in radians. Returns the angle at a height."""
    def angle(h):
        return a0 + (h - y0) / per * TAU
    steps = {}
    for n in range(int((y1 - y0) * 2) + 1):
        h = y0 + n / 2
        cx, cz = axis(h)
        for x in range(math.floor(cx - r1) - 1, math.ceil(cx + r1) + 2):
            for z in range(math.floor(cz - r1) - 1, math.ceil(cz + r1) + 2):
                d = math.hypot(x - cx, z - cz)
                if r0 <= d <= r1 + 0.35 and (math.atan2(z - cz, x - cx) - angle(h)) % TAU < TAU / (2 * per) * 1.35:
                    steps[(x, z, n)] = d
    for x, z, n in steps:
        y = math.floor(y0 + n / 2)
        k.air(x, y + 1, z, x, y + clear + (n % 2), z)
    for (x, z, n), d in sorted(steps.items(), key=lambda s: s[0][2]):
        y = math.floor(y0 + n / 2)
        k.set(x, y, z, '%s[type=%s]' % (slab, 'top' if n % 2 else 'bottom'))
        if under and k.empty(x, y - 1, z) and d > r1 - 1.6:
            k.set(x, y - 1, z, under)
    return angle


# the workbench

class Giant(Craft):
    """The mason's kit with solids and with light. sunk is how many courses of it lie under the world's ground, for a place whose class digs it in."""
    sunk = 0

    def buried(self):
        """Every cell of the box that is the world's own ground: under the lowest thing drawn in its column and no higher than the ground."""
        out = []
        for x in range(self.size[0]):
            for z in range(self.size[2]):
                for y in range(self.sunk + 1):
                    if self.b.grid.get((x, y, z)) is not None:
                        break
                    out.append((x, y, z))
        return out

    def solid(self, box, rule, skins, fill='air', keep=None):
        """Lays down everything within a box for which rule(x, y, z) is 0 or less. skins are its outer courses from outside in, fill what is inside. Returns the cells."""
        body = cells(box, lambda x, y, z: rule(x, y, z) <= 0)
        carve(self, body, skins if isinstance(skins, (list, tuple)) else [skins], fill, keep)
        return body

    def lump(self, box, rule, block, soft=False):
        """The same all of one stuff, and block may be a rule of the place."""
        for p in sorted(cells(box, lambda x, y, z: rule(x, y, z) <= 0)):
            what = block(*p) if callable(block) else block
            if what is not None:
                (self.soft if soft else self.set)(*p, what)
        return self

    def hollow(self, box, rule, block='air'):
        """Takes a solid away again. block may be a rule of the place, None leaves a cell."""
        return self.lump(box, rule, block)

    def flat(self, points, y0, y1, block):
        """A plate with an outline of (x, z) points."""
        xs, zs = [p[0] for p in points], [p[1] for p in points]
        for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
            for z in range(math.floor(min(zs)), math.ceil(max(zs)) + 1):
                if inside(points, x + 1e-4, z + 1e-4):
                    for y in range(y0, y1 + 1):
                        what = block(x, y, z) if callable(block) else block
                        if what is not None:
                            self.set(x, y, z, what)
        return self

    def flight(self, *a, **how):
        super().flight(*a, **how)
        return self

    def under(self, block, reach=1):
        """Ground under whatever stands at y 1 with nothing below it."""
        for (x, y, z), role in sorted(self.b.grid.items()):
            if y == 1 and role != 'air' and self.b.grid.get((x, 0, z)) in (None, 'air'):
                self.set(x, 0, z, block)
        return self

    def frame(self, x0, y0, z0, x1, y1, z1, block):
        """The four edges of an upright flat rectangle."""
        self.fill(x0, y0, z0, x1, y0, z1, block).fill(x0, y1, z0, x1, y1, z1, block)
        return self.fill(x0, y0, z0, x0, y1, z0, block).fill(x1, y0, z1, x1, y1, z1, block)

    def shift(self, dx, dz=0, dy=0):
        """Moves everything drawn so far."""
        b = self.b
        b.grid = {(x + dx, y + dy, z + dz): role for (x, y, z), role in b.grid.items() if 0 <= x + dx < self.size[0] and 0 <= y + dy < self.size[1] and 0 <= z + dz < self.size[2]}
        for each in b.loots + b.notes + b.stands:
            x, y, z = each['pos']
            each['pos'] = [x + dx, y + dy, z + dz]
        return self

    def lawn(self, block, reach, y=0, edge=5):
        """The ground round it with a rim that is no line: reach(x, z) is 0 in the middle and 1 at the rim."""
        return self.ground(block, reach, edge, y)

    def lamps(self, y, *spots, light='lantern[hanging=true]', chain='iron_chain[axis=y]', most=24):
        for x, z in spots:
            hung(self, x, y, z, light, chain, most)
        return self

    def print_(self, text, x, y, z, way, block, size=1, board=None):
        """Letters three by five, size blocks to a dot, on a face that looks way. x, z is the middle of the line and y its foot."""
        lit, wide = pixels(text)
        dx, dz = DIRS[RIGHT[BACK[way]]]
        off = -(wide * size) / 2
        for i in range(-1 if board else 0, wide + (1 if board else 0)):
            for j in range(-1 if board else 0, 6 if board else 5):
                what = block if (i, j) in lit else board
                if what:
                    for a in range(size):
                        for b in range(size):
                            u = i * size + a + off + 0.5
                            self.set(math.floor(x + dx * u + 0.5), y + (4 - j) * size + b, math.floor(z + dz * u + 0.5), what)
        return self

    # light

    def shine(self):
        """How light it is in every cell by the sky and by lamps, as the game spreads it, with one row of the world round the outside."""
        sx, sy, sz = self.size
        clear, lamp = np.ones((sx + 2, sy + 2, sz + 2), bool), np.zeros((sx + 2, sy + 2, sz + 2), np.int16)
        clear[:, 0, :] = False
        how = {}
        for (x, y, z), role in self.b.grid.items():
            if role == 'air':
                continue
            if role not in how:
                block = self.b.palette[role]
                name = block.split('[')[0].split(':')[1]
                level = LIGHT.get(name, 0)
                if name == 'light':
                    level = int(block.split('level=')[1].split(',')[0].rstrip(']'))
                elif name.endswith('candle'):
                    level = 3 * int(block.split('candles=')[1][0]) if 'candles=' in block and 'lit=true' in block else 3 if 'lit=true' in block else 0
                elif name == 'redstone_lamp' or name.endswith('copper_bulb') or name in ('smoker', 'furnace', 'blast_furnace'):
                    level = 15 if 'lit=true' in block else 0
                elif name.endswith('copper_lantern'):
                    level = 15
                elif name.startswith('cave_vines'):
                    level = 14 if 'berries=true' in block else 0
                elif 'lit=false' in block:
                    level = 0
                see = name == 'light' or name != 'sea_lantern' and (craft.plant(name) or name.startswith('potted_') or not name.endswith(('_stairs', '_slab')) and sheer(name) and name != 'jack_o_lantern' or name.endswith('_wall')) \
                    and not name.endswith('tinted_glass')
                how[role] = see, level
            see, level = how[role]
            clear[x + 1, y + 1, z + 1], lamp[x + 1, y + 1, z + 1] = see, level
        # The world's own ground lies under every column that is left alone.
        for x, y, z in self.buried():
            clear[x + 1, y + 1, z + 1] = False
        low = slice(1, self.sunk + 2)
        clear[0, low, :] = clear[-1, low, :] = clear[:, low, 0] = clear[:, low, -1] = False
        sky, level = np.zeros(clear.shape, np.int16), np.full(clear.shape[::2], 15, np.int16)
        for y in range(clear.shape[1] - 1, -1, -1):
            level = np.where(clear[:, y, :], level, 0)
            sky[:, y, :] = level
        self._clear, self._lamp = clear, lamp
        return self.spread(sky), self.spread(lamp.copy())

    def spread(self, now):
        may = self._clear | (self._lamp > 0)
        for _ in range(15):
            new = now.copy()
            new[1:] = np.maximum(new[1:], now[:-1] - 1)
            new[:-1] = np.maximum(new[:-1], now[1:] - 1)
            new[:, 1:] = np.maximum(new[:, 1:], now[:, :-1] - 1)
            new[:, :-1] = np.maximum(new[:, :-1], now[:, 1:] - 1)
            new[:, :, 1:] = np.maximum(new[:, :, 1:], now[:, :, :-1] - 1)
            new[:, :, :-1] = np.maximum(new[:, :, :-1], now[:, :, 1:] - 1)
            new = np.where(may, new, 0)
            if (new == now).all():
                break
            now = new
        return now

    def floors(self):
        """Every cell somebody's feet can be in with a roof over them."""
        sx, sy, sz = self.size
        full = np.zeros((sx, sy + 1, sz), bool)
        open_ = np.ones((sx, sy + 1, sz), bool)
        for (x, y, z), role in self.b.grid.items():
            if role != 'air':
                name = self.b.palette[role].split('[')[0].split(':')[1]
                thin = name == 'light' or craft.plant(name) or any(name.endswith(t) or name == t for t in craft.THIN) or name in ('ladder', 'water')
                open_[x, y, z] = thin
                full[x, y, z] = not thin
        for x, y, z in self.buried():
            open_[x, y, z], full[x, y, z] = False, True
        roof = np.zeros((sx, sy + 1, sz), bool)
        for d in range(2, 16):
            roof[:, :max(0, sy + 1 - d), :] |= full[:, d:, :]
        feet = np.zeros((sx, sy + 1, sz), bool)
        feet[:, 1:-1, :] = open_[:, 1:-1, :] & open_[:, 2:, :] & full[:, :-2, :]
        return feet & roof

    def glow(self, want=8, level=13, most=400, over=2):
        """Puts light that cannot be seen into every corner under a roof that sky and lamps leave dim: in the air three blocks over the floor, no nearer to the last than it has to be.
        Returns how many it took."""
        sky, lit = self.shine()
        feet, n = self.floors(), 0
        while n < most:
            got = np.maximum(sky, lit)[1:-1, 1:, 1:-1]
            need = feet & (got[:, :feet.shape[1], :] < want)
            if not need.any():
                break
            count = need.astype(np.int32)
            for axis, r in ((0, 4), (2, 4), (1, 1)):
                total = count.copy()
                for d in range(1, r + 1):
                    a = np.roll(count, d, axis)
                    b = np.roll(count, -d, axis)
                    total += a + b
                count = total
            count = np.where(need, count, -1)
            x, y, z = (int(v) for v in np.unravel_index(int(count.argmax()), count.shape))
            at = next(((x, y + d, z) for d in (over, 1, 0) if self.b.grid.get((x, y + d, z)) in (None, 'air') and all(self.empty(x, y + q, z) for q in range(1, d + 1))), None)
            if at is None:
                feet[x, y, z] = False
                continue
            self.set(*at, 'light[level=%d]' % level)
            n += 1
            self._lamp[at[0] + 1, at[1] + 1, at[2] + 1] = level
            lit[at[0] + 1, at[1] + 1, at[2] + 1] = max(level, lit[at[0] + 1, at[1] + 1, at[2] + 1])
            x0, x1, y0, y1, z0, z1 = max(0, at[0] - 14), at[0] + 17, max(0, at[1] - 14), at[1] + 17, max(0, at[2] - 14), at[2] + 17
            keep = self._clear, self._lamp
            self._clear, self._lamp = keep[0][x0:x1, y0:y1, z0:z1], keep[1][x0:x1, y0:y1, z0:z1]
            lit[x0:x1, y0:y1, z0:z1] = self.spread(lit[x0:x1, y0:y1, z0:z1])
            self._clear, self._lamp = keep
        return n

    # what hangs and what stands

    def name(self, x, y, z):
        return self.get(x, y, z) or ''

    def says(self, x, y, z):
        """The whole block at a place with its states, or nothing."""
        role = self.b.grid.get((x, y, z))
        return '' if role in (None, 'air') else self.b.palette[role].split(':', 1)[1]

    def block(self, x, y, z):
        """Whether a whole cube stands there that something can be fixed to."""
        name = self.name(x, y, z)
        return bool(name) and not name.endswith('_leaves') and name not in ('light', 'cobweb', 'farmland', 'dirt_path', 'chest', 'trapped_chest', 'barrel_') and whole(name)

    def holds(self, x, y, z):
        """Whether a lantern can hang under it."""
        said, name = self.says(x, y, z), self.name(x, y, z)
        return self.block(x, y, z) or name.endswith('_slab') and 'type=top' not in said or name.endswith('_stairs') and 'half=top' not in said or name.endswith(('_fence', '_wall', '_bars', '_pane')) \
            or name.endswith('_chain') and 'axis=x' not in said and 'axis=z' not in said

    def carries(self, x, y, z):
        """Whether a lantern, a candle or a torch can stand on it. A composter is open at the top."""
        said, name = self.says(x, y, z), self.name(x, y, z)
        return self.block(x, y, z) and name != 'composter' or name.endswith('_slab') and ('type=top' in said or 'type=double' in said) or name.endswith('_stairs') and 'half=top' in said \
            or name.endswith(('_fence', '_wall', '_bars', '_pane')) or name.endswith('_chain') and 'axis=y' in said

    def soil(self, x, y, z, dry=False):
        name, own = self.name(x, y, z), self.b.palette.get(self.b.grid.get((x, y, z)), '').split('[')[0]
        import stands
        ours = stands.soils()
        return name in ('dirt', 'grass_block', 'podzol', 'coarse_dirt', 'mycelium', 'rooted_dirt', 'moss_block', 'pale_moss_block', 'mud', 'muddy_mangrove_roots', 'farmland') or own in ours['supports_vegetation'] \
            or dry and (name in ('sand', 'red_sand', 'suspicious_sand') or name.endswith('terracotta') or own in ours['supports_dry_vegetation'])

    def settle(self, soil='grass_block'):
        """Looks over everything that has to hang or stand on something and mends what is simple. Returns what is left as lines of text."""
        left = []
        for (x, y, z), role in sorted(self.b.grid.items()):
            if role == 'air' or self.b.grid.get((x, y, z)) != role:
                continue
            said = self.b.palette[role].split(':', 1)[1]
            name = said.split('[')[0]
            bad = None
            if name in ('lantern', 'soul_lantern') or name.endswith('copper_lantern'):
                if 'hanging=true' in said:
                    if not self.holds(x, y + 1, z):
                        up = next((d for d in range(1, 24) if not self.empty(x, y + d, z)), None)
                        if up and self.holds(x, y + up, z):
                            self.fill(x, y + 1, z, x, y + up - 1, z, 'iron_chain[axis=y]')
                        else:
                            bad = 'hangs on nothing'
                elif not (y == 0 or self.carries(x, y - 1, z)):
                    bad = 'stands on ' + (self.name(x, y - 1, z) or 'nothing')
            elif name.endswith('candle') or name in ('torch', 'soul_torch'):
                if not self.carries(x, y - 1, z):
                    bad = 'stands on ' + (self.name(x, y - 1, z) or 'nothing')
            elif name.endswith('_carpet') or name.endswith('_pressure_plate') or name in ('lectern', ):
                if y and self.empty(x, y - 1, z):
                    bad = 'lies on nothing'
            elif name in ('rail', 'powered_rail', 'redstone_wire', 'repeater', 'comparator', 'cake', 'leaf_litter', 'snow') or name.endswith('_door') and 'half=lower' in said or name.endswith('_sign') and not name.endswith(('wall_sign', 'hanging_sign')) \
                    or name.endswith('_banner') and not name.endswith('_wall_banner') or name in ('bell', ) and 'attachment=floor' in said:
                if not self.carries(x, y - 1, z):
                    bad = 'stands on ' + (self.name(x, y - 1, z) or 'nothing')
                if name.endswith('_door') and self.name(x, y + 1, z) != name:
                    bad = 'has no upper half'
            elif name.endswith('_door'):
                if self.name(x, y - 1, z) != name:
                    bad = 'has no lower half'
            elif name in ('ladder', 'wall_torch', 'soul_wall_torch') or name.endswith(('_wall_banner', '_wall_sign', '_button', 'lever', 'tripwire_hook', '_wall_hanging_sign')):
                facing = said.split('facing=')[1].split(',')[0].rstrip(']') if 'facing=' in said else 'north'
                if 'face=floor' in said:
                    ok = self.carries(x, y - 1, z)
                elif 'face=ceiling' in said:
                    ok = self.holds(x, y + 1, z)
                else:
                    dx, dz = DIRS[BACK[facing]]
                    ok = self.block(x + dx, y, z + dz) or name.endswith('_wall_hanging_sign')
                    if not ok:
                        back = self.says(x + dx, y, z + dz)
                        ok = '_stairs' in back and 'facing=' + BACK[facing] in back and False
                if not ok:
                    bad = 'has nothing behind it'
            elif name.endswith('_bed'):
                facing = said.split('facing=')[1].split(',')[0].rstrip(']')
                s = 1 if 'part=foot' in said else -1
                dx, dz = DIRS[facing]
                if self.name(x + dx * s, y, z + dz * s) != name:
                    bad = 'has only one half'
            elif name in ('cave_vines', 'cave_vines_plant', 'hanging_roots', 'spore_blossom', 'weeping_vines', 'weeping_vines_plant', 'pale_hanging_moss'):
                up = self.name(x, y + 1, z)
                if not (self.block(x, y + 1, z) or up in ('cave_vines_plant', 'weeping_vines_plant', 'pale_hanging_moss') or up.endswith('_leaves') and name == 'pale_hanging_moss'):
                    bad = 'hangs on nothing'
                if name in ('cave_vines_plant', 'weeping_vines_plant') and self.name(x, y - 1, z) not in ('cave_vines', 'cave_vines_plant', 'weeping_vines', 'weeping_vines_plant'):
                    bad = 'has no tip'
            elif name == 'vine':
                if not any(d + '=true' in said and self.block(x + a, y, z + c) for d, (a, c) in DIRS.items()) and not ('up=true' in said and self.block(x, y + 1, z)) and self.name(x, y + 1, z) != 'vine':
                    bad = 'holds on to nothing'
            elif name in ('water', 'lava'):
                for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                    q = (x + a, y + b, z + c)
                    if y + b > 0 and self.empty(*q) or y + b == 0 and self.b.grid.get(q) == 'air':
                        bad = 'would run out'
            elif name in FALLS or name.endswith('_concrete_powder'):
                if y and self.empty(x, y - 1, z):
                    bad = 'would fall'
            elif name == 'sugar_cane':
                if self.name(x, y - 1, z) != 'sugar_cane' and not any(self.name(x + a, y - 1, z + c) == 'water' for a, c in DIRS.values()):
                    bad = 'has no water beside it'
            elif name in ('brown_mushroom', 'red_mushroom'):
                if self.name(x, y - 1, z) not in ('podzol', 'mycelium'):
                    if self.block(x, y - 1, z):
                        self.set(x, y - 1, z, 'podzol')
                    else:
                        bad = 'stands on nothing'
            elif name in ('dirt_path', 'farmland'):
                if self.block(x, y + 1, z):
                    self.set(x, y, z, 'dirt')
            elif craft.plant(name) and name not in ('cobweb', 'glow_lichen', 'fire', 'vine', 'light') and not name.endswith(('_fan', 'cluster', '_bud', 'torch', 'candle', '_sign', '_banner')) or name in ('azalea', 'flowering_azalea', 'bamboo', 'pink_petals', 'wildflowers',
                                                                                                                                                                                         'big_dripleaf', 'small_dripleaf'):
                if 'half=upper' in said:
                    if self.name(x, y - 1, z) != name:
                        bad = 'has no foot'
                elif self.name(x, y - 1, z) != name or name in ('short_grass', 'fern'):
                    dry = name in ('dead_bush', 'short_dry_grass', 'tall_dry_grass')
                    if y == 0:
                        bad = 'grows in the ground course'
                    elif self.b.grid.get((x, y - 1, z)) is None and y == 1 or not self.soil(x, y - 1, z, dry):
                        if y == 1 or self.block(x, y - 1, z):
                            self.set(x, y - 1, z, soil if not dry else 'coarse_dirt')
                        else:
                            bad = 'grows on ' + (self.name(x, y - 1, z) or 'nothing')
                if name in ('tall_grass', 'large_fern', 'rose_bush', 'sunflower', 'peony', 'lilac') and 'half=lower' in said and self.name(x, y + 1, z) != name:
                    bad = 'has no head'
            if bad:
                left.append('%s at %d %d %d %s' % (name, x, y, z, bad))
        return left

    def pockets(self, most=8):
        """Fills the little holes somebody could fall into and never get out of: between a pipe and a wall, behind a stud. Larger ones are left to be seen."""
        import walk
        sx, sy, sz = self.size
        for _ in range(5):
            w = walk.Walk(-4, sx + 3, -4, sy + 6, -4, sz + 3)
            for y in range(-4, 1):
                for i in range(w.index(-4, y, -4), w.index(sx + 3, y, sz + 3) + 1):
                    w.grid[i] = walk.FULL
            kinds = {role: walk.kind(block) for role, block in self.b.palette.items()}
            for x in range(-4, sx + 4):
                for z in range(-4, sz + 4):
                    if not (0 <= x < sx and 0 <= z < sz):
                        for y in range(1, self.sunk + 1):
                            w.grid[w.index(x, y, z)] = walk.FULL
            for x, y, z in self.buried():
                w.grid[w.index(x, y, z)] = walk.FULL
            for (x, y, z), role in self.b.grid.items():
                w.grid[w.index(x, y, z)] = kinds[role]
            for each in self.b.loots + self.b.notes:
                w.grid[w.index(*each['pos'])] = walk.FULL
            starts = [i for i in (w.index(x, self.sunk + 1, z) for x in range(-3, sx + 3) for z in range(-3, sz + 3) if not (0 <= x < sx and 0 <= z < sz)) if w.stands(i)]
            again = False
            for part in w.clumps(w.stuck(starts)):
                if len(part) > most:
                    continue
                for i in part:
                    x, y, z = w.place(i)
                    what = next((self.b.grid.get((x + a, y + b, z + c)) for a, b, c in ((0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (1, -1, 0), (-1, -1, 0), (0, -1, 1), (0, -1, -1)) if self.block(x + a, y + b, z + c)), None)
                    if what and self.name(x, y, z) != 'ladder' and all(0 <= v < n for v, n in zip((x, y, z), self.size)):
                        self.b.grid[(x, y, z)] = what
                        again = True
            if not again:
                break
        return self

    def finish(self, soil='grass_block', want=9, level=14, ground=None, talk=True):
        """The last look: ground under everything, whatever hangs or stands, light in every corner."""
        if ground:
            self.under(ground)
        self.pockets()
        left = self.settle(soil)
        if want:
            self.glow(want, level)
        if talk:
            for line in left[:12]:
                print('  %s: %s' % (self.b.name, line))
            if len(left) > 12:
                print('  %s: and %d more' % (self.b.name, len(left) - 12))
        return self.b


def grain(x, y, z, size=1.0):
    """A number from about -1 to 1 that changes slowly from place to place, for patches and stains."""
    x, y, z = x / size, y / size, z / size
    return (math.sin(x * 0.71 + z * 0.37 + 1.3) * math.cos(y * 0.53 - z * 0.61) + math.sin(y * 0.41 + x * 0.29 - 2.1) * math.cos(z * 0.83 + 0.7) + math.sin((x + y + z) * 0.27)) / 2.2


def seed(k, key):
    """Starts the dice again from a key."""
    k.rng = random.Random(key)
    return k
