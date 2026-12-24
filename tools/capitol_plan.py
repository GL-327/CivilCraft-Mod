"""The plan of the Capitol that every one of its pieces keeps to: where the rail runs, how high, which blocks each quarter is built of and
how a finished piece is written down. Positions here are in the site frame: x east, z south, y up, the spawn in the middle at 0, 1, 0."""

import glob
import json
import math
import os
import random
import re

from copykit import Build
from craft import Craft, check, sheet

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# the rail

HUB, R = 70.0, 49.5             # the two circles stand at -HUB and HUB on the x axis
STRAIGHT = math.hypot(35, 35)   # from the middle to where a circle begins
ARC = R * math.radians(270)
HALF = 2 * STRAIGHT + ARC
LENGTH = 2 * HALF
LOW, MID, HIGH = 12, 16, 21     # the top block of the beam on line A, at the outer stops and on line B


def _lift(arc):
    """The beam's height along the east circle, counted from line A's end of it."""
    marks = ((0, LOW), (55, LOW), (100, MID), (133, MID), (178, HIGH), (ARC, HIGH))
    for (a, low), (b, high) in zip(marks, marks[1:]):
        if arc <= b:
            t = (arc - a) / (b - a)
            return low + (high - low) * (3 * t * t - 2 * t * t * t)
    return HIGH


def at(s):
    """x, y, z and heading (radians, 0 east, turning south) of the rail s blocks along. y is the top block of the beam. It leaves the middle to
    the north east on line A, comes back from the south east on line B, goes on to the north west and is back on line A from the south west."""
    s %= LENGTH
    west = s >= HALF
    s -= HALF * west
    d = math.sqrt(0.5)
    if s < STRAIGHT:
        x, y, z, h = s * d, LOW, -s * d, -math.pi / 4
    elif s < STRAIGHT + ARC:
        a = math.radians(225) + (s - STRAIGHT) / R
        x, y, z, h = HUB + R * math.cos(a), _lift(s - STRAIGHT), R * math.sin(a), a + math.pi / 2
    else:
        x, y, z, h = (HALF - s) * d, HIGH, (HALF - s) * d, -3 * math.pi / 4
    if west:
        # The west half is the east half in a mirror and run at the other height.
        if s < STRAIGHT:
            return -s * d, HIGH, -s * d, -3 * math.pi / 4
        if s < STRAIGHT + ARC:
            return -x, _lift(ARC - (s - STRAIGHT)), z, math.pi - h
        return -x, LOW, z, -math.pi / 4
    return x, y, z, h


# Where trains stop, in the order they come to them: name, blocks along.
STOPS = (('Concourse', 0.0), ('Training Grounds', STRAIGHT + R * math.radians(45)), ('The Works', STRAIGHT + R * math.radians(135)),
         ('Doorways', STRAIGHT + R * math.radians(225)), ('Concourse', HALF), ('Library', HALF + STRAIGHT + R * math.radians(45)),
         ('Exchange', HALF + STRAIGHT + R * math.radians(135)), ('The Quay', HALF + STRAIGHT + R * math.radians(225)))

# pieces

SPAWN = (0, 12)                 # where players land, in the city's own frame whose middle is the crossing of the two lines
OUT = os.path.join(ROOT, 'structures')


#: Ways inside a building to what stands far from its door.
INDOORS = [[(0, -67), (0, -80), (0, -96)], [(0, -67), (13, -70), (16, -74), (17, -81), (26, -82)],
           [(62, 66), (62, 74), (62, 84)], [(62, 74), (52, 86), (50, 91)]]


def doors():
    """The spot before every public door and the way it faces, from the marks called <building>.door that the finished buildings carry."""
    out = []
    for path in sorted(glob.glob(os.path.join(OUT, 'capitol_*.json'))):
        with open(path, encoding='utf-8') as f:
            site = json.load(f).get('site') or {}
        for name, (x, _, z, facing) in site.get('markers', {}).items():
            if re.search(r'[.]door(_[0-9]+)?$', name):
                px, pz, _ = site['place'][0]
                out.append((name, (x + px + SPAWN[0], z + pz + SPAWN[1]), facing))
    return out


def join(lines, at):
    """The corner of the nearest street to a place. Where there is none the street gets one."""
    best = None
    for line in lines:
        for i, ((x0, z0), (x1, z1)) in enumerate(zip(line, line[1:])):
            long = (x1 - x0) ** 2 + (z1 - z0) ** 2
            t = max(0, min(1, ((at[0] - x0) * (x1 - x0) + (at[1] - z0) * (z1 - z0)) / long)) if long else 0
            spot = (round(x0 + t * (x1 - x0)), round(z0 + t * (z1 - z0)))
            far = math.hypot(at[0] - spot[0], at[1] - spot[1])
            if best is None or far < best[0]:
                best = (far, line, i, spot)
    _, line, i, spot = best
    if spot not in (line[i], line[i + 1]):
        line.insert(i + 1, spot)
    return spot


def streets():
    """The streets as lines of corners in the frame of the site. Whoever asks for the way in the game is led along them."""
    lines = [[(0, 12), (0, 0), (0, -31), (0, -51), (8, -60), (0, -67)], [(0, -51), (-8, -60), (0, -67)],
             [(0, 12), (0, 31), (0, 51), (0, 60), (0, 89), (0, 121), (0, 145), (0, 158)]]
    turn = []
    for s in (1, -1):
        ring = [(s * HUB + round(12 * math.cos(i * math.pi / 4)), round(12 * math.sin(i * math.pi / 4))) for i in range(9)]
        lines += [ring, [(0, 0), (s * 12, 0), (s * 31, 0), (s * 51, 0), (s * 58, 0)], [(s * 82, 0), (s * 98, 0), (s * 107, 0), (s * 116, 0), (s * 132, 0), (s * 144, 0)]]
        for z, end in ((-60, 112), (60, 124)):
            lines.append([(s * x, z) for x in ((8,) if z < 0 else (0,)) + (22, 40, 55, 70, 95, end)])
            # Under each stop there is a tower that people walk right through.
            lines.append([(s * HUB, z), (s * HUB, round(z * 0.77)), (s * HUB, round(z * 0.62)), (s * HUB, round(z * 0.47)), (s * HUB, 12 if z > 0 else -12)])
            turn.append((s * end, z))
        turn.append((s * 132, 0))
    turn.append((0, 145))
    # The walk along the wall goes all the way round and takes in every street that ends there.
    angle = {p: math.degrees(math.atan2(p[1] - SPAWN[1], p[0])) % 360 for p in turn}
    for a in range(0, 360, 15):
        if all(min((a - b) % 360, (b - a) % 360) > 7 for b in angle.values()):
            angle[(round(133 * math.cos(math.radians(a))), round(SPAWN[1] + 133 * math.sin(math.radians(a))))] = a
    walk = sorted(angle, key=angle.get)
    lines.append(walk + walk[:1])
    # The town houses stand round a court of their own with a gate to the street.
    lines.append([(98, 60), (98, 68), (97, 77), (95, 82), (88, 82)])
    # Last the ways to the doors: from the nearest street to the door and a few steps in.
    ways = []
    for _, at, facing in doors():
        dx, dz = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}[facing]
        ways.append([join(lines, at), at, (at[0] - 5 * dx, at[1] - 5 * dz)])
    lines += INDOORS
    lines += [[p for i, p in enumerate(way) if i == 0 or p != way[i - 1]] for way in ways]
    return [[[x - SPAWN[0], z - SPAWN[1]] for x, z in line] for line in lines]


class Piece(Craft):
    """Something drawn straight in the city's frame. What it covers is worked out when it is saved."""

    def __init__(self, name, seed=None):
        super().__init__(Canvas(name))
        self.rng = random.Random(seed or name)
        self.sink = 0           # how many courses below the ground it digs, for a lake or a cellar
        self.site = {'mode': 'level', 'stations': {}, 'markers': {}, 'marks': {}}
        self.doors = []

    def station(self, name, x, y, z, facing):
        self.site['stations'][name] = [x, y, z, facing]
        return self

    def marker(self, name, x, y, z, facing):
        self.site['markers'][name] = [x, y, z, facing]
        return self

    def sign(self, x, y, z, state, *lines):
        """A sign with up to four lines of at most fifteen letters. state is the block of it with its way."""
        assert len(lines) <= 4 and all(len(line) <= 15 for line in lines), lines
        self.set(x, y, z, state)
        self.site.setdefault('signs', []).append([x, y, z, *lines])
        return self

    def mark(self, name, x, y, z):
        self.site['marks'][name] = [x, y, z]
        return self

    def entrance(self, *at):
        self.doors.append(list(at))
        return self

    def save(self, shot=None, cut=None, checked=True):
        """Writes the spec, prints what is wrong with it and draws it when a picture is asked for."""
        # The ground is levelled and cleared before anything is laid, so only what stands has to be written.
        grid = {p: r for p, r in self.b.grid.items() if r != 'air' and p[1] >= -self.sink}
        lo = [min(p[i] for p in grid) for i in range(3)]
        hi = [max(p[i] for p in grid) for i in range(3)]
        lo[1] = -self.sink
        used = sorted({r for r in grid.values()})
        # Two letters for each block keep the file small.
        short = {r: chr(97 + i // 26) + chr(97 + i % 26) for i, r in enumerate(used)}

        def drawn(low):
            build = Build(self.b.name, (hi[0] - lo[0] + 1, hi[1] - low + 1, hi[2] - lo[2] + 1))
            build.palette = {short[r]: self.b.palette[r] for r in used}
            build.grid = {(p[0] - lo[0], p[1] - low, p[2] - lo[2]): short[r] for p, r in grid.items() if p[1] >= low}
            build.copy = None
            return {n: v for n, v in build.spec().items() if n in ('name', 'size', 'palette', 'ops', 'zones') and v}
        spec = drawn(lo[1])

        def here(v):
            return [v[i] - lo[i] for i in range(3)] + list(v[3:])
        site = {'mode': self.site['mode'], 'place': [[lo[0] - SPAWN[0], lo[2] - SPAWN[1], 0]]}
        if self.sink:
            site['sink'] = self.sink
        for key in ('stations', 'markers'):
            if self.site[key]:
                site[key] = {n: here(v) for n, v in self.site[key].items()}
        if 'spawn' in self.site:
            site['spawn'] = here(self.site['spawn'])
        for key in ('level', 'round', 'skirt', 'streets', 'lamps'):
            if key in self.site:
                site[key] = self.site[key]
        if 'signs' in self.site:
            site['signs'] = [here(v) for v in self.site['signs']]
        if 'season' in self.site:
            season = {k: [here(v) for v in self.site['season'].get(k, ())] for k in ('planters', 'accents', 'lights')}
            season['runners'] = [[x0 - lo[0], y - lo[1], z0 - lo[2], x1 - lo[0], z1 - lo[2]] for x0, y, z0, x1, z1 in self.site['season'].get('runners', ())]
            site['season'] = season
        if self.site['marks']:
            spec['marks'] = {n: here(v) for n, v in self.site['marks'].items()}
        spec['entrances'] = [here(v) for v in self.doors]
        spec['site'] = site
        for line in check(drawn(0) if self.sink else spec) if checked else ():
            print('  %s: %s' % (self.b.name, line))
        with open(os.path.join(OUT, self.b.name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(spec, f, separators=(',', ':'))
        print(self.b.name, 'x'.join(map(str, spec['size'])), len(grid), 'blocks', len(used), 'kinds', os.path.getsize(os.path.join(OUT, self.b.name + '.json')) // 1024, 'kB')
        if shot:
            sheet(spec, cut).save(shot)
        return spec


class Canvas(Build):
    """A build without edges."""

    def __init__(self, name):
        super().__init__(name, (1, 1, 1))

    def set(self, x, y, z, role):
        if role not in self.palette:
            raise ValueError('%s: no block called %r' % (self.name, role))
        self.grid[(int(round(x)), int(round(y)), int(round(z)))] = role
        return self
