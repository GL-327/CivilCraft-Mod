"""The hunt lodge: a steep timber hall with the bones of a giant beast lying over it. The skull rests on the porch between two paws, the ribs stand round the roof
and the tail is curled round the tower of the altar."""

import math
import sys

from capitol_plan import Piece
from capitol_yard import BARS, BASE, CU, IRON, LAMP, hang, plate
from joinery import picture

X, SOUTH, NORTH = 92, -71, -79      # the middle of the hall and its two end walls
AX, AZ = 98, -74                    # the round annex
TIMBER, BOARD, ANTLER = 'stripped_dark_oak_wood', {'spruce_planks': 4, 'stripped_spruce_wood': 1}, 'stripped_birch_wood'
ROOF = {'deepslate_tiles': 5, 'cracked_deepslate_tiles': 1}
DAUB = {'mud_bricks': 3, 'packed_mud': 2}
BONE = 'bone_block[axis=y]'
RIBS = (-78, -75, -72)


def half(y):
    """Half the width of the hall's roof at a height."""
    return 5.2 * (14.6 - y) / 11.6


def cone(y):
    """The radius of the tower's roof at a height."""
    return 4.4 if y <= 6 else 4.4 * (15.4 - y) / 9.4


def tower(x, y, z, less=0.0):
    return math.hypot(x - AX, z - AZ) <= cone(y) - less


def hall(k):
    for x in range(X - 4, X + 5):
        for z in range(NORTH, SOUTH + 1):
            k.set(x, 0, z, BASE if x in (X - 4, X + 4) or z in (NORTH, SOUTH) else 'dark_oak_planks' if x % 2 else 'stripped_dark_oak_wood[axis=z]')
    for s in (-1, 1):
        for z in range(NORTH, SOUTH + 1):
            for y in range(1, 5):
                if s > 0 and z in (-75, -74, -73):
                    k.set(X + 4, 5, z, TIMBER)
                    continue
                k.set(X + 4 * s, y, z, BASE if y == 1 else TIMBER if z in RIBS or y == 4 or z in (NORTH, SOUTH) else DAUB)
    # Both ends, with a door under the skull and a window in the north for the loft.
    for y in range(1, 14):
        for a in range(-4, 5):
            if abs(a) >= max(half(y), 0.6) or y < 5 and abs(a) > 3:
                continue
            post = abs(a) == 2 and y < 9 or y in (5, 9)
            k.set(X + a, y, SOUTH, 'air' if abs(a) < 2 and y < 5 else 'glass' if abs(a) == 3 and y in (2, 3) else TIMBER if post else DAUB)
            k.set(X + a, y, NORTH, 'orange_stained_glass' if abs(a) < 2 and y in (7, 8, 10) else BASE if y == 1 else TIMBER if post else DAUB)
    # The roof is steep enough for snow to slide off: two courses up for every one in.
    for z in range(NORTH - 1, SOUTH + 2):
        for y in range(3, 15):
            low, high = round(half(y)), round(half(y + 1))
            for a in range(max(0, high), low + 1):
                for s, way in ((-1, 'east'), (1, 'west')):
                    x = X + s * a
                    if s > 0 and y < 10 and tower(x, y, z, 1):
                        continue
                    k.set(x, y, z, 'deepslate_tile_stairs[facing=%s]' % way if a == low and round(half(y - 1)) == low and a else ROOF)
    for z0 in (-77, -74):
        for z in (z0, z0 + 1):
            k.air(X - 5, 5, z, X - 3, 7, z).fill(X - 4, 5, z, X - 4, 6, z, 'glass')
            k.fill(X - 5, 7, z, X - 3, 7, z, 'polished_deepslate_slab').set(X - 2, 7, z, 'air')
            k.set(X - 3, 4, z, 'air')
    # Beams with lamps, and a floor for the trackers under the north end.
    for z in (-75, -72):
        k.fill(X - 3, 6, z, X + 3, 6, z, 'stripped_dark_oak_log[axis=x]')
        for a in (-2, 2):
            k.set(X + a, 5, z, LAMP)
    k.fill(X - 3, 5, -78, X + 3, 5, -76, 'spruce_planks').fill(X - 3, 5, -76, X + 3, 5, -76, 'stripped_dark_oak_log[axis=x]')


def annex(k):
    """The round tower: an altar under a cone, open to its top, with a door of its own to the street."""
    for x in range(AX - 4, AX + 5):
        for z in range(AZ - 4, AZ + 5):
            r, a = math.hypot(x - AX, z - AZ), math.degrees(math.atan2(z - AZ, x - AX)) % 360
            if x <= X + 4 or r > 4.4:
                continue
            if r <= 3.35:
                k.set(x, 0, z, 'polished_blackstone_bricks' if abs(r - 2) > 0.5 else 'red_nether_bricks')
                continue
            for y in range(0, 6):
                post = min(a % 45, 45 - a % 45) < 7
                slit = not post and y in (2, 3, 4) and min((a - 22.5) % 45, 45 - (a - 22.5) % 45) < 9
                k.set(x, y, z, BASE if y < 2 else TIMBER if post or y == 5 else 'orange_stained_glass' if slit else DAUB)
    k.air(AX, 1, AZ + 3, AX + 1, 3, AZ + 4).fill(AX - 1, 4, AZ + 4, AX + 1, 4, AZ + 4, TIMBER)
    for y in range(6, 16):
        for x in range(AX - 5, AX + 5):
            for z in range(AZ - 5, AZ + 5):
                r = math.hypot(x - AX, z - AZ)
                if cone(y + 1) - 0.75 < r <= cone(y) and abs(x - X) >= half(y) - 0.5:
                    k.set(x, y, z, ROOF)
    k.set(AX, 15, AZ, CU).set(AX, 16, AZ, 'waxed_oxidized_lightning_rod[facing=up]')
    k.station('slayer_altar', AX + 1, 1, AZ, 'west')
    # One candle for each of the seven specimens, skulls on posts and bones that hang in the draught.
    for (dx, dz), colour in zip(((-1, -3), (0, -3), (1, -3), (3, -1), (3, 0), (3, 1), (2, 2)), ('green', 'black', 'white', 'lime', 'purple', 'cyan', 'yellow')):
        k.set(AX + dx, 1, AZ + dz, 'polished_blackstone_bricks').set(AX + dx, 2, AZ + dz, colour + '_candle[candles=3,lit=true]')
    k.fill(AX + 2, 1, AZ - 2, AX + 2, 2, AZ - 2, 'dark_oak_fence').set(AX + 2, 3, AZ - 2, 'wither_skeleton_skull[rotation=14]')
    k.set(AX + 3, 4, AZ, 'dragon_wall_head[facing=west]')
    for dx, dz, low in ((0, 0, 7), (-1, -1, 8), (1, 1, 8)):
        top = 14 - 2 * (abs(dx) + abs(dz))
        k.fill(AX + dx, low, AZ + dz, AX + dx, low + 1, AZ + dz, BONE).fill(AX + dx, low + 2, AZ + dz, AX + dx, max(low + 2, top), AZ + dz, 'iron_chain[axis=y]')
    for dx, dz in ((-1, -2), (-1, 2)):
        hang(k, AX + dx, 6, AZ + dz, 12)


def limb(k, points, r0, r1, block=BONE, tip=None):
    """A bone or an antler: thick at its root, thin at its end and without gaps."""
    long = [math.dist(a, b) for a, b in zip(points, points[1:])]
    done, last = 0.0, None
    for (a, b), d in zip(zip(points, points[1:]), long):
        for i in range(int(d * 6) + 1):
            t = i / (d * 6)
            p = [u + (v - u) * t for u, v in zip(a, b)]
            far = (done + d * t) / sum(long)
            r, what, c = r0 + (r1 - r0) * far, tip if tip and far > 0.78 else block, [round(v) for v in p]
            cells = [c]
            if r > 0.8:
                cells += [(x, y, z) for x in range(c[0] - 2, c[0] + 3) for y in range(c[1] - 2, c[1] + 3) for z in range(c[2] - 2, c[2] + 3) if math.dist((x, y, z), p) <= r]
            if last and last != c:
                step = list(last)
                for n in (1, 0, 2):
                    step[n] = c[n]
                    cells.append(tuple(step))
            for x, y, z in cells:
                if X - 5 <= x <= X + 10 and -80 <= z <= -67:
                    k.set(x, y, z, what)
            last = c
        done += d


def bones(k):
    """The beast. She was already dead when the hall was built under her."""
    for z in RIBS:
        for s in (-1, 1):
            for i in range(60):
                t = math.radians(90 * i / 59)
                a, y = 5 * math.sin(t) ** 0.8, 4 + 11 * math.cos(t)
                if s < 0 or not tower(X + a, y, z, -0.3):
                    k.set(X + s * round(a), round(y), z, 'bone_block[axis=%s]' % ('x' if i < 14 else 'y'))
        k.fill(X - 5, 0, z, X - 5, 4, z, BONE)
    for z in range(-80, -73):
        k.set(X, 15, z, 'bone_block[axis=z]')
    for z, tall in ((-80, 1), (-78, 2), (-76, 2), (-74, 3)):
        k.fill(X, 16, z, X, 15 + tall, z, BONE)
    # The tail goes round the tower and holds the lamp over its door.
    tail = [(X, 15, -80), (X + 2, 14.4, -79.6), (X + 4.4, 12.8, -78)]
    for i in range(25):
        a, y = math.radians(262 + 190 * i / 24), 11.6 - 5.4 * i / 24
        tail.append((AX + (cone(y) + 0.8) * math.cos(a), y, AZ + (cone(y) + 0.8) * math.sin(a)))
    limb(k, tail, 1.05, 0.5)
    x, y, z = (round(v) for v in tail[-1])
    k.set(x, y - 1, z, LAMP)
    # Forelegs beside the door with cloven hooves, a hind leg on the west side.
    for s in (-1, 1):
        limb(k, [(X + 3 * s, 10, -71), (X + 4.6 * s, 6.4, -69.6), (X + 4 * s, 2, -69)], 0.9, 0.5)
        for a in (3, 5):
            k.set(X + a * s, 1, -68, 'polished_blackstone').set(X + a * s, 1, -67, 'polished_blackstone_stairs[facing=north]').set(X + a * s, 2, -68, 'bone_block[axis=z]')
        k.fill(X + 4 * s, 1, -69, X + 4 * s, 2, -69, BONE).set(X + 4 * s, 2, -68, 'bone_block[axis=x]')
    limb(k, [(X - 3, 10, -79), (X - 5, 6, -77), (X - 5, 1, -80)], 0.5, 0.5)
    skull(k)
    # Somebody rode her: a blanket over the neck and a saddle on it.
    for z in (-74, -73):
        for y in range(10, 15):
            for s in (-1, 1):
                k.set(X + s * (round(half(y)) + 1), y, z, 'yellow_wool' if y == 10 else 'red_wool')
    k.set(X, 14, -74, 'red_wool').set(X, 14, -73, 'red_wool').set(X, 15, -73, 'dark_oak_stairs[facing=north]')


def skull(k):
    key = {'#': BONE, 'o': 'black_concrete', 't': 'smooth_quartz', 'r': 'red_stained_glass', 'g': 'shroomlight', ' ': 'air'}
    for z, top, rows in ((-67, 9, ('....###....', '...#o#o#...', '...#####...', '...t.t.t...', '...t...t...')),
                         (-68, 10, ('....###....', '...#####...', '..#######..', '..#######..', '..t.....t..')),
                         (-69, 13, ('....###....', '..#######..', '.#  ###  #.', '.#  ###  #.', '.#########.', '.#########.', '..#######..')),
                         (-70, 13, ('...#####...', '.#########.', '.#rr###rr#.', '.#rr###rr#.', '.#########.', '..#######..', '..#######..')),
                         (-71, 14, ('...##.##...', '...#####...', '..#######..', '..gg###gg..', '..gg###gg..'))):
        picture(k, X - 5, top - len(rows) + 1, z, rows, key)
    for s in (-1, 1):
        for root, tip, points in ((1.0, 0.5, ((3, 13, -70), (4.4, 15, -71.4), (5, 18, -72.8), (5, 21, -72.4), (4, 24, -70.4))), (0.5, 0.5, ((3.7, 14, -70.6), (4, 15.4, -68), (4, 17.6, -67))),
                                  (0.5, 0.5, ((4.8, 17.6, -72.2), (4.8, 19, -69), (4.4, 21.4, -68))), (0.5, 0.5, ((5, 19.4, -72.8), (5, 21.6, -75.6), (4.4, 24.4, -76.4)))):
            limb(k, [(X + s * a, y, z) for a, y, z in points], root, tip, ANTLER, BONE)
        # Two posts carry the chin.
        k.fill(X + 3 * s, 1, -69, X + 3 * s, 6, -69, TIMBER).set(X + 2 * s, 5, -69, 'dark_oak_stairs[facing=%s,half=top]' % ('east' if s > 0 else 'west'))
        k.set(X + 2 * s, 5, -70, LAMP).soft(X + 2 * s, 6, -70, TIMBER)


SPECIMENS = (('west', -77, ('zombie_head[rotation=4]',), 'GRAVE TYRANT', 'Zombie'), ('west', -76, ('black_wool',), 'BROODWEAVER', 'Spider'), ('west', -75, ('skeleton_skull[rotation=4]',), 'BONE MARSHAL', 'Skeleton'),
             ('west', -74, ('slime_block', 'light_weighted_pressure_plate'), 'MIRE KING', 'Slime'), ('west', -73, ('crying_obsidian',), 'RIFTWALKER', 'Enderman'),
             ('east', -76, ('sculk_catalyst',), 'DEEPSWORN', 'Warden'), ('east', -77, ('piglin_head[rotation=12]',), 'GILDED WARLORD', 'Piglin'))


def inside(k):
    """A fire with a roast in the middle, the seven specimens on a shelf, a kitchen, a loft and the beam to the saddle."""
    k.fill(X - 1, 0, -76, X + 1, 0, -73, 'polished_blackstone')
    k.fill(X - 1, 1, -76, X + 1, 1, -73, BARS).fill(X, 1, -75, X, 1, -74, 'campfire[lit=true,facing=north]')
    k.set(X, 3, -75, 'brown_mushroom_block').set(X, 4, -75, BONE).set(X, 5, -75, 'iron_chain[axis=y]')
    for x in (90, 94):
        k.set(x, 1, -72, 'dark_oak_stairs[facing=south]')
    for x, z, colour in ((91, -72, 'brown'), (92, -72, 'brown'), (93, -72, 'brown'), (91, -77, 'white'), (92, -77, 'white'), (94, -74, 'red'), (95, -74, 'red')):
        k.soft(x, 1, z, colour + '_carpet')
    for n, (side, z, what, name, kind) in enumerate(SPECIMENS):
        x = X - 3 if side == 'west' else X + 3
        k.set(x, 3, z, 'dark_oak_slab[type=top]')
        for i, b in enumerate(what):
            k.set(x, 4 + i, z, b)
        plate(k, x, 2, z, 'east' if side == 'west' else 'west', name, kind, 'CRD-%03d' % (n + 1), wall=TIMBER)
    k.set(X - 2, 4, -76, 'cobweb')
    for x in (91, 93):
        k.set(x, 5, -75, 'red_wall_banner[facing=south]')
    # The master's desk, the rack for arms and the kitchen.
    k.set(95, 1, -72, 'lectern[facing=west]').set(95, 3, -72, 'white_wall_banner[facing=west]')
    k.set(89, 1, -72, TIMBER).fill(89, 2, -72, 89, 3, -72, 'waxed_lightning_rod[facing=up]')
    k.set(89, 1, -78, 'smoker[facing=south,lit=true]').set(90, 1, -78, 'barrel[facing=up]').set(90, 2, -78, 'lantern').set(91, 1, -78, 'fletching_table').set(92, 1, -78, 'crafting_table')
    k.set(93, 1, -78, 'barrel[facing=south]').set(93, 2, -78, 'barrel[facing=up]').set(95, 1, -78, 'hay_block[axis=x]')
    for a, colour in ((-1, 'brown_wool'), (0, 'white_wool')):
        k.set(X + a, 3, -78, colour).set(X + a, 4, -78, colour)
    k.ladder(X + 2, -78, 1, 5, 'south', TIMBER)
    # Up in the loft: hides to sleep on, a glass for the north window and a ladder to the ridge beam.
    for x in (90, 91):
        k.set(x, 6, -78, 'hay_block[axis=x]').set(x, 7, -78, 'brown_carpet')
    k.set(92, 6, -78, 'waxed_lightning_rod[facing=up]').set(92, 7, -78, 'waxed_lightning_rod[facing=north]')
    for x in (90, 91, 92, 94):
        k.set(x, 6, -76, 'dark_oak_fence')
    k.ladder(X + 1, -77, 6, 8, 'north', TIMBER)
    k.fill(X, 8, -77, X, 8, -72, 'stripped_dark_oak_log[axis=z]')
    plate(k, X, 7, -76, 'west', 'TO THE SADDLE', 'Mind the beam', wall=TIMBER)
    # Through the gable into the skull, up inside it and out between the antlers.
    k.air(X, 9, -71, X, 10, -71).ladder(X, -70, 9, 13, 'north', BONE)
    k.air(X, 14, -71, X, 16, -71).air(X, 15, -72, X, 17, -72)
    # Firewood under the eaves, a hide on its frame at the back and two more on a rack by the tower.
    for z in (-77, -76, -74, -73):
        k.fill(X - 5, 1, z, X - 5, 1 + (z % 2), z, 'spruce_log[axis=x]')
    picture(k, X - 1, 1, -80, ('sssss', 'sbbbs', 'sbwbs', 'swwws', 's...s'), {'s': 'stripped_spruce_wood', 'b': 'brown_wool', 'w': 'white_wool'})
    k.set(X - 3, 5, -80, LAMP)
    for z in (-71, -68):
        k.fill(102, 1, z, 102, 2, z, 'dark_oak_fence')
    k.fill(102, 3, -71, 102, 3, -68, 'stripped_dark_oak_log[axis=z]').set(102, 2, -70, 'white_wool').set(102, 2, -69, 'brown_wool')


def main():
    k = Piece('capitol_hunt_lodge')
    for x in range(X - 5, X + 11):
        for z in range(-70, -66):
            k.set(x, 0, z, {'cobbled_deepslate': 3, 'packed_mud': 2, 'polished_tuff': 2})
    k.fill(X - 5, 0, -80, X - 5, 0, SOUTH, 'cobbled_deepslate')
    hall(k)
    annex(k)
    bones(k)
    inside(k)
    for s in (-1, 1):
        plate(k, X + 2 * s, 3, -70, 'south', *(('HUNT LODGE', 'Bounties and', 'trophies') if s < 0 else ('OLD MARROW', 'She carried the', 'first hunters', 'into town')), wall=TIMBER)
    plate(k, AX - 1, 3, -69, 'south', 'BOUNTY ALTAR', 'Take a contract', 'on a specimen', wall=TIMBER)
    plate(k, X + 3, 2, -72, 'west', 'BOUNTY ALTAR', 'In the tower', wall=TIMBER)
    k.marker('hunt_lodge.door', X, 1, -66, 'south')
    k.mark('fireside', X + 2, 1, -73).mark('altar_floor', AX - 1, 1, AZ).mark('loft', X + 2, 6, -77).mark('saddle', X, 15, -72)
    k.entrance(X, 1, -67).entrance(AX, 1, -70)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
