"""What the places of The Crossing (E12) are built with: its blocks, snow on whatever is flat, walls of plaster in dark oak, the stakes and lamps of the
road, a fir with its load of snow, a tent and the sign it all came from. For places_crossing.py and places_told.py."""

from craft import DIRS, whole
from places_kilnworld import finish

GRANITE, SLATE, GNEISS, RIME, FIRN, TROD, BOARD = ('cc:crossing_' + n for n in ('granite', 'slate', 'gneiss', 'rime', 'firn', 'trod', 'board'))
STONE = {GRANITE: 7, SLATE: 1, GNEISS: 1}
MONO = {GRANITE: 14, RIME: 1}
DARK = {SLATE: 6, GRANITE: 1, 'cobbled_deepslate': 1}
PACKED = {TROD: 6, FIRN: 1}
SNOW, POST, BEAM_X, BEAM_Z = 'snow_block', 'dark_oak_log[axis=y]', 'dark_oak_log[axis=x]', 'dark_oak_log[axis=z]'
PLASTER = {'white_terracotta': 6, 'calcite': 1}
PLANK = {'spruce_planks': 6, 'stripped_spruce_wood': 1}
ROOF = 'dark_oak_stairs'
PANE = 'yellow_stained_glass_pane'


def layer(n):
    return 'snow[layers=%d]' % max(1, min(7, n))


def top_of(k, x, z):
    """The highest thing in a column, or None."""
    for y in range(k.size[1] - 1, -1, -1):
        if not k.empty(x, y, z):
            return y
    return None


def snowed(k, share=0.85, least=1, most=3, skip=(), box=None):
    """What a night of snow leaves: a skin of it on everything flat that has nothing over it."""
    x0, z0, x1, z1 = box or (0, 0, k.size[0] - 1, k.size[2] - 1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            y = top_of(k, x, z)
            if y is None or y >= k.size[1] - 1 or y == 0:
                continue
            name = k.get(x, y, z)
            if whole(name) and name not in skip and not name.endswith('_ice') and k.rng.random() < share:
                k.set(x, y + 1, z, layer(k.rng.randint(least, most)))
    return k


def blanket(k, x0, z0, x1, z1, low=0):
    """Snow a block deep on a roof of steps. What sticks out over the walls stays bare, so the edge of the roof is a dark line under the white."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            y = top_of(k, x, z)
            if y is not None and y > low and y < k.size[1] - 1 and k.get(x, y, z).endswith(('_stairs', '_slab', '_planks')):
                k.set(x, y + 1, z, SNOW)
    return k


def timbered(k, x0, z0, x1, z1, y, h, out, every=4, window=None, foot=True):
    """A wall of plaster in a frame of dark oak along x or z. window(x, y, z, out) is asked for the middle of every second bay."""
    ox, oz = DIRS[out]
    cells = [(x, z0) for x in range(min(x0, x1), max(x0, x1) + 1)] if z0 == z1 else [(x0, z) for z in range(min(z0, z1), max(z0, z1) + 1)]
    n, along = len(cells), BEAM_X if z0 == z1 else BEAM_Z
    bays = max(1, round((n - 1) / every))
    at = sorted({round(i * (n - 1) / bays) for i in range(bays + 1)})
    for i, (x, z) in enumerate(cells):
        k.fill(x, y, z, x, y + h - 1, z, PLASTER)
        if foot:
            k.set(x, y, z, along)
        k.set(x, y + h - 1, z, along)
        if i in at:
            k.fill(x, y, z, x, y + h - 1, z, POST)
    # A brace in every second bay and a window in the others.
    for b, (i, j) in enumerate(zip(at, at[1:])):
        if b % 2 == 0 and window:
            x, z = cells[(i + j) // 2]
            window(x, y, z, j - i - 1)
        elif j - i > 2:
            for d in range(1, j - i):
                x, z = cells[i + d]
                yy = y + 1 + round((h - 3) * d / (j - i))
                k.set(x, yy, z, along)
    return k


def pane(k, out, w=2, h=2, up=1, lit=PANE):
    """What timbered() asks for: a window with a sill and shutters."""
    def cut(x, y, z, bay):
        k.window(x, y + up, z, out, w=min(w, bay), h=h, glass=lit, sill='dark_oak_stairs')
    return cut


def stake(k, x, y, z, high=2):
    """One of the stakes of the road, with its red head."""
    return k.fill(x, y, z, x, y + high - 1, z, 'spruce_fence').set(x, y + high, z, 'red_nether_brick_wall')


def lamp(k, x, y, z, h=5, arm=None):
    return k.lamp(x, y, z, h=h, post='dark_oak_fence', arm=arm, foot='cobbled_deepslate_wall')


def fir(k, x, y, z, h, r=3):
    """A spruce with its load of snow."""
    k.tree(x, y, z, h=h, log='spruce_log', leaves='spruce_leaves', r=r, kind='tall')
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            t = top_of(k, x + dx, z + dz) if 0 <= x + dx < k.size[0] and 0 <= z + dz < k.size[2] else None
            if t is not None and t < k.size[1] - 1 and k.get(x + dx, t, z + dz) == 'spruce_leaves':
                k.set(x + dx, t + 1, z + dz, layer(k.rng.randint(1, 4)))
    return k


ART = ('.....c.c.c....', '.....ccccc....', '....rccccc....', '..ggggggggg...', '.gggggggggggg.', '.ggggggggkggp.', '.ggggggggggggp', '..gg.gg..gg.p.')
WOOL = {'c': 'light_gray_wool', 'r': 'red_wool', 'g': 'gray_wool', 'k': 'black_concrete', 'p': 'pink_wool'}


def sign(k, x, y, z):
    """The sign itself, as it hung in the lane in D-12: a board eleven by seven with its low left corner at x, y, z, painted on the side that looks south.
    Two places have come up in blisters since."""
    k.fill(x, y, z, x + 10, y + 6, z, 'light_blue_wool')
    k.ring(x, y, z, x + 10, y, z, 'dark_oak_planks').fill(x, y + 6, z, x + 10, y + 6, z, 'dark_oak_planks').fill(x, y, z, x, y + 6, z, 'dark_oak_planks').fill(x + 10, y, z, x + 10, y + 6, z, 'dark_oak_planks')
    for row, line in enumerate(ART):
        for col, ch in enumerate(line):
            if ch in WOOL:
                k.set(x + col, y + 5 - row, z + 1, WOOL[ch])
    k.set(x + 5, y + 4, z + 1, 'pink_wool').set(x + 6, y + 4, z + 1, 'pink_wool')
    k.set(x + 1, y + 4, z, BOARD).set(x + 9, y + 2, z, BOARD)
    return k


def tent(k, x, y, z, axis, long, half, cloth, floor='spruce_planks', open_ends=(True, False)):
    """A ridge tent with its ridge along an axis. x, z is the middle of its first end, half its half width at the foot."""
    for i in range(long):
        for s in range(-half, half + 1):
            px, pz = (x + i, z + s) if axis == 'x' else (x + s, z + i)
            h = half + 1 - abs(s)
            for j in range(h + 1):
                skin = j == h
                end = i in (0, long - 1)
                shut = end and not open_ends[0 if i == 0 else 1]
                k.set(px, y + j, pz, cloth if skin or shut else 'air')
            if k.get(px, y - 1, pz) and floor and abs(s) < half:
                k.set(px, y - 1, pz, floor)
    return k


GLOW = {}


def glow(k, x0, z0, x1, z1, y, level=11, every=7):
    """Light with no lamp, for corners a lamp would spoil. It is put in at the very end by lit(), where nothing else has come to stand."""
    nx, nz = max(1, round((x1 - x0) / every)), max(1, round((z1 - z0) / every))
    for i in range(nx + 1):
        for j in range(nz + 1):
            x, z = round(x0 + (x1 - x0) * i / nx), round(z0 + (z1 - z0) * j / nz)
            GLOW.setdefault(k.b.name, []).append((x, y, z, level))


def lit(k):
    """Finishes a place and puts its light in. A light hangs on nothing, so it may only come after whatever hangs on nothing has been taken away."""
    b = finish(k)
    for x, y, z, level in GLOW.pop(k.b.name, ()):
        if k.empty(x, y, z):
            k.set(x, y, z, 'light[level=%d]' % level)
    return b


def hang(k, y, *spots, over=3):
    """A lantern over each spot of a floor whose air begins at y, on as much chain as there is room for under whatever is above it."""
    for x, z in spots:
        top = next((t for t in range(y + 2, y + 24) if not k.empty(x, t, z)), None)
        if top is None or top < y + 3:
            continue
        if 'type=top' in k.b.palette[k.b.grid[x, top, z]]:
            # The game hangs nothing from the upper half of a slab.
            glow(k, x, z, x, z, y + 2)
            continue
        low = min(top - 1, y + over)
        k.fill(x, low + 1, z, x, top - 1, z, 'iron_chain[axis=y]') if top - 1 > low else None
        k.set(x, low, z, 'lantern[hanging=true]')


def lights(k, y, z, *xs):
    for x in xs:
        k.set(x, y, z, 'lantern[hanging=true]')
