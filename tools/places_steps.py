"""The places of The Steps, copy B7. Height came through in too few numbers, so nothing leans, nothing rolls and a quarry crew went looking for one slope.

  steps_site_office    the office is in a spirit level as long as a street. One end lies on stone, the other on everything they had to hand
  steps_quarry_bench   a digger with a square wheel, stuck nine benches down in the rock it was meant to lean
  steps_the_slope      the one slope they ever got, with a ball thirteen across at the top of it and six skittles at the foot
  steps_plumb_works    the keeper's pit, and over the middle of it a brass plumb thirty three long with his office in it
"""

import math

from craft import DIRS, RIGHT
from joinery import cart, laid, letters, umbrella, winding
from places_kilnworld import Potter, finish

RISER = {'cc:riserstone': 6, 'smooth_sandstone': 1, 'sandstone': 1}
KERB = 'cc:kerbstone'
EARTH = {'grass_block': 7, 'coarse_dirt': 1, 'gravel': 1}
YARD = {'gravel': 3, 'cc:riserstone': 2, 'coarse_dirt': 2, 'dirt_path': 1}
YELLOW = {'yellow_concrete': 9, 'yellow_terracotta': 1, 'yellow_wool': 1}
BLACK = {'black_concrete': 3, 'black_wool': 1}
BOARDS = {'spruce_planks': 5, 'oak_planks': 1, 'stripped_spruce_wood[axis=x]': 1}
POST = 'stripped_spruce_log[axis=y]'
LAMP, HANG = 'lantern', 'lantern[hanging=true]'


class Works(Potter):
    """The mason's kit for a land of right angles."""

    def staff(self, x, y, z, h=5, light=False):
        """A levelling staff left standing."""
        for i in range(h):
            self.set(x, y + i, z, 'red_terracotta' if i % 2 else 'white_terracotta')
        return self.set(x, y + h, z, LAMP) if light else self

    def tiles(self, block, reach, size=4, edge=0.25):
        """Ground laid in squares with a rim that goes in and out by whole squares."""
        w, _, d = self.b.size
        for i in range(0, w, size):
            for j in range(0, d, size):
                if reach(i + size / 2, j + size / 2) + self.rng.uniform(-edge, edge) > 1:
                    continue
                for x in range(i, min(w, i + size)):
                    for z in range(j, min(d, j + size)):
                        if (x, 0, z) not in self.b.grid and self.none(x, z):
                            self.set(x, 0, z, block)
        return self

    def ring3(self, cx, y, cz, r, block):
        """A round mark on a floor."""
        return self.disc(cx, y, cz, r, block)

    def none(self, x, z):
        """Whether nothing stands in the first blocks over a place."""
        return all((x, y, z) not in self.b.grid for y in range(1, 4))

    def stage(self, x0, z0, x1, z1, y0, y1, block=None):
        """One step of a stepped heap: riserstone with a pale band and a kerb round its top."""
        self.fill(x0, y0, z0, x1, y1 - 1, z1, block or RISER)
        self.fill(x0, y1, z0, x1, y1, z1, block or RISER)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    self.set(x, y1, z, KERB)
                    if y1 - y0 > 2:
                        self.set(x, y0 + 1, z, 'smooth_sandstone')
        return self


# the site office

OZ = 14


def site_office(c):
    k = Works(c.build('steps_site_office', (62, 34, 32), 'the crew that came to find one slope put its office in the largest spirit level the Division could print. One end lies on a stepped stone foot and the other on filing cabinets, crates, '
                      'chairs and paper until the bubble sat in the middle. It is the only thing in the copy anybody can prove is level'))
    office_foot(k)
    office_body(k)
    office_vials(k)
    office_pile(k)
    office_rooms(k)
    office_roof(k)
    office_yard(k)
    return finish(k)


def office_foot(k):
    """The stone end, and the only stair up."""
    k.stage(4, 3, 21, 25, 0, 4).stage(4, 5, 19, 23, 5, 8).stage(4, 7, 17, 21, 9, 11)
    for i in range(14):
        z = 28 - i
        k.fill(0, 0, z, 4, i, z, RISER).fill(1, i + 1, z, 3, i + 1, z, 'smooth_sandstone_stairs[facing=north]')
        for x in (0, 4):
            k.set(x, i + 1, z, KERB)
    k.fill(0, 0, OZ - 5, 3, 13, OZ, RISER).fill(0, 14, OZ - 5, 3, 14, OZ, KERB).fill(1, 14, OZ - 4, 3, 14, OZ, 'smooth_sandstone')
    # The same courses round the stair as round the foot, and two piers, so that it looks like one heap.
    for z in range(OZ - 5, 29):
        top = 14 if z <= OZ else 28 - z
        for y in (4, 8, 11):
            if y < top:
                k.set(0, y, z, KERB)
        for y in (1, 6, 9):
            if y < top:
                k.set(0, y, z, 'smooth_sandstone')
    k.fill(0, 15, OZ - 5, 0, 15, OZ, 'sandstone_wall').fill(1, 15, OZ - 5, 3, 15, OZ - 5, 'sandstone_wall')
    k.set(0, 16, OZ - 5, LAMP).staff(0, 15, 15, 1)
    for x in (0, 4):
        k.set(x, 1, 29, KERB).set(x, 2, 29, LAMP)
    return k


def office_body(k):
    """The level itself: two rails with a web set back between them, all of it yellow, with marks along the edge."""
    x0, x1, z0, z1 = 4, 57, OZ - 6, OZ + 6
    k.fill(x0, 12, z0, x1, 14, z1, YELLOW).fill(x0, 23, z0, x1, 25, z1, YELLOW)
    k.fill(x0, 15, z0 + 2, x1, 22, z1 - 2, YELLOW)
    for x in (x0, x1):
        s = 1 if x == x0 else -1
        k.fill(x, 12, z0, x + s, 25, z1, BLACK)
        for y in range(13, 25, 3):
            k.fill(x, y, z0, x, y, z1, 'gray_concrete')
    for y in range(15, 23):
        for z in range(OZ - 4, OZ + 5):
            d = math.hypot(y - 18.5, z - OZ)
            if d < 3.6:
                k.fill(x1 - 1, y, z, x1, y, z, 'gray_concrete' if d > 2.6 else 'glass')
    # Hollow it.
    k.air(x0 + 2, 15, z0 + 3, x1 - 2, 22, z1 - 3).air(x0 + 2, 23, z0 + 1, x1 - 2, 23, z1 - 1)
    k.fill(x0 + 2, 23, z0 + 1, x1 - 2, 23, z1 - 1, 'smooth_quartz')
    k.fill(x0 + 2, 14, z0 + 3, x1 - 2, 14, z1 - 3, BOARDS)
    # The rule along both rails, and round-headed screws.
    for x in range(x0 + 3, x1 - 2):
        for z in (z0, z1):
            n = x - x0 - 3
            for y, up in ((12, 1), (25, -1)):
                for j in range(3 if n % 10 == 0 else 2 if n % 5 == 0 else 1 if n % 2 == 0 else 0):
                    k.set(x, y + up * j, z, 'black_concrete')
    # Windows between the vials, each with its own little sill.
    for x in (20, 24, 28, 32, 36, 40):
        for z, out in ((z0 + 2, 'north'), (z1 - 2, 'south')):
            k.fill(x, 16, z, x + 1, 17, z, 'glass_pane')
    for x in (19, 41):
        for z in (z0 + 2, z1 - 2):
            k.fill(x, 20, z, x + 1, 21, z, 'glass_pane')
    # The ledges are walks, with doors on to them.
    for z, s in ((z0, 1), (z1, -1)):
        for x in range(x0 + 2, x1 - 1):
            if x % 9 != 4:
                k.set(x, 15, z, 'iron_bars')
            else:
                k.set(x, 15, z, 'polished_andesite')
    k.door(34, 15, z1 - 2, 'south', 'spruce_door').door(22, 15, z0 + 2, 'north', 'spruce_door')
    # The door in the end.
    k.air(x0, 15, OZ - 1, x0 + 1, 17, OZ).fill(x0, 18, OZ - 2, x0, 18, OZ + 1, 'polished_andesite').fill(x0, 15, OZ - 2, x0, 17, OZ - 2, 'polished_andesite').fill(x0, 15, OZ + 1, x0, 17, OZ + 1, 'polished_andesite')
    k.fill(x0, 14, OZ - 1, x0 + 1, 14, OZ, 'polished_andesite').door(x0, 15, OZ, 'west', 'spruce_door', double=True)
    return k


def tube(k, cx, cy, cz, x0, x1, r, clear, rings):
    """A glass tube along x: green, but for the bubble."""
    for x in range(x0, x1 + 1):
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                d = math.hypot(y - cy, z - cz)
                if d > r:
                    continue
                skin = d > r - 1
                if x in (x0, x1):
                    k.set(x, y, z, BLACK)
                elif x in rings and skin:
                    k.set(x, y, z, 'black_concrete')
                else:
                    k.set(x, y, z, ('glass' if clear[0] <= x <= clear[1] else 'lime_stained_glass') if skin else 'air')
    return k


def office_vials(k):
    """The long one in the middle that people walk through, one that stands and one that leans as far as anything can here."""
    x0, x1 = 21, 40
    k.air(x0 + 1, 19, OZ - 6, x1 - 1, 25, OZ + 6).fill(x0 + 1, 18, OZ - 4, x1 - 1, 18, OZ + 4, 'yellow_concrete')
    for x in (x0, x1):
        k.fill(x, 19, OZ - 4, x, 22, OZ + 4, YELLOW).fill(x, 23, OZ - 6, x, 25, OZ + 6, YELLOW)
    tube(k, 0, 22, OZ, x0, x1, 3.75, (28, 33), (27, 34))
    k.fill(x0, 19, OZ - 1, x1, 19, OZ + 1, 'birch_planks').air(x0, 20, OZ, x1, 22, OZ).air(x0, 20, OZ - 1, x1, 21, OZ + 1)
    for x in range(x0 + 1, x1):
        if x % 6 == 4:
            k.set(x, 18, OZ, 'sea_lantern')
    # Round windows at both ends, with a glass in each.
    for cx, lean in ((12, 0), (49, 1)):
        for z in (OZ - 4, OZ + 4):
            for x in range(cx - 5, cx + 6):
                for y in range(14, 24):
                    d = math.hypot(x - cx, y - 18.5)
                    if d < 4.0:
                        k.set(x, y, z, 'glass')
                    elif d < 5.0 and 15 <= y <= 22:
                        k.set(x, y, z, 'black_concrete')
        for t in range(-6, 7):
            for z in range(-1, 2):
                for w in range(-1, 2):
                    if abs(z) + abs(w) > 1:
                        continue
                    if lean:
                        x, y = cx + t * 0.7 - w * 0.7, 18.5 + t * 0.7 + w * 0.7
                    else:
                        x, y = cx + w, 18.5 + t * 0.62
                    if 15 <= round(y) <= 22:
                        k.set(x, y, OZ + z, 'black_concrete' if abs(t) in (2, 5, 6) else 'glass' if abs(t) < 2 else 'lime_stained_glass')
    return k


def office_pile(k):
    """The other foot. Whoever began it began it properly."""
    k.stage(43, 5, 57, 23, 0, 2)
    paper = {'white_wool': 3, 'calcite': 2, 'smooth_quartz': 2}

    def crate(x, y, z, w, h, d):
        k.fill(x, y, z, x + w - 1, y + h - 1, z + d - 1, {'spruce_planks': 2, 'oak_planks': 1})
        for a in (x, x + w - 1):
            for b in (z, z + d - 1):
                k.fill(a, y, b, a, y + h - 1, b, POST)

    def drawers(x, y, z, w, h, d):
        k.fill(x, y, z, x + w - 1, y + h - 1, z + d - 1, 'light_gray_concrete')
        for a in range(x, x + w):
            for b in range(y, y + h):
                for e, way in ((z, 'north'), (z + d - 1, 'south')):
                    k.set(a, b, e, 'barrel[facing=%s]' % way if (a + b) % 5 else 'barrel[facing=%s,open=true]' % way)

    def books(x, y, z, w, h, d):
        k.fill(x, y, z, x + w - 1, y + h - 1, z + d - 1, 'bookshelf')

    def reams(x, y, z, w, h, d):
        for j in range(h):
            off = (j * 7) % 3 - 1 if w > 2 else 0
            k.fill(x + (off > 0), y + j, z + (off < 0), x + w - 1 - (off < 0), y + j, z + d - 1 - (off > 0), paper if j % 3 else 'smooth_quartz')

    def stone(x, y, z, w, h, d):
        k.fill(x, y, z, x + w - 1, y + h - 1, z + d - 1, RISER)

    stacks = (
        (44, 6, 4, 4, (stone, 3, crate, 3, reams, 3)), (48, 6, 4, 4, (stone, 4, drawers, 4, books, 1)), (52, 6, 5, 4, (crate, 3, stone, 2, drawers, 3, reams, 1)),
        (44, 10, 3, 4, (stone, 3, drawers, 4, books, 2)), (44, 14, 3, 5, (crate, 4, reams, 3, crate, 2)), (54, 10, 3, 4, (stone, 3, reams, 3, crate, 3)), (54, 14, 3, 5, (stone, 2, crate, 3, books, 2, reams, 2)),
        (44, 19, 4, 4, (crate, 3, books, 2, drawers, 4)), (48, 19, 4, 4, (stone, 3, reams, 4, crate, 2)), (52, 19, 5, 4, (stone, 4, crate, 2, drawers, 3)))
    for x, z, w, d, parts in stacks:
        y = 3
        for part, h in zip(parts[::2], parts[1::2]):
            if y + h > 12:
                h = 12 - y
            if h > 0:
                part(x, y, z, w, h, d)
            y += h
    # What stuck out of it, and what went on top at the last.
    k.set(43, 6, 12, 'spruce_stairs[facing=east,half=top]').set(43, 9, 17, 'dark_oak_slab[type=top]').set(43, 3, 16, 'spruce_trapdoor[facing=west,half=bottom,open=true]')
    k.fill(45, 3, 24, 47, 3, 24, 'spruce_slab[type=bottom]').set(50, 3, 24, 'spruce_stairs[facing=north]').set(51, 3, 24, 'spruce_stairs[facing=north]').set(51, 4, 24, 'spruce_stairs[facing=north]')
    for x in range(48, 54):
        k.set(x, 3, 24 if x < 50 or x > 51 else 25, 'air')
    k.fill(53, 3, 24, 56, 3, 24, 'blue_wool').fill(54, 3, 24, 55, 3, 24, 'white_wool').set(53, 4, 24, 'white_wool_slab[type=bottom]')
    k.set(57, 3, 9, 'barrel[facing=up]').set(57, 4, 9, 'flower_pot').set(57, 3, 20, 'cauldron').set(43, 3, 8, 'bookshelf').set(43, 4, 8, 'candle[candles=1,lit=true]')
    # The room nobody was told about.
    k.air(47, 3, 10, 53, 11, 18).fill(47, 2, 10, 53, 2, 18, BOARDS)
    for y in range(3, 12):
        for x in range(47, 54):
            for z in range(10, 19):
                if y > 7 and (x in (47, 53) or z in (10, 18)):
                    k.set(x, y, z, 'spruce_planks' if y % 3 else 'stripped_spruce_wood[axis=x]')
    k.fill(47, 12, 10, 53, 12, 18, YELLOW)
    k.fill(47, 3, 14, 47, 11, 14, POST).ladder(48, 14, 3, 14, 'east')
    k.air(48, 15, 14, 48, 16, 14)
    k.air(54, 3, 13, 57, 4, 13).set(54, 5, 13, 'spruce_planks').door(57, 3, 13, 'east', 'spruce_door').set(57, 5, 13, 'dark_oak_slab[type=top]')
    k.fill(58, 0, 12, 60, 0, 14, KERB).fill(58, 1, 12, 58, 1, 14, KERB).set(58, 2, 13, 'smooth_stone_slab[type=bottom]').set(59, 1, 13, 'smooth_stone_slab[type=bottom]')
    k.set(51, 3, 10, 'brown_bed[facing=east,part=foot]').set(52, 3, 10, 'brown_bed[facing=east,part=head]')
    k.set(53, 3, 10, 'barrel[facing=up]').set(53, 4, 10, 'candle[candles=2,lit=true]').set(50, 7, 14, HANG).set(50, 8, 14, 'spruce_planks').fill(48, 8, 14, 52, 8, 14, 'stripped_spruce_log[axis=x]')
    # His plank, with a book under one end.
    k.set(49, 3, 17, 'spruce_slab[type=bottom]').set(50, 3, 17, 'spruce_slab[type=top]').set(51, 3, 17, 'bookshelf').set(51, 4, 17, 'spruce_slab[type=bottom]').set(51, 5, 17, 'air')
    k.fill(49, 3, 12, 51, 3, 14, 'light_gray_carpet').set(47, 3, 17, 'barrel[facing=up]').set(47, 4, 17, 'decorated_pot')
    k.loot(53, 3, 17, 'west')
    k.note(53, 3, 15, 'Under One End', 'Do not tell Brann.', 'I put a book under one end of the plank.\n\nIt leans.', facing='west')
    return k


def office_rooms(k):
    """A hall with a glass in it, a paper hall, the drawing office, and the room at the end for whoever is in charge."""
    n, s = OZ - 3, OZ + 3
    # Walls across.
    for x in (18, 31, 43):
        k.fill(x, 15, n, x, 18, s, 'spruce_planks').fill(x, 15, n, x, 18, n, POST).fill(x, 15, s, x, 18, s, POST)
        k.air(x, 15, OZ, x, 16, OZ + 1)
    k.fill(18, 19, n, 21, 19, s, BOARDS).fill(40, 19, n, 43, 19, s, BOARDS)
    k.fill(22, 18, n, 39, 18, s, 'spruce_planks')
    k.fill(18, 20, n, 18, 20, s, 'spruce_fence').fill(43, 20, n, 43, 20, s, 'spruce_fence')
    # Up to the first floor along the wall of the hall.
    k.flight(14, 15, s - 1, 'east', 5, 2, 'spruce_stairs', under='spruce_planks').air(18, 20, s - 1, 18, 22, s)
    k.set(13, 15, s, POST).set(13, 16, s, LAMP)
    # The hall: coats, boots, a book to sign.
    k.set(6, 15, n, 'barrel[facing=up]').fill(8, 15, n, 10, 15, n, 'spruce_planks').set(9, 16, n, 'candle[candles=2,lit=true]').set(9, 15, n + 1, 'spruce_stairs[facing=south]')
    for i in range(4):
        k.set(14 + i, 15, n, 'red_terracotta' if i % 2 else 'white_terracotta').set(14 + i, 16, n, 'white_terracotta' if i % 2 else 'red_terracotta').set(14 + i, 17, n, 'red_terracotta' if i % 2 else 'white_terracotta')
    k.fill(6, 15, OZ - 1, 9, 15, OZ, 'red_carpet')
    # The paper hall.
    for x in range(20, 30):
        k.fill(x, 15, n, x, 18, n, 'bookshelf' if x not in (22, 23, 24, 28, 29) else 'air')
    k.shelves(29, 15, s, 'north', 9, 3)
    k.air(24, 15, s, 25, 17, s).air(22, 15, n, 22, 17, n).air(28, 15, n, 29, 17, n).air(24, 15, n, 25, 17, n)
    k.fill(24, 15, s, 25, 15, s, 'spruce_planks').set(24, 16, s, 'white_carpet').set(28, 15, s, 'spruce_planks')
    k.fill(26, 15, OZ - 1, 26, 15, OZ - 1, {'white_wool': 1}).set(27, 15, OZ - 1, 'white_wool').set(27, 16, OZ - 1, 'white_wool').set(20, 15, OZ - 1, 'white_wool').set(25, 17, OZ, HANG)
    k.loot(29, 15, n, 'south')
    # The drawing office: one table, one drawing, and no slope in it.
    for x in range(34, 41):
        k.set(x, 15, OZ - 1, 'spruce_planks' if x in (34, 40) else 'spruce_slab[type=top]').set(x, 16, OZ - 1, 'white_carpet')
    k.set(37, 16, OZ - 1, 'candle[candles=3,lit=true]')
    for x in (35, 37, 39):
        k.set(x, 15, OZ - 2, 'spruce_stairs[facing=north]')
    k.fill(32, 15, n, 32, 17, n, 'chiseled_bookshelf[facing=south]').set(41, 15, n, 'cartography_table').set(42, 15, n, 'barrel[facing=up]').set(36, 17, OZ + 1, HANG)
    k.fill(39, 15, s, 41, 15, s, 'spruce_planks').set(40, 16, s, 'potted_cactus')
    k.note(33, 15, n, 'Site Diary', 'Monday. Surveyed the east field. Flat. Then a step of seven. Then flat.', 'Tuesday. The west field. Flat. A step of nine. Flat.\n\nBrann says the ground has forgotten how to lean.',
           'Friday. We are going to dig for a slope.\n\nThere must be one underneath. Everything has a slope underneath.', facing='south')
    # Bunks on both sides of the long glass.
    k.set(19, 20, n, 'red_bed[facing=east,part=foot]').set(20, 20, n, 'red_bed[facing=east,part=head]')
    k.set(41, 20, s, 'light_gray_bed[facing=east,part=foot]').set(42, 20, s, 'light_gray_bed[facing=east,part=head]')
    k.set(20, 20, s, 'barrel[facing=up]')
    k.set(30, 20, OZ + 1, 'birch_stairs[facing=south]').set(31, 20, OZ + 1, 'birch_planks').set(31, 21, OZ + 1, 'candle[candles=1,lit=true]')
    k.note(32, 20, OZ + 1, 'The Bubble', 'It is in the middle.', 'Nobody is to sneeze until the drawings are done.', facing='north')
    # The room at the end.
    k.stove(54, 15, n, 'south', 6).set(53, 15, n, 'cauldron').set(55, 15, n, 'barrel[facing=up]')
    laid(k, 51, 15, OZ + 1, 3, 1, 'spruce', 'spruce_stairs', 'c.pcec')
    k.fill(44, 15, n, 46, 15, n, 'spruce_planks').set(45, 16, n, 'decorated_pot').set(44, 16, n, 'potted_dead_bush')
    k.loot(55, 15, s, 'west', kind='barrel')
    # And out on to the roof.
    k.ladder(42, n, 20, 25, 'west', back='spruce_planks').air(42, 26, n, 42, 27, n)
    return k


def office_roof(k):
    """Flat, of course. It is the place they liked best."""
    y = 26
    for x in list(range(6, 21)) + list(range(41, 56)):
        for z in (OZ - 6, OZ + 6):
            if x % 7 != 3:
                k.set(x, y, z, 'iron_bars')
            else:
                k.set(x, y, z, 'polished_andesite').set(x, y + 1, z, LAMP)
    k.fill(21, y, OZ - 6, 21, y, OZ + 6, 'iron_bars').fill(40, y, OZ - 6, 40, y, OZ + 6, 'iron_bars').fill(5, y, OZ - 6, 5, y, OZ + 6, 'iron_bars').fill(56, y, OZ - 6, 56, y, OZ + 6, 'iron_bars')
    umbrella(k, 48, y, OZ + 2, 3, 3, 'red_wool', 'white_wool')
    k.set(47, y, OZ + 3, 'spruce_stairs[facing=south]').set(49, y, OZ + 3, 'spruce_stairs[facing=south]').set(48, y, OZ + 3, 'spruce_slab[type=top]')
    # The glass they sighted with, on its three legs.
    for a, b in ((-1, -1), (1, -1), (0, 1)):
        k.set(53 + a, y, OZ - 2 + b, 'spruce_fence')
    k.set(53, y + 1, OZ - 2, 'spruce_fence').set(53, y + 2, OZ - 2, 'gold_block').set(54, y + 2, OZ - 2, 'lightning_rod[facing=east]').set(52, y + 2, OZ - 2, 'black_concrete')
    # A flag that hangs straight down.
    k.fill(12, y, OZ, 12, y + 6, OZ, POST).set(12, y + 7, OZ, 'gold_block').fill(13, y + 4, OZ, 13, y + 6, OZ, 'red_wool').fill(14, y + 4, OZ, 14, y + 6, OZ, 'white_wool')
    return k


def office_yard(k):
    """The shade under it, where the pegs and the strings are."""
    # A line from the middle to the ground, to see whether it still points at the ground.
    k.fill(30, 4, OZ, 30, 11, OZ, 'iron_chain[axis=y]').set(30, 3, OZ, 'gold_block').set(30, 2, OZ, 'lightning_rod[facing=down]')
    k.fill(27, 0, OZ - 3, 33, 0, OZ + 3, 'calcite').fill(28, 0, OZ - 2, 32, 0, OZ + 2, KERB).set(30, 0, OZ, 'black_concrete')
    k.table(35, 1, 18, 4, 2, 'spruce', ('white_carpet', 'candle[candles=2,lit=true]', 'white_carpet'), 'spruce_stairs')
    k.crates(23, 1, 8, 7, spread=2)
    cart(k, 38, 1, 9, 'west', 'spruce', ['cc:riserstone', 'gravel'])
    for x, z, h in ((24, 24, 5), (32, 26, 4), (40, 24, 6), (26, 4, 5), (36, 3, 5), (59, 26, 4)):
        k.staff(x, 1, z, h)
    # Blocks they cut and squared and then had no use for.
    for x, z, n in ((8, 28, 2), (50, 28, 3), (55, 2, 2)):
        for i in range(n):
            k.fill(x + i * 2 - (n - 1), 1, z, x + i * 2 - (n - 1) + 1, 2, z + 1, RISER)
    k.tiles(EARTH, lambda x, z: max(abs(x - 31) / 31, abs(z - 15) / 16))
    k.path([(2, 30), (16, 29), (30, 22), (30, 16)], 3, YARD).path([(30, 16), (44, 27), (59, 20), (59, 14)], 2, YARD)
    k.scatter(0, 0, 61, 31, 1, {'short_grass': 8, 'poppy': 1, 'cornflower': 1, 'oxeye_daisy': 1}, 0.14, ('grass_block',))
    return k


# the ninth bench

QZ, TOP = 22, 11
TEAL = {'waxed_oxidized_cut_copper': 6, 'waxed_weathered_cut_copper': 2, 'waxed_oxidized_copper': 1}
BEAM = {'stripped_spruce_log[axis=x]': 1}
IRON = {'gray_concrete': 3, 'polished_deepslate': 1, 'black_concrete': 1}
STEEL = {'light_gray_concrete': 3, 'andesite': 1, 'iron_block': 1}


def bench(x):
    """The floor of the cut at x: nine benches, each a block under the one before."""
    return TOP - max(0, min(9, int((x - 5) / 4.5) + 1)) if x >= 5 else TOP


def hill(x, z):
    """What still stands beside the wheel and behind it, in steps of three like all land here."""
    for n in range(2, 0, -1):
        if 4 + n * 3 <= z <= 40 - n * 3 and x >= 60 + n * 2 or x >= 53 + n * 2 and 3 + n * 2 <= z <= 12 - n:
            return TOP + 3 * n
    return TOP


def quarry(c):
    k = Works(c.build('steps_quarry_bench', (68, 48, 48), 'the crew dug for a slope and found a level at the bottom of every bench, so the engineers sent a digger that would cut a true one. Its wheel came through square. '
                      'Nine benches down it stands stuck in the rock it was meant to lean'))
    quarry_ground(k)
    quarry_machine(k)
    quarry_house(k)
    quarry_wheel(k)
    quarry_belt(k)
    quarry_cave(k)
    quarry_things(k)
    return finish(k)


def quarry_ground(k):
    keep = set()
    for i in range(0, 68, 4):
        for j in range(0, 48, 4):
            far = max(abs(i + 2 - 34) / 34, abs(j + 2 - 24) / 24)
            if far < 0.8 or i > 52 and 4 <= j <= 36 or 28 < i < 52 and j < 14 or k.rng.random() < 0.72 - (far - 0.8) * 1.2:
                keep.add((i // 4, j // 4))
    solid = {}
    for x in range(68):
        for z in range(48):
            if (x // 4, z // 4) not in keep:
                continue
            top = hill(x, z)
            low = bench(x)
            deep = None
            if 5 <= x <= (52 if z < QZ - 4 else 61):
                for y in range(low, TOP + 1):
                    if abs(z - QZ) <= 9 + 2 * max(0, (y - 2) // 3):
                        deep = y
                        break
            solid[x, z] = top if deep is None else deep
    # The slot the wheel cut for itself. It is the only round thing here.
    slot = {(x, y, z) for x in range(36, 68) for y in range(3, 32) for z in range(QZ - 4, QZ + 5) if math.hypot(x - 50, y - 15) < 14.4}
    for (x, z), top in solid.items():
        for y in range(0, top + 1):
            if (x, y, z) in slot and x > 61:
                continue
            k.set(x, y, z, 'smooth_sandstone' if y % 3 == 2 and y < top else RISER)
        edge = any(solid.get((x + a, z + b), 99) < top for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        pit = top < TOP
        if (x, top, z) in slot and x > 61:
            continue
        k.set(x, top, z, KERB if edge else {'gravel': 3, 'cc:riserstone': 3, 'smooth_sandstone': 1} if pit or top > TOP else {'grass_block': 4, 'gravel': 2, 'coarse_dirt': 2, 'cc:riserstone': 1})
    # A smooth way down the middle of the benches: a half step at the foot of each.
    for x in range(5, 46):
        if bench(x) < bench(x - 1):
            for z in range(QZ - 8, QZ - 3):
                k.set(x, bench(x) + 1, z, 'smooth_sandstone_slab[type=bottom]')
            k.staff(x + 1, bench(x) + 1, QZ - 9 if x < 30 else QZ - 9, 4, light=x % 2 == 0)
    k.fill(53, 2, QZ + 6, 59, 2, QZ + 8, 'water').fill(53, 1, QZ + 6, 59, 1, QZ + 8, 'clay')
    return k


def quarry_machine(k):
    """Sleepers stacked crosswise under it, its two runners, the mast, both arms and the box of stones that holds it down."""
    for x0 in (15, 26):
        for z0 in (QZ - 7, QZ + 5):
            for y in range(1, TOP):
                for a in range(3):
                    for b in range(3):
                        x, z = x0 + a, z0 + b
                        if y > (bench(x) if abs(z - QZ) <= 9 else 99):
                            k.set(x, y, z, 'stripped_spruce_log[axis=%s]' % ('x' if y % 2 else 'z') if (b if y % 2 else a) != 1 else 'air')
    for z0 in (QZ - 7, QZ + 5):
        k.fill(12, TOP, z0, 33, TOP + 1, z0 + 2, IRON)
        for x in range(13, 33, 3):
            k.set(x, TOP + 1, z0 - 1, 'polished_andesite').set(x, TOP + 1, z0 + 3, 'polished_andesite')
    for x in range(14, 32, 4):
        k.fill(x, TOP + 1, QZ - 4, x, TOP + 1, QZ + 4, 'stripped_spruce_log[axis=z]')
    # The mast.
    for s in (-1, 1):
        for a, b in ((16, 22), (17, 22), (28, 23), (29, 23)):
            k.line((a, 25, QZ + 6 * s), (b, 44, QZ + 2 * s), POST, 0)
        k.fill(18, 34, QZ + 4 * s, 27, 34, QZ + 4 * s, 'stripped_spruce_log[axis=x]')
    k.fill(21, 44, QZ - 4, 24, 45, QZ + 4, 'stripped_spruce_log[axis=z]').fill(22, 46, QZ - 1, 23, 46, QZ + 1, IRON).set(22, 47, QZ, 'lightning_rod').set(23, 47, QZ, LAMP)
    k.fill(18, 34, QZ - 4, 27, 34, QZ + 4, BOARDS).ring(18, 35, QZ - 4, 27, 35, QZ + 4, 'spruce_fence')
    # The back arm and its box.
    for z in (QZ - 3, QZ + 3):
        k.truss((0, 26, z), (15, 26, z), 'stripped_spruce_log[axis=x]', h=4, brace='spruce_fence', every=3)
        k.cable((22, 45, z), (1, 29, z), 0.6, 'polished_blackstone_wall')
        k.cable((24, 45, z), (52, 32, z + (2 if z > QZ else -2)), 0.8, 'polished_blackstone_wall')
    for x in range(1, 16, 4):
        k.fill(x, 26, QZ - 3, x, 26, QZ + 3, 'stripped_spruce_log[axis=z]')
    k.fill(1, 26, QZ - 1, 15, 26, QZ + 1, BOARDS)
    for x in (1, 8):
        for z in (QZ - 4, QZ + 4):
            k.fill(x, 14, z, x, 21, z, POST).fill(x, 22, z, x, 25, z, 'iron_chain[axis=y]').set(x, 26, z, 'stripped_spruce_log[axis=z]')
    k.fill(2, 14, QZ - 3, 7, 14, QZ + 3, 'stripped_spruce_log[axis=x]')
    for y in range(15, 21):
        plank = 'spruce_planks' if y % 2 else None
        k.fill(2, y, QZ - 4, 7, y, QZ - 4, plank or 'stripped_spruce_log[axis=x]').fill(2, y, QZ + 4, 7, y, QZ + 4, plank or 'stripped_spruce_log[axis=x]')
        k.fill(1, y, QZ - 3, 1, y, QZ + 3, plank or 'stripped_spruce_log[axis=z]').fill(8, y, QZ - 3, 8, y, QZ + 3, plank or 'stripped_spruce_log[axis=z]')
        k.fill(2, y, QZ - 3, 7, y, QZ + 3, RISER)
    for x, z, h in ((2, QZ - 3, 3), (5, QZ - 2, 2), (3, QZ + 1, 3), (6, QZ + 1, 1)):
        k.fill(x, 21, z, x + 1, 20 + h, z + 2, RISER)
    return k


def quarry_wheel(k):
    """Square, with a bucket on every corner and one on every side."""
    cx, cy, r = 50, 27, 9
    red = {'red_terracotta': 4, 'red_concrete': 3, 'terracotta': 1}
    for z in range(QZ - 2, QZ + 3):
        outer = abs(z - QZ) == 2
        for u in range(-r, r + 1):
            for v in range(-r, r + 1):
                far = max(abs(u), abs(v))
                if far == r or outer and (far == r - 1 or abs(u) < 1 or abs(v) < 1 or abs(u) == abs(v)):
                    k.set(cx + u, cy + v, z, red if far >= r - 1 else 'stripped_dark_oak_wood[axis=y]')
                elif outer and far == 4:
                    k.set(cx + u, cy + v, z, IRON)
    k.fill(cx - 1, cy - 1, QZ - 7, cx + 1, cy + 1, QZ + 7, IRON).fill(cx - 2, cy - 2, QZ - 3, cx + 2, cy + 2, QZ + 3, STEEL)
    for u, v in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)):
        d = r + 1 if u and v else r + 2
        x0, y0, full = cx + u * d - 1, cy + v * d - 1, v > 0 or (v == 0 and u > 0)
        for a in range(3):
            for b in range(3):
                for z in range(QZ - 2, QZ + 3):
                    k.set(x0 + a, y0 + b, z, STEEL)
        # Its mouth looks the way the wheel turns.
        ox, oy = (-v, u) if not (u and v) else ((-v, 0) if u * v > 0 else (0, u))
        for a in range(3):
            for b in range(3):
                if (a - 1) * ox + (b - 1) * oy >= 0 and (b == 1 or a == 1 or (a - 1) * ox + (b - 1) * oy > 0):
                    if (a == 1 and b == 1) or (a - 1) * ox + (b - 1) * oy > 0 and ((a - 1) * oy == 0 and (b - 1) * ox == 0):
                        k.fill(x0 + a, y0 + b, QZ - 1, x0 + a, y0 + b, QZ + 1, RISER if full else 'air')
    # The two arms that hold it up, since the day they lifted it out to have a look.
    for z in (QZ - 5, QZ + 5):
        for x in range(30, 54):
            low, high = 14 + (x - 30) * 0.56, 19 + (x - 30) * 0.5
            for y in (low, high):
                k.set(x, y, z, 'stripped_spruce_log[axis=x]')
            if x % 3 == 0:
                k.fill(x, int(low) + 1, z, x, round(high) - 1, z, POST)
        k.fill(48, 24, z, 53, 30, z, IRON).fill(cx - 1, cy - 1, z, cx + 1, cy + 1, z, STEEL).fill(52, 31, z, 52, 32, z, IRON)
    # A walk up the near one, to where it is greased.
    for x in range(31, 47):
        h = 39 + (x - 31)
        for z in (QZ + 6, QZ + 7):
            k.set(x, h // 2, z, 'spruce_slab[type=%s]' % ('top' if h % 2 else 'bottom'))
        k.set(x, h // 2 - (h % 2 == 0), QZ + 8, 'stripped_spruce_log[axis=x]').set(x, h // 2 + (h % 2), QZ + 8, 'spruce_fence')
        if x % 5 == 1:
            k.set(x, h // 2 + (h % 2) + 1, QZ + 8, LAMP)
    k.fill(47, 26, QZ + 6, 53, 26, QZ + 9, BOARDS).fill(47, 27, QZ + 9, 53, 27, QZ + 9, 'spruce_fence').fill(53, 27, QZ + 6, 53, 27, QZ + 8, 'spruce_fence').fill(47, 27, QZ + 8, 47, 27, QZ + 8, 'spruce_fence')
    for x in (48, 52):
        k.line((x, 25, QZ + 9), (x, 22, QZ + 6), 'stripped_spruce_log[axis=y]')
    k.set(48, 27, QZ + 8, 'cauldron').set(48, 28, QZ + 9, LAMP)
    k.loot(52, 27, QZ + 8, 'north')
    # What it still had in its mouths when it came up.
    for x, z, h in ((47, 21, 2), (50, 23, 3), (53, 20, 2), (56, 23, 1), (51, 19, 1), (45, 24, 1)):
        k.fill(x, 3, z, x + 1, 2 + h, z + 1, RISER)
    return k


def quarry_house(k):
    """The engine house: gears with corners below, four bunks and a table above, and a glass box in front where the wheel is minded."""
    x0, x1, z0, z1 = 14, 30, QZ - 7, QZ + 7
    k.fill(x0, 13, z0, x1, 13, z1, BOARDS)
    for y in range(14, 24):
        k.ring(x0, y, z0, x1, y, z1, TEAL)
    for x in (x0, 19, 25, x1):
        for z in (z0, z1):
            k.fill(x, 13, z, x, 23, z, POST)
    for z in (z0, QZ - 3, QZ + 3, z1):
        for x in (x0, x1):
            k.fill(x, 13, z, x, 23, z, POST)
    for y in (13, 19, 24):
        k.ring(x0 - 1, y, z0 - 1, x1 + 1, y, z1 + 1, 'spruce_slab[type=top]' if y != 24 else 'waxed_oxidized_cut_copper_slab[type=bottom]')
    k.fill(x0 + 1, 14, z0 + 1, x1 - 1, 23, z1 - 1, 'air').fill(x0 + 1, 19, z0 + 1, x1 - 1, 19, z1 - 1, BOARDS)
    k.fill(x0, 24, z0, x1, 24, z1, {'waxed_oxidized_cut_copper': 5, 'waxed_weathered_cut_copper': 2}).fill(x0 + 2, 24, z0 + 2, x1 - 2, 24, z1 - 2, {'gray_concrete': 3, 'gravel': 1})
    for x in (16, 22, 27):
        for z in (z0, z1):
            for y in (15, 21):
                if not (z == z0 and y == 15 and x == 22):
                    k.fill(x, y, z, x + 1, y + 1, z, 'glass_pane')
    for y in (15, 21):
        k.fill(x0, y, QZ - 1, x0, y + 1, QZ + 1, 'glass_pane')
    # In from the rim over a gangway.
    k.air(22, 14, z0, 23, 16, z0).fill(21, 13, 8, 24, 13, z0 - 1, BOARDS).fill(21, 17, z0, 24, 17, z0, 'stripped_spruce_log[axis=x]')
    for x in (21, 24):
        for z in range(8, z0 - 1):
            k.set(x, 14, z, 'spruce_fence')
        k.set(x, 15, 8, LAMP).fill(x, 7, 12, x, 12, 12, POST)
    k.fill(21, 12, 7, 24, 12, 7, 'spruce_stairs[facing=south]').fill(21, 12, 8, 24, 12, 8, 'spruce_planks')

    # Below: gears with corners, a boiler, the shaft to the front.
    def gear(cx, cy, z, r, tilt=False):
        for u in range(-r, r + 1):
            for v in range(-r, r + 1):
                far = abs(u) + abs(v) if tilt else max(abs(u), abs(v))
                if far <= r and (far >= r - 1 or u == 0 or v == 0) and k.empty(cx + u, cy + v, z):
                    k.set(cx + u, cy + v, z, STEEL if far >= r - 1 else IRON)
    gear(27, 16, QZ + 2, 2)
    gear(24, 16, QZ + 2, 2, tilt=True)
    k.fill(27, 16, QZ - 3, 27, 16, QZ + 4, IRON).fill(24, 16, QZ + 1, 24, 16, QZ + 4, IRON).fill(28, 16, QZ - 3, 29, 16, QZ - 3, IRON)
    k.fill(27, 14, QZ + 4, 27, 15, QZ + 4, POST).fill(24, 14, QZ + 4, 24, 15, QZ + 4, POST).fill(27, 14, QZ - 3, 27, 15, QZ - 3, POST)
    k.tank(17, QZ + 4, 14, 4, 2, {'waxed_exposed_cut_copper': 2, 'waxed_cut_copper': 2}, band='waxed_oxidized_cut_copper')
    k.set(17, 14, QZ + 1, 'blast_furnace[facing=north,lit=true]').fill(15, 14, QZ + 1, 16, 14, QZ + 2, 'coal_block').set(15, 15, QZ + 2, 'coal_block')
    k.fill(17, 18, QZ + 4, 17, 30, QZ + 4, 'deepslate_brick_wall').set(17, 31, QZ + 4, 'campfire[lit=true]')
    k.fill(27, 14, z0 + 1, 29, 14, z0 + 1, 'spruce_planks').set(28, 15, z0 + 1, LAMP).set(29, 15, z0 + 1, 'decorated_pot').set(26, 14, z0 + 1, 'smithing_table').set(25, 14, z0 + 1, 'grindstone[face=floor,facing=south]')
    k.set(20, 18, QZ - 1, HANG).set(28, 18, QZ, HANG)
    k.flight(16, 14, z0 + 2, 'south', 6, 2, 'spruce_stairs', under='spruce_planks')
    # Above.
    for x in (20, 26):
        k.set(x, 20, z0 + 1, 'cyan_bed[facing=east,part=foot]').set(x + 1, 20, z0 + 1, 'cyan_bed[facing=east,part=head]').set(x + 2, 20, z0 + 1, 'barrel[facing=up]')
        k.set(x, 20, z1 - 1, 'orange_bed[facing=east,part=foot]').set(x + 1, 20, z1 - 1, 'orange_bed[facing=east,part=head]').set(x + 2, 20, z1 - 1, 'barrel[facing=up]')
    laid(k, 21, 20, QZ, 4, 2, 'spruce', 'spruce_stairs', 'cp.ce.cc')
    k.set(19, 20, z1 - 1, 'smoker[facing=north,lit=true]').set(18, 20, z1 - 1, 'cauldron').set(23, 23, QZ, HANG).set(28, 23, QZ, HANG)
    k.loot(29, 20, z1 - 1, 'west', kind='barrel')
    k.fill(17, 20, z0 + 2, 17, 20, z0 + 6, 'spruce_fence').air(15, 20, z0 + 2, 16, 23, z0 + 8)
    # Out on the roof and up the mast.
    k.ladder(15, QZ + 5, 20, 24, 'east').air(15, 25, QZ + 5, 16, 27, QZ + 5)
    k.fill(19, 25, QZ - 1, 19, 34, QZ - 1, POST).ladder(20, QZ - 1, 25, 34, 'east').air(20, 35, QZ - 1, 21, 37, QZ - 1)
    # The glass box in front of it.
    k.air(x1, 20, QZ, x1, 22, QZ + 1)
    k.fill(31, 19, QZ - 3, 35, 19, QZ + 3, BOARDS).fill(31, 24, QZ - 4, 36, 24, QZ + 4, 'waxed_oxidized_cut_copper').fill(35, 18, QZ - 4, 35, 18, QZ + 4, 'stripped_spruce_log[axis=z]').fill(32, 18, QZ - 4, 32, 18, QZ + 4, 'stripped_spruce_log[axis=z]')
    for y in range(20, 24):
        k.ring(31, y, QZ - 3, 35, y, QZ + 3, 'glass_pane' if y in (21, 22) else TEAL)
        for x in (31, 35):
            for z in (QZ - 3, QZ + 3):
                k.set(x, y, z, POST)
    k.air(32, 20, QZ - 2, 34, 23, QZ + 2).air(31, 20, QZ, 31, 22, QZ + 1)
    k.fill(34, 20, QZ - 1, 34, 20, QZ + 1, 'deepslate_tile_stairs[facing=east]')
    k.set(34, 20, QZ + 2, 'redstone_lamp[lit=true]').set(33, 20, QZ, 'spruce_stairs[facing=west]')
    k.set(32, 20, QZ - 2, 'barrel[facing=up]').set(32, 21, QZ - 2, 'candle[candles=1,lit=true]')
    k.note(32, 20, QZ + 2, 'Minding the Wheel', 'Four corners to a turn. Hold on to something at each.', 'Lifted it out on Thursday to see why it knocks.\n\nIt is square. It says wheel on the papers.',
           'The hole it made is round. We measured it twice and told nobody.', facing='north')
    k.air(x1, 20, QZ + 5, x1, 22, QZ + 6).set(x1, 23, QZ + 5, POST)
    return k


def quarry_belt(k):
    """What comes off the wheel goes out over the rim and lies down in a stack by itself."""
    def level(z):
        return 18 + (16 - z) * 0.45
    for z in range(QZ - 6, 3, -1):
        y = level(z)
        for x in (38, 39, 40):
            k.set(x, int(y), z, 'black_concrete' if int(y * 2) % 2 else 'blackstone_slab[type=bottom]')
        for x in (37, 41):
            k.set(x, int(y), z, 'stripped_spruce_log[axis=z]')
        if z % 4 == 3:
            k.fill(38, int(y) + 1, z, 39, int(y) + 2, z + 1, RISER)
    for z in (14, 9, 5):
        for x in (37, 41):
            y0 = next((y for y in range(20, 0, -1) if y < int(level(z)) and not k.empty(x, y, z)), TOP)
            k.fill(x, y0 + 1, z, x, int(level(z)) - 1, z, POST)
        k.fill(37, 14, z, 41, 14, z, 'stripped_spruce_log[axis=x]')
    k.fill(37, 18, QZ - 6, 41, 18, QZ - 3, STEEL).fill(37, 19, QZ - 6, 37, 19, QZ - 3, STEEL).fill(41, 19, QZ - 6, 41, 19, QZ - 3, STEEL)
    for i, j, n in ((0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (0, 1, 0), (1, 1, 0), (3, 1, 0), (0, 0, 1), (1, 0, 1), (2, 0, 1), (1, 0, 2)):
        x, z, y = 32 + i * 3 + (n % 2), j * 3, 12 + n * 3
        k.fill(x, y, z, x + 2, y + 2, z + 2, RISER if (i + j + n) % 2 else {'smooth_sandstone': 1, 'cut_sandstone': 1})
    for x, z in ((46, 2), (49, 5)):
        k.fill(x, 12, z, x + 1, 13, z + 1, RISER)
    return k


def quarry_cave(k):
    """A crack behind bench nine, where somebody felt the floor tilt."""
    room = {(x, y, z) for x in range(34, 48) for z in range(2, 11) for y in range(3, 10)
            if ((x - 41) / 7.2) ** 2 + ((z - 6) / 4.4) ** 2 + (max(0, y - 5) / 4.2) ** 2 < 1 + 0.12 * math.sin(x * 1.7 + z * 2.1 + y)}
    for x, y, z in room:
        k.set(x, y, z, 'air')
    k.air(45, 3, 9, 46, 5, 13).air(44, 3, 9, 46, 4, 11)
    for x, y, z in sorted(room):
        rise = max(0, min(7, 44 - x))
        full = rise // 2
        if y - 3 < full:
            k.set(x, y, z, {'smooth_sandstone': 2, 'cc:riserstone': 1})
        elif y - 3 == full and rise % 2:
            k.set(x, y, z, 'smooth_sandstone_slab[type=bottom]')
        elif y - 3 < full + 3:
            k.set(x, y, z, 'air')
    k.set(45, 3, 9, LAMP)
    return k


def quarry_things(k):
    # At the end of the cave, at the top of all the slope there is.
    y = 6
    k.set(36, y, 5, 'candle[candles=3,lit=true]').set(36, y, 7, 'candle[candles=2,lit=true]')
    k.loot(35, y, 6, 'east')
    k.note(38, y, 4, 'It Tilts', 'It does. Three and a half down in seven along.', 'I have not told the others. They would dig it out to see how it works.', facing='south')
    k.note(45, 3, QZ - 8, 'Shift Log', 'Bench one. Down seven. Flat at the bottom.', 'Bench four. Down nine. Flat.', 'Bench nine. Down six. Flat. Water coming in, flat.\n\nWe are going to stop.',
           'Not stopping. Ollen thinks he felt the floor tilt.', facing='south')
    # Up on the rim: tents as square as they could fold them, and what a shift leaves lying.
    for x, z, colour in ((2, 1, 'orange'), (12, 1, 'light_gray')):
        for i in range(6):
            for j in range(5):
                edge = i in (0, 5) or j in (0, 4)
                cloth = colour + '_wool' if (i + j) % 2 else 'white_wool'
                for yy in range(12, 15):
                    if edge and not (j == 4 and i in (2, 3)):
                        k.set(x + i, yy, z + j, POST if i in (0, 5) and j in (0, 4) else cloth)
                k.set(x + i, 15, z + j, cloth)
        k.ring(x, 16, z, x + 5, 16, z + 4, 'white_wool_slab[type=bottom]').fill(x + 1, 15, z + 5, x + 4, 15, z + 5, colour + '_wool_slab[type=bottom]').fill(x + 1, 12, z + 5, x + 1, 14, z + 5, 'spruce_fence').fill(x + 4, 12, z + 5, x + 4, 14, z + 5, 'spruce_fence')
        k.set(x + 1, 12, z + 1, 'brown_bed[facing=north,part=head]').set(x + 1, 12, z + 2, 'brown_bed[facing=north,part=foot]').set(x + 4, 12, z + 1, 'barrel[facing=up]').set(x + 4, 13, z + 1, LAMP).set(x + 4, 12, z + 2, 'spruce_stairs[facing=east]')
    k.bench(28, 12, 41, 'north', 3).bench(35, 12, 41, 'north', 3)
    umbrella(k, 32, 12, 43, 3, 3, 'orange_wool', 'white_wool')
    k.set(32, 12, 42, 'barrel[facing=up]').set(26, 12, 41, 'spruce_fence').set(26, 13, 41, LAMP)
    k.crates(20, 12, 40, 6, spread=2)
    cart(k, 12, 12, 40, 'east', 'spruce', ['cc:riserstone', 'gravel'])
    k.set(56, 12, 6, 'cauldron').set(57, 12, 6, 'barrel[facing=up]').staff(2, 12, 14, 5).staff(2, 12, 30, 5, light=True)
    k.scatter(0, 0, 67, 47, 12, {'short_grass': 6, 'dandelion': 1}, 0.12, ('grass_block',))
    return k


# the slope

SZ, FOOT, HEAD = 22, 27, 56
WHITE = {'smooth_quartz': 4, 'white_concrete': 3, 'calcite': 1}
RED = {'red_concrete': 5, 'red_terracotta': 2}
PLASTER = {'calcite': 4, 'diorite': 1, 'white_terracotta': 1}
PIN = (2.2, 2.6, 3.0, 3.3, 3.4, 3.3, 3.0, 2.6, 2.1, 1.7, 1.45, 1.5, 1.9, 2.2, 2.0, 1.3)
PINS = ((7, 10), (7, 22), (7, 34), (14, 16), (14, 28), (21, 22))


def lane(x):
    """The block and whether it is a half one: the lane climbs one in two from FOOT to HEAD."""
    i = x - FOOT + 1
    return (i - 1) // 2 + 1, i % 2 == 1


def plank(z):
    return 'oak' if (z - SZ) % 5 == 0 else 'birch'


def skittle(k, x, y, z, way=(0, 1, 0), hollow=False):
    """A skittle sixteen high whose foot has its middle at x, y, z and that points along way."""
    n = math.sqrt(sum(v * v for v in way))
    ux, uy, uz = (v / n for v in way)
    out = set()
    for a in range(-17, 18):
        for b in range(-4, 18):
            for c in range(-17, 18):
                h = a * ux + b * uy + c * uz
                if not -0.5 <= h < 15.5 or y + b < 1:
                    continue
                d = math.sqrt(max(0, a * a + b * b + c * c - h * h))
                i = max(0, min(15, int(h + 0.5)))
                if d <= PIN[i] + 0.05:
                    out.add((x + a, y + b, z + c))
                    if hollow and d < PIN[i] - 0.95 and 1 <= i <= 7:
                        k.set(x + a, y + b, z + c, 'air')
                    else:
                        k.set(x + a, y + b, z + c, RED if i in (9, 10, 11) else 'stripped_spruce_wood[axis=y]' if i == 0 else WHITE)
    return out


def the_slope(c):
    k = Works(c.build('steps_the_slope', (75, 45, 45), 'in a land where nothing leans nothing rolls, so the crew built one slope by hand, put a ball thirteen blocks across at the top of it and six skittles at the foot. Rolling was on Saturdays. '
                      'The ball is still up there on its chock with a chair inside it'))
    slope_yard(k)
    slope_stands(k)
    slope_lane(k)
    slope_tower(k)
    slope_rooms(k)
    slope_ball(k)
    slope_gate(k)
    slope_skittles(k)
    slope_things(k)
    return finish(k)


def slope_yard(k):
    """The deck under the skittles widens like a fan, and hay lies behind it for the ball to stop in."""
    for x in range(4, FOOT):
        half = 5 + (FOOT - 1 - x) * 0.52
        for z in range(k.b.size[2]):
            d = abs(z - SZ)
            if d <= half:
                k.set(x, 0, z, plank(z) + '_planks')
            elif d <= half + 1.2:
                k.set(x, 0, z, 'stripped_spruce_log[axis=x]')
    for x, z in PINS:
        k.ring3(x, 0, z, 3.0, 'spruce_planks')
    for z in range(8, 37, 2):
        d = abs(z + 0.5 - SZ)
        for x in range(0, 3):
            high = (5, 4, 2)[x] - (2 if d > 12 else 0) + k.rng.choice((0, 0, 1, -1))
            if d < 6:
                high -= int((6 - d) * (0.5 + 0.3 * x))
            if high > 0:
                k.fill(x, 1, z, x, high, z + 1, 'hay_block[axis=%s]' % k.rng.choice('xz'))
    for x, z in ((4, 26), (3, 18), (5, 17), (4, 30), (1, 5), (2, 38), (3, 38)):
        k.set(x, 1, z, 'hay_block[axis=x]')
    return k


def slope_stands(k):
    """Seats in steps, which is what this land is good at. The north one has a cloth over it, the south one carries the score."""
    for s, z0 in ((-1, 11), (1, 33)):
        for n in range(5):
            for j in range(2):
                z = z0 + s * (2 * n + j)
                k.fill(30, 0, z, 47, n, z, RISER).fill(30, n + 1, z, 47, n + 1, z, KERB if j == 0 else 'smooth_sandstone')
                if n and j == 0:
                    for x in range(31, 47):
                        if k.rng.random() < 0.3:
                            k.set(x, n + 2, z + s, k.rng.choice(('red_carpet', 'white_carpet', 'red_carpet', 'orange_carpet')))
            k.fill(30, n + 2, z0 + s * 2 * n, 30, n + 2, z0 + s * (2 * n + 1), 'spruce_fence').fill(47, n + 2, z0 + s * 2 * n, 47, n + 2, z0 + s * (2 * n + 1), 'spruce_fence')
        back = z0 + s * 9
        for x in range(32, 46, 4):
            k.fill(x, 1, back, x + 2, 3, back, 'air').fill(x, 1, back - s, x + 2, 3, back - s, 'spruce_planks')
            k.set(x + k.rng.randint(0, 2), 1, back, k.rng.choice(('barrel[facing=up]', 'hay_block', 'decorated_pot', 'composter')))
    for x in (30, 36, 41, 47):
        k.fill(x, 7, 2, x, 12, 2, POST)
        if x in (30, 47):
            k.fill(x, 5, 6, x, 11, 6, POST)
    for x in range(29, 49):
        cloth = 'red' if (x // 2) % 2 else 'white'
        for z in range(0, 10):
            step = z // 3 if z < 9 else 2
            k.set(x, 13 - step, z, cloth + '_wool')
        k.set(x, 10, 10, cloth + '_wool_slab[type=top]').set(x, 12, 0, cloth + '_wool_slab[type=top]')
    for x in (30, 47):
        k.fill(x, 12, 1, x, 12, 5, 'stripped_spruce_log[axis=z]').fill(x, 11, 5, x, 11, 6, 'stripped_spruce_log[axis=z]').fill(x, 10, 7, x, 10, 9, 'stripped_spruce_log[axis=z]')
    # The score, after eleven Saturdays.
    for x in (30, 36, 42, 48):
        k.fill(x, 1, 43, x, 15, 43, POST)
    k.fill(28, 9, 43, 49, 15, 43, 'dark_oak_planks').fill(29, 10, 42, 48, 14, 42, 'black_concrete')
    letters(k, 48, 10, 42, 'LEVEL', WHITE, 'north', back='black_concrete')
    k.fill(28, 9, 42, 49, 9, 42, 'stripped_spruce_log[axis=x]').fill(28, 15, 42, 49, 15, 42, 'stripped_spruce_log[axis=x]').fill(28, 10, 42, 28, 14, 42, POST).fill(49, 10, 42, 49, 14, 42, POST)
    for x in range(29, 49, 4):
        k.set(x, 16, 43, LAMP)
    for x in range(28, 50, 3):
        k.fill(x, 9, 44, x, 15, 44, 'stripped_spruce_wood[axis=y]')
    k.fill(28, 12, 44, 49, 12, 44, 'stripped_spruce_wood[axis=x]')
    return k


def slope_lane(k):
    """A lane of planks on bents of timber, with a gutter and a kerb on both sides."""
    for x in range(FOOT, HEAD + 1):
        y, half = lane(x)
        for z in range(SZ - 5, SZ + 6):
            wood = 'spruce' if x % 10 == 3 and abs(z - SZ) in (0, 3) or x % 10 == 4 and abs(z - SZ) in (1, 4) else plank(z)
            k.set(x, y, z, wood + ('_slab[type=bottom]' if half else '_planks'))
            if y > 1:
                k.set(x, y - 1, z, 'stripped_spruce_log[axis=z]' if x % 4 == 3 else 'spruce_planks')
        for s in (-6, 6):
            k.set(x, y, SZ + s, 'polished_blackstone_slab[type=bottom]').set(x, max(0, y - 1), SZ + s, 'polished_blackstone')
        for s in (-7, 7):
            k.set(x, y, SZ + s, 'stripped_spruce_log[axis=x]').set(x, max(0, y - 1), SZ + s, 'stripped_spruce_log[axis=x]')
            k.set(x, y + 1, SZ + s, 'spruce_fence')
            if x % 6 == 1:
                k.set(x, y + 2, SZ + s, LAMP)
    for x in (31, 35, 39):
        y = lane(x)[0] - 1
        for z in (SZ - 7, SZ - 3, SZ + 3, SZ + 7):
            k.fill(x, 1, z, x, y - 1, z, POST).set(x, 0, z, KERB)
        if y > 4:
            for s in (-1, 1):
                k.line((x, 1, SZ + 7 * s), (x, y - 1, SZ + 3 * s), 'spruce_fence', 0)
    return k


def slope_tower(k):
    """The high end stands on a workshop with a plinth of cut stone and a timber frame over it."""
    x0, x1, z0, z1 = 57, 71, 9, 35
    k.fill(43, 0, SZ - 6, x0, 0, SZ + 6, BOARDS).fill(x0, 0, z0, x1, 0, z1, BOARDS).ring(x0 - 1, 0, z0 - 1, x1 + 1, 0, z1 + 1, KERB)
    # The part under the lane.
    for x in range(43, x0):
        top = lane(x)[0] - 2
        for z in (SZ - 7, SZ + 7):
            for y in range(1, top + 1):
                k.set(x, y, z, POST if x in (43, 47, 51, 55) else RISER if y < 3 else KERB if y == 3 else PLASTER)
        k.air(x, 1, SZ - 6, x, top - (1 if x % 4 == 3 else 0), SZ + 6)
    for x in (45, 49, 53):
        for z in (SZ - 7, SZ + 7):
            k.fill(x, 4, z, x, 5 + (x - 45) // 4, z, 'glass_pane')
    for z in range(SZ - 7, SZ + 8):
        for y in range(1, lane(43)[0] - 1):
            if abs(z - SZ) > 3:
                k.set(43, y, z, POST if abs(z - SZ) in (4, 7) else RISER if y < 3 else PLASTER)
    k.fill(43, lane(43)[0] - 2, SZ - 4, 43, lane(43)[0] - 2, SZ + 4, 'stripped_spruce_log[axis=z]')
    # The tower.
    for y in range(1, 15):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    post = x in (x0, x1) and z in (z0, 14, 18, 26, 30, z1) or z in (z0, z1) and x in (x0, 61, 67, x1)
                    k.set(x, y, z, POST if post else 'stripped_spruce_log[axis=%s]' % ('z' if x in (x0, x1) else 'x') if y in (8, 14) else RISER if y < 4 else KERB if y == 4 else PLASTER)
                else:
                    k.set(x, y, z, BOARDS if y == 8 else 'air')
    for x in (x0 - 1, x1 + 1):
        for z in (z0, 14, 30, z1):
            k.fill(x, 1, z, x, 4, z, RISER).set(x, 5, z, KERB)
    for z in (z0 - 1, z1 + 1):
        for x in (x0, 61, 67, x1):
            k.fill(x, 1, z, x, 4, z, RISER).set(x, 5, z, KERB)
    # Braces in the frame.
    for z in (z0, z1):
        for a, b in ((58, 60), (70, 68)):
            k.line((a, 9, z), (b, 13, z), 'stripped_spruce_wood[axis=y]', 0)
    for x in (x0, x1):
        for a, b in ((10, 13), (34, 31)):
            k.line((x, 9, a), (x, 13, b), 'stripped_spruce_wood[axis=y]', 0)
    k.air(x0, 1, SZ - 6, x0, 13, SZ + 6).air(x0 + 1, 8, SZ - 5, x0 + 1, 8, SZ + 5).fill(x0 + 2, 9, SZ - 5, x0 + 2, 9, SZ + 5, 'spruce_fence').fill(x0 + 1, 9, SZ - 6, x0 + 1, 9, SZ - 6, 'spruce_fence').fill(x0 + 1, 9, SZ + 6, x0 + 1, 9, SZ + 6, 'spruce_fence')
    k.fill(x0, 8, SZ - 6, x0, 8, SZ - 6, 'stripped_spruce_log[axis=z]').fill(x0, 8, SZ + 6, x0, 8, SZ + 6, 'stripped_spruce_log[axis=z]')
    # Windows and the two doors.
    for z, out in ((z0, 'north'), (z1, 'south')):
        for x in (64, ):
            k.window(x, 2 if z == z1 else 5, z, out, 3, 2, 'glass_pane', 'spruce_slab[type=top]', 'spruce_stairs')
            k.window(x, 10, z, out, 3, 3, 'glass_pane', 'spruce_slab[type=top]', 'spruce_stairs', box='red_tulip')
    for z in (12, 32):
        k.window(x0, 10, z, 'west', 1, 3, 'glass_pane', 'spruce_slab[type=top]', 'spruce_stairs').window(x0, 5, z, 'west', 1, 2, 'glass_pane')
        k.window(x1, 10, z, 'east', 1, 3, 'glass_pane', 'spruce_slab[type=top]', 'spruce_stairs')
    for z in (16, 28):
        k.window(x1, 10, z, 'east', 1, 3, 'glass_pane', 'spruce_slab[type=top]', 'spruce_stairs').window(x1, 2, z, 'east', 1, 2, 'glass_pane')
    k.window(x1, 10, SZ, 'east', 3, 3, 'glass_pane', 'spruce_slab[type=top]', 'spruce_stairs')
    k.air(x1, 1, SZ - 1, x1, 4, SZ + 1).fill(x1, 5, SZ - 2, x1, 5, SZ + 2, 'stripped_spruce_log[axis=z]').fill(x1, 1, SZ - 2, x1, 4, SZ - 2, POST).fill(x1, 1, SZ + 2, x1, 4, SZ + 2, POST)
    k.fill(x1 + 1, 5, SZ - 2, x1 + 2, 5, SZ + 2, 'red_wool_slab[type=bottom]').set(x1 + 1, 4, SZ - 2, HANG).set(x1 + 1, 5, SZ - 2, 'spruce_planks')
    # The landing.
    k.fill(x0, 15, z0 - 1, x1 + 2, 15, z1 + 1, BOARDS).ring(x0 - 1, 15, z0 - 2, x1 + 2, 15, z1 + 2, 'stripped_spruce_log[axis=x]')
    k.fill(x0 - 1, 15, z0 - 1, x0 - 1, 15, SZ - 8, BOARDS).fill(x0 - 1, 15, SZ + 8, x0 - 1, 15, z1 + 1, BOARDS)
    for x in range(x0 - 1, x1 + 2, 3):
        k.set(x, 14, z0 - 1, 'spruce_stairs[facing=south,half=top]').set(x, 14, z1 + 1, 'spruce_stairs[facing=north,half=top]')
    k.rail(((x0 - 1, SZ - 7), (x0 - 1, z0 - 2), (x1 + 2, z0 - 2), (x1 + 2, z1 + 2), (x0 - 1, z1 + 2), (x0 - 1, SZ + 7)), 16, 'spruce_fence')
    for x in (x0 - 1, x1 + 2):
        for z in (z0 - 2, z1 + 2):
            k.fill(x, 16, z, x, 17, z, POST).set(x, 18, z, LAMP)
    # Up inside: one stair along the north wall, the next along the south wall.
    k.flight(59, 1, z0 + 1, 'east', 8, 2, 'spruce_stairs').fill(59, 9, z0 + 3, 65, 9, z0 + 3, 'spruce_fence')
    k.flight(59, 9, z1 - 2, 'east', 7, 2, 'spruce_stairs').fill(58, 16, z1 - 3, 64, 16, z1 - 3, 'spruce_fence').fill(58, 16, z1 - 2, 58, 16, z1 - 1, 'spruce_fence')
    return k


def slope_rooms(k):
    """Below they turned skittles. Above somebody slept, and the prizes are kept."""
    # A skittle half turned: round as far as the tool has got, square where it has not.
    cy = 5
    for x in range(43, 60):
        h = 58 - x
        if 0 <= h <= 14:
            r = PIN[h]
            for y in range(cy - 3, cy + 4):
                for z in range(SZ - 3, SZ + 4):
                    if h < 6 or math.hypot(y - cy, z - SZ) <= r + 0.05:
                        k.set(x, y, z, 'birch_log[axis=x]' if h < 6 else {'stripped_birch_log[axis=x]': 1})
    k.fill(59, cy, SZ, 61, cy, SZ, 'iron_block').wheel(61, cy, SZ, 3.4, 'x', 'spruce_planks', 'spruce_fence', 'iron_block')
    k.fill(60, 1, SZ - 1, 60, 3, SZ - 1, POST).fill(60, 1, SZ + 1, 60, 3, SZ + 1, POST).fill(60, 4, SZ - 1, 60, 4, SZ + 1, 'stripped_spruce_log[axis=z]')
    k.fill(43 + 1, 1, SZ, 44, 4, SZ, POST).set(44, 5, SZ, 'iron_block').set(44, 1, SZ - 1, 'spruce_stairs[facing=south]').set(44, 1, SZ + 1, 'spruce_stairs[facing=north]')
    k.fill(47, 1, SZ + 4, 57, 1, SZ + 4, 'spruce_planks').fill(47, 2, SZ + 4, 57, 2, SZ + 4, 'iron_trapdoor[half=bottom,open=false]').fill(52, 2, SZ + 4, 53, 2, SZ + 4, 'anvil[facing=east]').set(52, 3, SZ + 4, 'lever[face=floor,facing=north]')
    for x in range(45, 60):
        for z in range(SZ - 4, SZ + 4):
            if k.empty(x, 1, z) and k.rng.random() < 0.5:
                k.set(x, 1, z, k.rng.choice(('birch_slab[type=bottom]', 'yellow_carpet', 'white_carpet', 'birch_slab[type=bottom]')))
    # Paint, tools and the wood that is next.
    k.fill(59, 1, 33, 61, 1, 33, 'spruce_planks').set(59, 2, 33, 'red_concrete_powder').set(60, 2, 33, 'white_concrete_powder').set(61, 2, 33, 'decorated_pot').set(58, 1, 33, 'cauldron')
    k.fill(68, 1, 10, 70, 2, 12, 'birch_log[axis=x]').fill(68, 3, 10, 70, 3, 11, 'birch_log[axis=x]').fill(69, 1, 33, 70, 2, 34, 'birch_log[axis=z]')
    k.set(70, 1, 30, 'smithing_table').set(70, 1, 31, 'crafting_table').set(70, 1, 29, 'stonecutter[facing=west]').set(70, 2, 31, LAMP).set(65, 1, 34, 'loom[facing=north]').set(64, 1, 34, 'barrel[facing=up]')
    k.loot(70, 1, 15, 'west', kind='barrel')
    for x, y, z in ((49, 7, 18), (55, 10, 26), (64, 7, 16), (64, 7, 28), (69, 7, SZ)):
        while k.empty(x, y + 1, z) and y < 13:
            y += 1
        k.set(x, y, z, HANG)
    # Above: the watchman to the north, the prizes to the south.
    k.bed(69, 9, 12, 'north', 'red').set(70, 9, 11, 'barrel[facing=up]').set(70, 10, 11, 'candle[candles=2,lit=true]')
    k.stove(70, 9, 14, 'west').set(70, 9, 15, 'cauldron').set(68, 9, 16, 'spruce_stairs[facing=south]').set(68, 9, 17, 'spruce_slab[type=top]').set(68, 10, 17, 'candle[candles=1,lit=true]')
    k.fill(70, 9, 18, 70, 11, 20, 'chiseled_bookshelf[facing=west]').set(70, 9, 19, 'barrel[facing=west]')
    k.set(60, 9, 14, 'spruce_stairs[facing=east]').set(61, 9, 14, 'spruce_slab[type=top]').set(61, 10, 14, 'flower_pot')
    k.fill(68, 9, 26, 70, 9, 26, 'spruce_planks').fill(70, 9, 24, 70, 9, 28, 'spruce_planks').set(70, 10, 24, 'decorated_pot').set(70, 10, 26, 'gold_block').set(70, 11, 26, 'bell[attachment=floor,facing=west]').set(70, 10, 28, 'decorated_pot').set(68, 10, 26, 'cake')
    k.set(70, 10, 25, 'red_candle[candles=1,lit=true]').set(70, 10, 27, 'red_candle[candles=1,lit=true]')
    k.loot(70, 9, 31, 'west')
    k.set(63, 13, 16, HANG).set(68, 13, 30, HANG).set(68, 13, SZ, HANG).set(61, 13, 30, HANG)
    k.rug(61, 25, 66, 30, 9, 'red', 'white')
    return k


def slope_ball(k):
    """The one round thing in the land, with a room in it that nobody was told about."""
    cx, cy = 64, 22
    for x in range(cx - 7, cx + 8):
        for y in range(cy - 7, cy + 8):
            for z in range(SZ - 7, SZ + 8):
                d = math.dist((x, y, z), (cx, cy, SZ))
                if d > 6.45:
                    continue
                band = abs((y - cy) * 0.8 + (x - cx) * 0.6)
                if d > 5.45:
                    k.set(x, y, z, WHITE if band < 1.6 else RED)
                elif d > 4.5:
                    k.set(x, y, z, k.rng.choice(('white_wool', 'white_wool', 'pink_wool', 'light_gray_wool')))
                else:
                    k.set(x, y, z, 'air')
    k.disc(cx, 18, SZ, 3.4, {'pink_wool': 2, 'white_wool': 3})
    k.fill(cx - 6, 21, SZ, cx - 6, 21, SZ, 'black_stained_glass').set(cx - 6, 22, SZ, 'black_stained_glass').air(cx - 5, 21, SZ, cx - 5, 22, SZ)
    # The cupboard under it with the ladder in.
    k.ring(63, 9, SZ - 1, 66, 9, SZ + 1, 'spruce_planks')
    for y in range(9, 15):
        k.ring(63, y, SZ - 1, 66, y, SZ + 1, 'spruce_planks')
    for z, out in ((SZ - 1, 'north'), (SZ + 1, 'south')):
        k.fill(64, 10, z, 65, 12, z, 'bookshelf')
    k.air(64, 9, SZ, 65, 14, SZ).door(66, 9, SZ, 'east', 'spruce_door').set(65, 14, SZ, HANG)
    k.fill(63, 9, SZ, 63, 18, SZ, 'spruce_planks')
    k.air(cx, 15, SZ, cx, 18, SZ).ladder(cx, SZ, 9, 18, 'east')
    # A chair with straps, for whoever goes along.
    k.set(66, 19, SZ, 'red_wool_stairs[facing=east]').set(66, 19, SZ - 1, 'spruce_trapdoor[facing=north,half=bottom,open=true]').set(66, 19, SZ + 1, 'spruce_trapdoor[facing=south,half=bottom,open=true]')
    for z in (SZ - 1, SZ + 1):
        k.set(67, 19, z, 'pink_wool').fill(67, 20, z, 67, 24, z, 'iron_chain[axis=y]')
    k.set(67, 19, SZ, 'pink_wool').set(64, 25, SZ, HANG).set(64, 26, SZ, 'white_wool')
    k.loot(64, 19, SZ + 3, 'north')
    k.note(64, 19, SZ - 3, 'Ollen Asks', 'Asked to ride in it. Was told no.', 'Asked again. Was told it has no brakes.\n\nThat is why I am asking.', 'Put the chair in on Thursday night. They never look in here.',
           'Saturday. Strapped in at half past two.\n\nIt is very quiet out there.', facing='south')
    # The chock, and the winch that brings the ball back up.
    for z in range(SZ - 2, SZ + 3):
        k.set(58, 16, z, BLACK if z % 2 else YELLOW).set(59, 16, z, BLACK if z % 2 else YELLOW).set(59, 17, z, YELLOW if z % 2 else BLACK)
    k.fill(58, 16, SZ + 3, 58, 16, SZ + 8, 'iron_chain[axis=z]').set(58, 16, SZ + 9, 'spruce_planks').set(58, 17, SZ + 9, 'lever[face=floor,facing=west]')
    for z in (SZ - 4, SZ + 4):
        k.fill(71, 16, z, 71, 18, z, POST).set(72, 16, z, 'spruce_stairs[facing=west]')
    k.fill(71, 17, SZ - 3, 71, 17, SZ + 3, 'stripped_oak_log[axis=z]')
    for z in range(SZ - 2, SZ + 3):
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k.set(71 + a, 17 + b, z, 'brown_wool')
    k.set(70, 18, SZ, 'brown_wool').set(70, 19, SZ, 'iron_chain[axis=x]')
    return k


def slope_gate(k):
    """The frame over the ball, with the pulley and the name in lights."""
    legs = ((58, 10), (58, 34), (70, 10), (70, 34))
    for x, z in legs:
        k.fill(x, 16, z, x, 35, z, POST).fill(x - 1, 16, z, x + 1, 16, z, 'stripped_spruce_log[axis=x]')
    for z in (10, 34):
        for y in (21, 28, 35):
            k.fill(59, y, z, 69, y, z, 'stripped_spruce_log[axis=x]')
        for y in (22, 29):
            for i in range(3):
                for x, d in ((59, 1), (69, -1)):
                    k.fill(x + d * i, y + 3 + i, z, x + d * i, min(y + 4 + i, 34), z, 'stripped_spruce_wood[axis=y]')
    for x in (58, 64, 70):
        k.fill(x, 35, 9, x, 35, 35, 'stripped_spruce_log[axis=z]')
        if x != 58:
            k.fill(x, 36, 9, x, 36, 35, 'spruce_slab[type=bottom]')
    for z in (15, 29):
        k.line((58, 35, z), (58, 31, z + (5 if z > SZ else -5)), 'stripped_spruce_wood[axis=y]', 0)
    k.fill(63, 33, SZ - 1, 65, 34, SZ + 1, 'polished_blackstone').set(64, 34, SZ, 'iron_block').fill(64, 29, SZ, 64, 32, SZ, 'iron_chain[axis=y]').set(64, 29, SZ, 'iron_block')
    # The name.
    k.fill(57, 36, 11, 57, 42, 33, {'dark_oak_planks': 1}).fill(56, 37, 12, 56, 41, 32, RED)
    letters(k, 56, 37, 13, 'SLOPE', WHITE, 'west', back='red_concrete')
    for z in range(11, 34):
        for y in (36, 42):
            k.set(56, y, z, 'ochre_froglight' if z % 2 else 'stripped_spruce_log[axis=z]')
    for y in range(37, 42):
        for z in (11, 33):
            k.set(56, y, z, 'ochre_froglight' if y % 2 else POST)
    for z in (13, 19, 25, 31):
        k.line((58, 41, z), (62, 36, z), 'spruce_fence', 0)
        k.fill(58, 36, z, 58, 41, z, POST)
    for z, one, two in ((10, 'red', 'white'), (34, 'white', 'red')):
        k.fill(70, 36, z, 70, 42, z, 'spruce_fence').fill(71, 41, z, 73, 41, z, one + '_wool').fill(71, 42, z, 74, 42, z, two + '_wool').fill(71, 40, z, 72, 40, z, two + '_wool')
    return k


def slope_skittles(k):
    """Four are up, one leans on the next and the first one lies where it rolled to, with a bed in it."""
    skittle(k, 14, 2, 28, (-0.42, 1.0, 0.36))
    for x, z in ((7, 10), (7, 22), (14, 16)):
        skittle(k, x, 1, z)
    # The one in the corner sells the tickets.
    skittle(k, 7, 1, 34, hollow=True)
    k.disc(7, 1, 34, 1.6, 'air').air(9, 1, 34, 10, 2, 34).set(7, 1, 33, 'barrel[facing=up]').air(7, 3, 36, 7, 3, 37).set(7, 2, 37, 'spruce_slab[type=top]').set(7, 2, 36, 'spruce_planks').set(7, 3, 36, 'decorated_pot').set(7, 7, 34, HANG)
    k.note(6, 2, 33, 'Rolling, Saturdays', 'Rolling is on Saturdays at three. One ball. Bring a cushion.', 'Sit at the sides and not at the end.\n\nThis means you, Brann.', 'A ticket is one step. Any step will do.', facing='east')
    k.set(6, 1, 33, 'spruce_planks')
    # And the one that was hit.
    skittle(k, 26, 4, 4, (-1, 0, 0), hollow=True)
    k.fill(19, 1, 3, 25, 1, 5, 'spruce_planks').fill(19, 2, 3, 26, 3, 5, 'air').air(26, 2, 4, 26, 3, 5).set(27, 1, 4, 'spruce_slab[type=bottom]').set(27, 1, 5, 'spruce_slab[type=bottom]')
    k.bed(21, 2, 3, 'west', 'red').set(19, 2, 3, 'barrel[facing=up]').set(19, 3, 3, 'candle[candles=2,lit=true]').set(19, 2, 5, 'decorated_pot').set(22, 6, 4, HANG).set(24, 2, 3, 'spruce_stairs[facing=north]')
    return k


def slope_things(k):
    # What they tried first.
    for i, (x, r) in enumerate(((50, 9), (57, 3.6), (64, 2.75))):
        for a in range(-2, 3):
            for b in range(-2, 3):
                for d in range(-2, 3):
                    if math.sqrt(a * a + b * b + d * d) <= r:
                        k.set(x + a, 3 + b, 41 + d, WHITE if b == 0 else RED)
        k.set(x - 3, 1, 41, 'spruce_stairs[facing=east]').set(x + 3, 1, 41, 'spruce_stairs[facing=west]')
    # Three places, all of one height. Foreman Plumb had them seen to.
    for i, cloth in enumerate(('light_gray', 'yellow', 'orange')):
        x = 19 + i * 3
        k.fill(x, 0, 38, x + 1, 1, 39, KERB).fill(x + 2, 0, 38, x + 2, 0, 39, KERB)
        k.fill(x, 2, 38, x + 1, 2, 39, cloth + '_carpet')
    k.set(22, 2, 38, 'air').stand(22, 2, 38, yaw=180, look='terrace')
    k.lamp(17, 1, 40, 4).lamp(28, 1, 38, 4).lamp(29, 1, 6, 4)
    k.staff(3, 1, 5, 6).staff(2, 1, 40, 6, light=True).staff(73, 1, 5, 6, light=True)
    # The gate at the foot of the lane, with the old notice.
    for z in (SZ - 6, SZ + 6):
        k.fill(FOOT - 1, 1, z, FOOT - 1, 2, z, 'spruce_fence').set(FOOT - 1, 3, z, LAMP)
    k.fill(FOOT - 1, 1, SZ - 5, FOOT - 1, 1, SZ - 3, 'iron_chain[axis=z]').fill(FOOT - 1, 1, SZ + 3, FOOT - 1, 1, SZ + 5, 'iron_chain[axis=z]').set(FOOT - 1, 1, SZ - 2, 'spruce_fence').set(FOOT - 1, 1, SZ + 2, 'spruce_fence')
    k.note(FOOT - 1, 1, SZ + 8, 'Notice', 'THE SLOPE\n\nOne in two. Built by hand.\n\nPlease do not walk on it.', 'If you have to walk on it, walk on it gently.', 'Ollen walked on it every evening.\n\nHe said it was like being home.', facing='west')
    cart(k, 38, 1, SZ, 'west', 'spruce', ['hay_block', 'birch_planks'])
    k.crates(33, 1, SZ - 2, 3, spread=1)
    def reach(x, z):
        return max(abs(x - 38) / 39, abs(z - 22) / 24)
    k.path(((30, 13), (43, 13), (50, 12)), 2, YARD).path(((30, 31), (43, 31), (55, 32)), 2, YARD).path(((28, 38), (20, 36)), 2, YARD)
    k.tiles({'grass_block': 5, 'dirt_path': 2, 'gravel': 2, 'coarse_dirt': 1}, reach, 3, 0.16)
    k.scatter(0, 0, 74, 44, 1, {'short_grass': 5, 'dandelion': 1, 'poppy': 1}, 0.16, ('grass_block',))
    return k


# the plumb works

CX, CZ, RIM, DECK = 46, 48, 10, 55


def cut(d):
    """The top block of the pit at a distance from its middle and whether it is a stair: benches three wide and two high with two stairs before each."""
    if d < 15:
        return 0, False
    if d > 36:
        return RIM, False
    n, m = divmod(d - 15, 5)
    return 2 * n + min(m + 1, 2), m < 2


def bob(y):
    """How wide the great plumb is at a height."""
    if y <= 35:
        return 0.45 + 9.9 * max(0, (y - 14) / 21) ** 0.9
    if y <= 41:
        return 10.4 * math.sqrt(1 - ((y - 35) / 8.2) ** 2)
    return {42: 6.2, 43: 6.2, 44: 4.3}.get(y, 3.3)


def plumb_works(c):
    k = Works(c.build('steps_plumb_works', (93, 74, 97), 'Foreman Plumb took the west side down to meet the east side and the east side down to meet the west until he had a pit nine steps deep. Over the middle of it hangs a plumb '
                      'thirty three blocks long from a girder between two towers. His office is in it, so that at least the office hangs true'))
    plumb_pit(k)
    plumb_door(k)
    plumb_towers(k)
    plumb_girder(k)
    plumb_cabin(k)
    plumb_bob(k)
    plumb_rooms(k)
    plumb_yard(k)
    k.lair((CX, 1, CZ), (CX, 1, CZ + 26))
    return finish(k)


def plumb_pit(k):
    keep = set()
    for i in range(0, 93, 4):
        for j in range(0, 97, 4):
            far = max(abs(i + 2 - CX) / 46, abs(j + 2 - CZ) / 48)
            if far < 0.9 or abs(i + 2 - CX) < 12 or k.rng.random() < 0.55:
                keep.add((i // 4, j // 4))
    for x in range(93):
        for z in range(97):
            dx, dz = x - CX, z - CZ
            d = max(abs(dx), abs(dz))
            if d > 38 and (x // 4, z // 4) not in keep:
                continue
            y, stair = cut(d)
            if y:
                for yy in range(0, y):
                    k.set(x, yy, z, 'smooth_sandstone' if yy % 3 == 2 else RISER)
            if stair:
                way = ('south' if dz > 0 else 'north') if abs(dz) >= abs(dx) else ('east' if dx > 0 else 'west')
                k.set(x, y, z, '%s_stairs[facing=%s]' % ('smooth_sandstone' if y % 2 else 'sandstone', way))
            elif d < 15:
                k.set(x, 0, z, KERB if ((dx + 1) // 3 + (dz + 1) // 3) % 2 else 'calcite')
            elif d <= 36:
                lane_ = min(abs(dx), abs(dz)) <= 2 and not (dz > 0 and abs(dz) >= abs(dx))
                k.set(x, y, z, 'calcite' if lane_ else KERB if (d - 15) % 5 == 2 else {'smooth_sandstone': 3, 'cc:riserstone': 3, 'cut_sandstone': 1})
            else:
                k.set(x, y, z, KERB if d == 37 else {'gravel': 3, 'cc:riserstone': 3, 'coarse_dirt': 1, 'smooth_sandstone': 1} if d < 42 else {'grass_block': 4, 'gravel': 2, 'coarse_dirt': 2, 'cc:riserstone': 1})
    k.set(CX, 0, CZ, 'yellow_concrete')
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.set(CX + a, 0, CZ + b, 'black_concrete')
    # Lamps: on low piers in the corners of the benches and on both sides of the three ways down.
    for n in range(4):
        d, y = 18 + n * 5, 2 * n + 2
        for a in (-1, 1):
            for b in (-1, 1):
                k.set(CX + a * d, y + 1, CZ + b * d, KERB).set(CX + a * d, y + 2, CZ + b * d, 'smooth_sandstone_slab[type=bottom]' if n % 2 else LAMP)
            for x, z in ((CX + a * 4, CZ - d), (CX - d, CZ + a * 4), (CX + d, CZ + a * 4)):
                k.set(x, y + 1, z, KERB).set(x, y + 2, z, LAMP)
            for t in (11, -11):
                k.set(CX + a * (d + 1), y, CZ + t, 'ochre_froglight').set(CX + t, y, CZ - d - 1, 'ochre_froglight')
        for t in (12, -12):
            k.set(CX + t, y, CZ + d + 1, 'ochre_froglight')
    return k


def plumb_door(k):
    """The way down goes in under the stand from which he watched, so that everybody who took it had to walk under him."""
    z0 = CZ + 22
    for x in range(CX - 10, CX + 11):
        for z in range(z0, CZ + 38):
            for y in range(0, RIM):
                k.set(x, y, z, 'smooth_sandstone' if y % 3 == 2 else RISER)
            k.set(x, RIM, z, {'smooth_sandstone': 2, 'cut_sandstone': 1})
    for x in range(CX - 5, CX + 6):
        for z in range(CZ + 15, z0):
            y = cut(z - CZ)[0]
            if abs(x - CX) == 5:
                k.fill(x, 1, z, x, y, z, RISER).set(x, y + 1, z, KERB)
            else:
                k.air(x, 1, z, x, y + 1, z).set(x, 0, z, 'calcite' if abs(x - CX) < 2 else KERB)
    k.air(CX - 4, 1, z0, CX + 4, 7, CZ + 29).fill(CX - 4, 0, z0, CX + 4, 0, CZ + 30, KERB).fill(CX - 1, 0, z0, CX + 1, 0, CZ + 29, 'calcite')
    # Its face: piers, a lintel, a string course and a line that is dead level.
    for s in (-1, 1):
        for a in (5, 9):
            k.fill(CX + s * a, 1, z0 - 1, CX + s * (a + 1), 8, z0 - 1, 'cut_sandstone').fill(CX + s * a, 1, z0 - 1, CX + s * (a + 1), 1, z0 - 1, KERB)
        k.fill(CX + s * 7, 3, z0, CX + s * 8, 6, z0, {'red_terracotta': 1}).fill(CX + s * 7, 4, z0, CX + s * 8, 4, z0, 'white_terracotta').fill(CX + s * 7, 6, z0, CX + s * 8, 6, z0, 'white_terracotta')
        k.set(CX + s * 4, 6, z0 - 1, HANG).set(CX + s * 4, 7, z0 - 1, KERB)
    k.fill(CX - 10, 8, z0 - 1, CX + 10, 8, z0 - 1, KERB).fill(CX - 4, 9, z0 - 1, CX + 4, 9, z0 - 1, 'calcite').fill(CX - 10, 9, z0 - 1, CX - 5, 9, z0 - 1, 'cut_sandstone').fill(CX + 5, 9, z0 - 1, CX + 10, 9, z0 - 1, 'cut_sandstone')
    k.fill(CX - 11, RIM, z0 - 2, CX + 11, RIM, z0 - 1, 'smooth_sandstone_slab[type=top]').fill(CX - 11, RIM, z0, CX - 11, RIM, CZ + 36, KERB).fill(CX + 11, RIM, z0, CX + 11, RIM, CZ + 36, KERB)
    # The stand on top of it.
    k.rail(((CX - 11, CZ + 36), (CX - 11, z0 - 2), (CX + 11, z0 - 2), (CX + 11, CZ + 36)), RIM + 1, 'sandstone_wall')
    for x in (CX - 11, CX - 4, CX + 4, CX + 11):
        k.set(x, RIM + 2, z0 - 2, LAMP)
    k.fill(CX - 1, RIM + 1, z0 + 2, CX + 1, RIM + 2, z0 + 3, 'spruce_planks').fill(CX - 1, RIM + 1, z0 + 4, CX + 1, RIM + 1, z0 + 4, 'spruce_stairs[facing=north]').set(CX, RIM + 3, z0 + 3, 'red_wool_stairs[facing=south]')
    k.set(CX - 1, RIM + 3, z0 + 3, 'spruce_trapdoor[facing=west,half=bottom,open=true]').set(CX + 1, RIM + 3, z0 + 3, 'spruce_trapdoor[facing=east,half=bottom,open=true]')
    umbrella(k, CX + 3, RIM + 1, z0 + 3, 4, 3, 'yellow_wool', 'white_wool')
    for x in (CX - 8, CX + 6):
        k.bench(x + 2, RIM + 1, z0 + 2, 'north', 3)
    return k


def plumb_towers(k):
    """Two towers of timber, each with a raking leg on either side. The north one has the stair, the south one the counterweight."""
    x0 = CX - 5
    for z0 in (CZ - 47, CZ + 37):
        zc = z0 + 5
        for x in (x0, x0 + 10):
            for z in (z0, z0 + 10):
                k.fill(x, RIM + 1, z, x, DECK + 7, z, POST)
                k.fill(x - 1, RIM + 1, z - 1, x + 1, RIM + 2, z + 1, RISER).ring(x - 1, RIM + 2, z - 1, x + 1, RIM + 2, z + 1, KERB)
        for y in range(RIM + 5, DECK, 5):
            for x in (x0, x0 + 10):
                k.fill(x, y, z0 + 1, x, y, z0 + 9, 'stripped_spruce_log[axis=z]')
            for z in (z0, z0 + 10):
                k.fill(x0 + 1, y, z, x0 + 9, y, z, 'stripped_spruce_log[axis=x]')
        # A brace in every other bay, one way and then the other.
        for n, y in enumerate(range(RIM + 5, DECK - 5, 10)):
            for i in range(1, 10):
                j = i if n % 2 else 10 - i
                for z in (z0, z0 + 10):
                    k.soft(x0 + j, y + round(i * 0.5), z, 'stripped_spruce_wood[axis=x]')
        for s in (-1, 1):
            k.line((CX + s * 31, RIM + 1, zc), (CX + s * 6, DECK - 6, zc), POST, 1)
            k.fill(CX + s * 34, RIM - 1, zc - 3, CX + s * 29, RIM + 2, zc + 3, RISER).ring(CX + s * 34, RIM + 3, zc - 3, CX + s * 29, RIM + 3, zc + 3, KERB)
            y = 28
            k.fill(CX + s * 6, y, zc, CX + s * 19, y, zc, 'stripped_spruce_log[axis=x]').fill(CX + s * 6, y + 1, zc, CX + s * 18, y + 1, zc, 'stripped_spruce_log[axis=x]')
            k.fill(CX + s * 6, 41, zc, CX + s * 11, 41, zc, 'stripped_spruce_log[axis=x]')
        k.fill(x0 - 1, DECK, z0 - 1, x0 + 11, DECK, z0 + 11, BOARDS).ring(x0 - 1, DECK, z0 - 1, x0 + 11, DECK, z0 + 11, 'stripped_spruce_log[axis=x]')
        k.ring(x0 - 1, DECK + 1, z0 - 1, x0 + 11, DECK + 1, z0 + 11, 'spruce_fence')
        k.ring(x0, DECK + 7, z0, x0 + 10, DECK + 7, z0 + 10, 'stripped_spruce_log[axis=x]')
        k.hip(x0, z0, x0 + 10, z0 + 10, DECK + 8, 'waxed_oxidized_cut_copper_stairs', over=1)
        for x in (x0 + 1, x0 + 9):
            for z in (z0 + 1, z0 + 9):
                k.set(x, DECK + 7, z, 'stripped_spruce_log[axis=x]').set(x, DECK + 6, z, HANG)
    # The stair: nine flights of five round a well.
    z0, a, b = CZ - 47, x0 + 1, CZ - 46
    y = RIM + 1
    starts = {'north': (a + 0, b + 6), 'east': (a + 2, b + 0), 'south': (a + 8, b + 2), 'west': (a + 6, b + 8)}
    corner = {'east': (a + 7, b), 'south': (a + 7, b + 7), 'west': (a, b + 7), 'north': (a, b)}
    k.fill(a, RIM, b, a + 8, RIM, b + 8, BOARDS)
    for n in range(9):
        way = ('east', 'south', 'west', 'north')[n % 4]
        sx, sz = starts[way]
        k.flight(sx, y, sz, way, 5, 2, 'spruce_stairs')
        for i in range(5):
            dx, dz = DIRS[way]
            rx, rz = DIRS[RIGHT[way]]
            k.soft(sx + dx * i + rx * 2, y + i, sz + dz * i + rz * 2, 'spruce_fence')
            k.soft(sx + dx * i + rx * 2, y + i + 1, sz + dz * i + rz * 2, 'spruce_fence')
        y += 5
        cx, cz = corner[way]
        if n < 8:
            k.fill(cx, y - 1, cz, cx + 1, y - 1, cz + 1, BOARDS)
            if n % 2:
                k.set(cx + (1 if cx > CX else 0), y, cz + (1 if cz > z0 + 5 else 0), LAMP)
    k.air(a + 2, DECK, b, a + 6, DECK, b + 1).air(a, DECK + 1, b, a + 8, DECK + 5, b + 8)
    k.fill(a + 1, DECK + 1, b + 2, a + 6, DECK + 1, b + 2, 'spruce_fence').fill(a + 1, DECK + 1, b, a + 1, DECK + 1, b + 1, 'spruce_fence')
    k.fill(CX, 30, b + 4, CX, DECK - 1, b + 4, 'iron_chain[axis=y]').fill(CX - 1, 28, b + 3, CX + 1, 28, b + 5, 'spruce_slab[type=top]').set(CX, 29, b + 4, 'barrel[facing=up]').set(CX - 1, 29, b + 4, 'hay_block')
    # The counterweight: courses of cut stone in a cradle.
    zc = CZ + 42
    k.fill(CX - 3, 24, zc - 3, CX + 3, 24, zc + 3, 'stripped_spruce_log[axis=x]')
    for i in range(3):
        k.fill(CX - 3 + (i == 2), 25 + 3 * i, zc - 3 + (i == 2), CX + 3 - (i == 2), 27 + 3 * i, zc + 3 - (i == 2), RISER).fill(CX - 3 + (i == 2), 27 + 3 * i, zc - 3 + (i == 2), CX + 3 - (i == 2), 27 + 3 * i, zc + 3 - (i == 2), 'smooth_sandstone' if i else KERB)
    for x in (CX - 4, CX + 4):
        for z in (zc - 4, zc + 4):
            k.fill(x, 24, z, x, 35, z, 'spruce_fence')
    k.fill(CX - 4, 35, zc, CX + 4, 35, zc, 'stripped_spruce_log[axis=x]').fill(CX, 36, zc, CX, DECK - 1, zc, 'iron_chain[axis=y]').fill(CX, 34, zc, CX, 34, zc, 'iron_block')
    return k


def plumb_girder(k):
    """Seventy two blocks from tower to tower and not a hair out."""
    a, b = CZ - 37, CZ + 37
    k.fill(CX - 2, DECK, a, CX + 2, DECK, b, {'spruce_planks': 4, 'oak_planks': 1, 'spruce_slab[type=top]': 1})
    for s in (-3, 3):
        k.truss((CX + s, DECK - 1, a), (CX + s, DECK - 1, b), 'stripped_spruce_log[axis=z]', h=5, brace='spruce_fence', every=4)
        k.fill(CX + s, DECK, a, CX + s, DECK, b, 'stripped_spruce_log[axis=z]').fill(CX + s, DECK + 1, a, CX + s, DECK + 1, b, 'spruce_fence')
        for z, w in ((a, 1), (b, -1)):
            k.line((CX + s, DECK - 12, z - w), (CX + s, DECK - 2, z + w * 10), POST, 0).line((CX + s, DECK - 11, z - w), (CX + s, DECK - 1, z + w * 10), POST, 0)
            k.cable((CX + s, DECK + 7, z), (CX + s, DECK + 4, z + w * 26), 0.4, 'polished_blackstone_wall')
    for z in range(a, b + 1, 4):
        k.fill(CX - 3, DECK - 1, z, CX + 3, DECK - 1, z, 'stripped_spruce_log[axis=x]')
        if z % 8 == a % 8:
            k.fill(CX - 3, DECK + 5, z, CX + 3, DECK + 5, z, 'stripped_spruce_log[axis=x]').set(CX, DECK + 4, z, HANG)
    for z0 in (CZ - 37, CZ + 37):
        k.air(CX - 2, DECK + 1, z0 - 1, CX + 2, DECK + 3, z0 + 1)
    return k


def plumb_cabin(k):
    """The winding house in the middle, with the sheave over its roof."""
    x0, x1, z0, z1 = CX - 6, CX + 6, CZ - 6, CZ + 6
    k.fill(x0, DECK, z0, x1, DECK, z1, BOARDS).ring(x0 - 1, DECK, z0 - 1, x1 + 1, DECK, z1 + 1, 'stripped_spruce_log[axis=x]')
    for i in range(1, 3):
        k.ring(x0 + i, DECK - i, z0 + i, x1 - i, DECK - i, z1 - i, 'stripped_spruce_log[axis=x]')
    for y in range(DECK + 1, DECK + 6):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    post = x in (x0, CX - 2, CX + 2, x1) and z in (z0, z1) or z in (z0, CZ - 2, CZ + 2, z1) and x in (x0, x1)
                    k.set(x, y, z, POST if post else 'stripped_spruce_log[axis=x]' if y == DECK + 5 else YELLOW if y == DECK + 1 else PLASTER)
                else:
                    k.set(x, y, z, 'air')
    for z in (z0, z1):
        k.air(CX - 1, DECK + 1, z, CX + 1, DECK + 3, z)
        for x in (CX - 4, CX + 4):
            k.fill(x, DECK + 2, z, x, DECK + 3, z, 'glass_pane')
    for x in (x0, x1):
        for z in (CZ - 4, CZ, CZ + 4):
            k.fill(x, DECK + 2, z - (z == CZ), x, DECK + 3, z + (z == CZ), 'glass_pane')
    k.hip(x0, z0, x1, z1, DECK + 6, 'waxed_oxidized_cut_copper_stairs', over=1, stop=4, cap=TEAL)
    k.fill(x0 + 1, DECK + 6, z0 + 1, x1 - 1, DECK + 6, z1 - 1, 'air')
    k.fill(x0 + 1, DECK + 6, z0 + 1, x1 - 1, DECK + 6, z1 - 1, BOARDS)
    top = DECK + 10
    for s in (-2, 2):
        k.line((CX + s, top, CZ - 3), (CX + s, top + 4, CZ), POST, 0).line((CX + s, top, CZ + 3), (CX + s, top + 4, CZ), POST, 0).fill(CX + s, top, CZ - 3, CX + s, top, CZ + 3, 'stripped_spruce_log[axis=z]')
    k.wheel(CX, top + 4, CZ, 4, 'x', IRON, 'spruce_fence', 'iron_block').fill(CX - 2, top + 4, CZ, CX + 2, top + 4, CZ, 'iron_block')
    # Inside: the drum with its brake, the stove and the chair of whoever winds.
    for z in (CZ - 4, CZ - 3, CZ - 2):
        for y in (DECK + 1, DECK + 2, DECK + 3):
            if (y, z) != (DECK + 2, CZ - 3):
                k.fill(CX + 2, y, z, CX + 4, y, z, 'brown_wool')
    k.fill(CX + 1, DECK + 2, CZ - 3, CX + 5, DECK + 2, CZ - 3, 'iron_block').fill(CX + 1, DECK + 1, CZ - 3, CX + 1, DECK + 1, CZ - 3, POST).fill(CX + 5, DECK + 1, CZ - 3, CX + 5, DECK + 1, CZ - 3, POST)
    k.fill(CX + 5, DECK + 3, CZ - 3, CX + 5, DECK + 5, CZ - 3, 'iron_chain[axis=y]')
    k.stove(CX - 5, DECK + 1, CZ + 5, 'north').set(CX - 4, DECK + 1, CZ + 5, 'cauldron').set(CX - 5, DECK + 1, CZ + 3, 'spruce_stairs[facing=west]').set(CX + 5, DECK + 1, CZ + 3, 'barrel[facing=up]').set(CX + 5, DECK + 2, CZ + 3, 'decorated_pot').set(CX + 5, DECK + 1, CZ + 5, 'barrel[facing=up]')
    k.set(CX - 5, DECK + 1, CZ - 3, 'spruce_planks').set(CX - 5, DECK + 2, CZ - 3, 'lever[face=floor,facing=west]').set(CX - 5, DECK + 1, CZ - 4, 'redstone_lamp[lit=true]')
    for x in (CX - 4, CX + 4):
        k.set(x, DECK + 5, CZ + 2, HANG)
    return k


def plumb_bob(k):
    """Brass outside and steel at the point. The highlight is on the side the morning comes from."""
    for y in range(14, 47):
        r = bob(y)
        for x in range(CX - 12, CX + 13):
            for z in range(CZ - 12, CZ + 13):
                d = math.hypot(x - CX, z - CZ)
                if d > r + 0.05:
                    continue
                if d <= r - 1:
                    k.set(x, y, z, 'air')
                    continue
                turn = math.atan2(z - CZ, x - CX)
                eighth = abs((turn / (math.tau / 8) + 0.5) % 1 - 0.5) * r * math.tau / 8
                shine = abs((turn - 0.45 + math.pi) % math.tau - math.pi)
                if y < 19:
                    block = {'light_gray_concrete': 3, 'andesite': 1}
                elif y in (19, 28, 35, 42, 43):
                    block = 'waxed_cut_copper'
                elif y in (37, 38) and eighth < 1.1:
                    block = 'glass'
                elif y in (31, 32) and eighth < 0.6:
                    block = 'glass'
                elif shine < 0.16:
                    block = 'yellow_concrete'
                elif shine < 0.42:
                    block = 'honeycomb_block'
                else:
                    block = {'yellow_terracotta': 6, 'honeycomb_block': 1}
                k.set(x, y, z, block)
    for y, block in ((34, {'dark_oak_planks': 3, 'spruce_planks': 1}), (27, BOARDS), (20, 'smooth_stone')):
        for x in range(CX - 10, CX + 11):
            for z in range(CZ - 10, CZ + 11):
                if math.hypot(x - CX, z - CZ) <= bob(y) - 1:
                    k.set(x, y, z, block)
    k.fill(CX, 14, CZ, CX, 20, CZ, 'glass')
    # The line it hangs on, with a ladder in it.
    k.fill(CX, 35, CZ, CX, DECK + 1, CZ, 'waxed_cut_copper')
    for s in (-1, 1):
        k.fill(CX + s, 47, CZ, CX + s, DECK - 1, CZ, 'iron_chain[axis=y]')
    k.air(CX, 35, CZ + 1, CX, DECK, CZ + 1).ladder(CX, CZ + 1, 35, DECK, 'south')
    k.fill(CX - 1, DECK + 1, CZ, CX - 1, DECK + 1, CZ + 2, 'spruce_fence').fill(CX + 1, DECK + 1, CZ, CX + 1, DECK + 1, CZ + 1, 'spruce_fence').set(CX, DECK + 1, CZ, 'spruce_planks')
    return k


def plumb_rooms(k):
    """His office where the plumb is widest, the store under it and the eye at the bottom."""
    y = 35
    # The table with the plan of the pit on it, as it should have been.
    k.fill(CX - 7, y, CZ - 2, CX - 5, y, CZ + 1, 'spruce_planks').fill(CX - 7, y + 1, CZ - 2, CX - 5, y + 1, CZ + 1, 'white_carpet').set(CX - 6, y + 1, CZ - 1, 'yellow_carpet').set(CX - 6, y + 1, CZ, 'yellow_carpet').set(CX - 7, y + 1, CZ + 1, LAMP)
    k.set(CX - 4, y, CZ - 1, 'spruce_stairs[facing=east]').set(CX - 6, y, CZ - 3, 'spruce_stairs[facing=north]')
    k.fill(CX - 2, y, CZ - 7, CX + 1, y, CZ - 7, 'dark_oak_planks').set(CX - 2, y + 1, CZ - 7, 'candle[candles=3,lit=true]').set(CX + 1, y + 1, CZ - 7, 'flower_pot').set(CX, y, CZ - 6, 'dark_oak_stairs[facing=south]')
    k.fill(CX - 1, y, CZ - 9, CX + 1, y + 1, CZ - 9, 'bookshelf').fill(CX + 4, y, CZ - 7, CX + 5, y + 1, CZ - 7, 'bookshelf').set(CX + 6, y, CZ - 6, 'barrel[facing=up]')
    k.bed(CX + 7, y, CZ + 1, 'north', 'yellow').set(CX + 7, y, CZ - 1, 'barrel[facing=up]').set(CX + 7, y + 1, CZ - 1, 'candle[candles=1,lit=true]').set(CX + 8, y, CZ + 2, 'decorated_pot')
    k.stove(CX + 4, y, CZ + 7, 'north').set(CX + 5, y, CZ + 6, 'cauldron').set(CX + 2, y, CZ + 8, 'crafting_table')
    for x, z in ((CX + 4, CZ - 2), (CX - 3, CZ - 4), (CX + 3, CZ + 4)):
        top = 41
        while not k.empty(x, top, z):
            top -= 1
        k.set(x, top, z, HANG)
    # A little one of his own, over a brass mark on a stool.
    k.fill(CX + 4, 39, CZ + 1, CX + 4, 40, CZ + 1, 'iron_chain[axis=y]').set(CX + 4, 38, CZ + 1, 'end_rod[facing=down]').set(CX + 4, y, CZ + 1, 'waxed_cut_copper')
    k.note(CX - 2, y, CZ - 5, 'The Foreman, his book', 'Floor two hairs low in the east. Took the west down to meet it.', 'West now two hairs low. Took the east down to meet it.', 'We have been going down ever since.', facing='south')
    k.spiral(CX - 3, CZ + 4, 28, 34, 'spruce_slab', POST, r=2)
    k.fill(CX - 1, y, CZ + 3, CX - 1, y, CZ + 5, 'spruce_fence')
    # The store: what he measured with and what he measured.
    y = 28
    for x, z, way in ((CX + 5, CZ - 3, 'west'), (CX + 5, CZ - 2, 'west'), (CX + 5, CZ + 3, 'west'), (CX - 2, CZ - 6, 'south'), (CX - 1, CZ - 6, 'south'), (CX + 1, CZ - 6, 'south'), (CX + 2, CZ - 6, 'south')):
        k.set(x, y, z, 'barrel[facing=%s]' % way)
        if k.rng.random() < 0.7:
            k.set(x, y + 1, z, k.rng.choice(('barrel[facing=%s]' % way, 'chiseled_bookshelf[facing=%s]' % way, 'decorated_pot')))
    for x in range(CX - 7, CX + 8):
        for z in range(CZ - 7, CZ + 8):
            dx, dz = x - CX, z - CZ
            if bob(y) - 2 < math.hypot(dx, dz) <= bob(y) - 1 and math.hypot(dx + 3, dz - 4) > 3.2 and not (dx > 0 and abs(dz) < 2) and k.empty(x, y, z) and k.rng.random() < 0.7:
                way = ('west' if dx > 0 else 'east') if abs(dx) > abs(dz) else ('north' if dz > 0 else 'south')
                k.set(x, y, z, 'barrel[facing=%s]' % way)
                if k.rng.random() < 0.6:
                    k.set(x, y + 1, z, k.rng.choice(('barrel[facing=%s]' % way, 'chiseled_bookshelf[facing=%s]' % way, 'decorated_pot', 'bookshelf')))
    # On the table: the same cube in three sizes, to see which of them is the most level.
    k.fill(CX - 2, y, CZ - 1, CX - 1, y, CZ + 1, 'spruce_planks').set(CX - 2, y + 1, CZ - 1, 'chiseled_sandstone').set(CX - 1, y + 1, CZ, 'smooth_sandstone_slab[type=bottom]').set(CX - 2, y + 1, CZ + 1, 'white_carpet').set(CX - 1, y + 1, CZ - 1, 'candle[candles=1,lit=true]').set(CX, y, CZ - 1, 'spruce_stairs[facing=east]')
    for i, x in enumerate((CX - 5, CX - 3, CX + 1, CX + 3)):
        for yy in range(33, 32 - i % 2, -1):
            k.set(x, yy, CZ - 3, 'iron_chain[axis=y]')
        k.set(x, 32 - i % 2, CZ - 3, 'bell[attachment=ceiling,facing=north]')
    k.set(CX + 3, y, CZ + 5, 'smithing_table').set(CX + 2, y, CZ + 6, 'grindstone[face=floor,facing=north]').set(CX + 1, 33, CZ + 2, HANG).staff(CX - 6, y, CZ, 4)
    k.loot(CX - 5, y, CZ - 2, 'east')
    k.air(CX + 2, 27, CZ, CX + 2, 27, CZ).fill(CX + 3, 21, CZ, CX + 3, 27, CZ, 'spruce_planks').ladder(CX + 2, CZ, 21, 27, 'west')
    # The eye. Glass all the way down to the point, and the mark under it.
    k.loot(CX, 21, CZ - 2, 'south').set(CX - 2, 21, CZ - 1, 'candle[candles=2,lit=true]')
    k.note(CX - 1, 21, CZ + 2, 'The Mark', 'The mark is under the point. I have looked every morning for nine years.', 'This morning the point was not over the mark.\n\nI have had the mark moved.', facing='north')
    return k


def plumb_yard(k):
    """What stands round the rim: a table for eight, the stone that came out, and staffs to look along."""
    y = RIM + 1
    for x in (CX - 40, CX + 40):
        for z in (CZ - 40, CZ + 40):
            for i in range(14):
                k.fill(x, y + i, z, x + 1, y + i, z + 1, 'red_terracotta' if i // 2 % 2 else 'white_terracotta')
            k.fill(x, y + 14, z, x + 1, y + 14, z + 1, KERB).set(x, y + 15, z, LAMP)
    # The table, under a roof on posts.
    x0, x1, z0, z1 = CX - 45, CX - 38, CZ - 7, CZ + 7
    for x in (x0, x1):
        for z in (z0, CZ, z1):
            k.fill(x, y, z, x, y + 4, z, POST)
    for i in range(3):
        k.fill(x0 - (i == 0) + i, y + 5 + i, z0 - 1 + i, x1 + 1 - i, y + 5 + i, z1 + 1 - i, TEAL)
    k.fill(x0, RIM, z0, x1, RIM, z1, 'smooth_sandstone')
    laid(k, CX - 42, y, CZ - 5, 2, 8, 'spruce', 'spruce_stairs', 'c.')
    k.stove(x0, y, z1 - 1, 'east').set(x0, y, z1 - 2, 'cauldron').set(x0, y, z1 - 3, 'spruce_planks').set(x0, y + 1, z1 - 3, 'cake').loot(x0, y, z0 + 1, 'east', kind='barrel').set(CX - 41, y + 4, CZ, HANG).set(CX - 41, y + 4, CZ - 5, HANG)
    # Stone in cubes, in rows, on the east side, with the saw it goes under.
    for i, (x, z, n, high) in enumerate(((CX + 39, CZ - 24, 3, 2), (CX + 43, CZ - 24, 3, 1), (CX + 39, CZ - 20, 3, 1), (CX + 39, CZ + 14, 3, 2), (CX + 43, CZ + 14, 3, 2), (CX + 39, CZ + 18, 3, 1), (CX + 43, CZ + 18, 2, 1), (CX + 39, CZ + 23, 2, 1))):
        for j in range(high):
            k.fill(x, y + j * n, z, x + n - 1, y + j * n + n - 1, z + n - 1, RISER if (i + j) % 2 else {'smooth_sandstone': 1, 'cut_sandstone': 1})
    for z in (CZ - 5, CZ + 5):
        k.fill(CX + 39, y, z, CX + 39, y + 6, z, POST).fill(CX + 43, y, z, CX + 43, y + 6, z, POST).fill(CX + 39, y + 6, z, CX + 43, y + 6, z, 'stripped_spruce_log[axis=x]')
    k.fill(CX + 41, y + 6, CZ - 5, CX + 41, y + 6, CZ + 5, 'stripped_spruce_log[axis=z]').fill(CX + 40, y, CZ - 3, CX + 42, y + 2, CZ + 3, RISER)
    k.fill(CX + 41, y + 1, CZ - 4, CX + 41, y + 2, CZ + 4, 'iron_bars').fill(CX + 41, y + 3, CZ - 4, CX + 41, y + 3, CZ + 4, 'stripped_spruce_log[axis=z]').fill(CX + 41, y + 4, CZ - 2, CX + 41, y + 5, CZ - 2, 'iron_chain[axis=y]').fill(CX + 41, y + 4, CZ + 2, CX + 41, y + 5, CZ + 2, 'iron_chain[axis=y]')
    # Where they were still cutting.
    for d, a, n in ((23, 17, 2), (28, 24, 2), (33, 27, 2), (28, 19, 1), (33, 22, 1)):
        top = cut(d)[0] + 1
        k.fill(CX + d - 1, top, CZ - a, CX + d + n - 2, top + n - 1, CZ - a + n - 1, 'smooth_sandstone' if n == 1 else RISER)
    cart(k, CX + 34, cut(33)[0] + 1, CZ - 14, 'north', 'spruce', ['cc:riserstone', 'smooth_sandstone'])
    k.note(CX + 8, y, CZ - 39, 'Standing Orders', '1. Everything is to be level.', '2. Anything that is not level is to be made level.', '3. If it will not be made level, it is to be taken down to the next level.', facing='north')
    k.set(CX + 7, y, CZ - 39, 'spruce_fence').set(CX + 7, y + 1, CZ - 39, LAMP).set(CX - 8, y, CZ - 39, 'spruce_fence').set(CX - 8, y + 1, CZ - 39, LAMP)
    k.crates(CX - 24, y, CZ + 41, 6, spread=2).crates(CX + 20, y, CZ + 42, 5, spread=2)
    k.scatter(0, 0, 92, 96, y, {'short_grass': 6, 'dandelion': 1}, 0.12, ('grass_block',))
    return k


def draw(c):
    site_office(c)
    quarry(c)
    the_slope(c)
    plumb_works(c)
