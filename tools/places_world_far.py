"""The sites further out: the redoubt of a later Division and five buildings the copy got wrong.

Written out by tools/places_world.py, never by hand.
"""

import math

from craft import BACK, DIRS
from places_world import DIM, LAMP, Works
from places_world_labs import climb

BURNT = {'smooth_basalt': 4, 'blackstone': 3, 'cobbled_deepslate': 2, 'tuff': 1}
MID = (24, 30)


def far_out(x, z):
    """How far a place is from the middle of the redoubt, measured on eight sides."""
    dx, dz = abs(x - MID[0]), abs(z - MID[1])
    return max(dx, dz, (dx + dz) * 0.7071)


def side_of(x, z):
    """Which face of the redoubt a place belongs to and how far along it lies, with the middle of the face at 0."""
    dx, dz = x - MID[0], z - MID[1]
    if dz < 0 and (abs(dx) + abs(dz)) * 0.7071 > max(abs(dx), abs(dz)):
        return ('nw', dx - dz) if dx < 0 else ('ne', dx + dz)
    if abs(dx) >= abs(dz):
        return ('w' if dx < 0 else 'e'), dz
    return ('n' if dz < 0 else 's'), dx


# Height and shade of the two plates of each face, the lower half of the face first. None is the one that is lying outside.
PLATES = {'w': ((17, 2), (12, 0)), 'nw': ((14, 4), (18, 1)), 'n': ((15, 0), (19, 3)), 'ne': (None, (16, 1)), 'e': ((18, 2), (13, 4))}
SHADES = ('waxed_oxidized_cut_copper', 'waxed_weathered_cut_copper', 'light_gray_concrete', 'waxed_oxidized_cut_copper', 'waxed_exposed_cut_copper')


def last_position():
    """A wall of plates that faces north, and what came from the south."""
    k = Works('last_position', (52, 42, 48),
              "LORE: a later Division held here (LORE section 1 item 7 and the row on bodies in armour, far out and in the copies). They took plating off the ring and stood it on end round five sides "
              "of a gun made out of coils, everything facing north. Nothing on the north side has a scratch and the cover is still on the muzzle. A burnt furrow comes in from the south. It goes "
              "through the tractor that towed the gun, past the gun and out through the wall, and the plate that stood there lies outside on its face. The powered armour still stands at its posts with "
              "nobody inside. One of them has turned round. PURPOSE: a hazardous set piece and loot stop far out; the armour stands (markers) hold salvage gear. ROUTES: in from the west and the "
              "east behind a traverse, from the south along the furrow, from the north over the fallen plate and through the breach. Steps up to the walk behind the plates on both sides, a bridge "
              "from there to the turntable, a ladder to the lookout, rooms under the walk. The strongbox is in the room under the gun. SCALE: 52x42x48, the wall 19 from the middle and up to 19 "
              "high, the barrel 41 long.")
    k.ways_in((0, 1, 41), (51, 1, 41), (22, 1, 47), (41, 1, 0))
    redoubt_wall(k)
    redoubt_walk(k)
    redoubt_gun(k)
    redoubt_cellar(k)
    redoubt_yard(k)
    redoubt_ground(k)
    return k


def in_breach(x, z, wide=0.0):
    """True where the thing went through the wall."""
    side, u = side_of(x, z)
    return side == 'ne' and u < -0.5 + wide or side == 'n' and u > 8 - wide


def redoubt_wall(k):
    """Nine plates on end with a proud frame, a slit to look through and the number each had on the ring."""
    for x in range(52):
        for z in range(MID[1] + 8):
            d = far_out(x, z)
            if not 18.4 <= d < 20.95:
                continue
            side, u = side_of(x, z)
            reach = 11 if len(side) == 2 else 8
            here = PLATES[side][0 if u < 0 else 1]
            seam = abs(u) < 1 or abs(u) >= reach - (0 if len(side) == 2 else 0)
            if in_breach(x, z) or here is None:
                continue
            high, shade = here
            t = abs(abs(u) - reach / 2) / (reach / 2)
            top = high - (3 if t > 0.86 else 1 if t > 0.6 else 0)
            for y in range(1, top + 1):
                if d < 19.9:
                    slit = y == 7 and t < 0.45
                    k.set(x, y, z, 'air' if slit else 'polished_deepslate' if seam else SHADES[shade])
                elif t > 0.72 and y < top or y in (3, high - 4):
                    if not (y == high - 4 and side == 'n'):
                        k.set(x, y, z, 'polished_deepslate')
    for x, y, z, out, text in ((30, 9, 11, 'north', '3'), (21, 8, 11, 'north', '9'), (5, 9, 25, 'west', '6'), (43, 10, 27, 'east', '1')):
        k.number(x, y, z, out, text)
    # The one that went out lies on its face in front of the hole.
    for x in range(30, 38):
        for z in range(0, 14):
            edge = x in (30, 37)
            if (x, z) in ((30, 0), (37, 0), (30, 13), (31, 13), (37, 13)):
                continue
            k.set(x, 0, z, 'coarse_dirt').set(x, 1 if z > 2 else 2, z, 'polished_deepslate' if edge or z in (3, 11) else SHADES[0])
            if z <= 2:
                k.set(x, 1, z, 'polished_deepslate' if edge else SHADES[0])
    for row, bits in enumerate(('111', '001', '010', '010', '010')):
        for col, bit in enumerate(bits):
            if bit == '1':
                k.set(35 - col, 1, 9 - row, 'orange_concrete')
    return k


def redoubt_walk(k):
    """The walk behind the plates, the rooms under it, the steps and the lookout at its west end."""
    for x in range(52):
        for z in range(MID[1] + 8):
            d = far_out(x, z)
            if not 14.6 <= d < 18.4 or in_breach(x, z, 1.5 + k.noise(x, z, 1.9)):
                continue
            side, u = side_of(x, z)
            lip = d < 15.7
            k.set(x, 0, z, 'spruce_planks' if not lip else 'stripped_spruce_wood[axis=y]')
            wall = side + str(int(u) // 4)
            corner = abs(u) >= (10 if len(side) == 2 else 8)
            for y in range(1, 5):
                post = (int(u) % 4 == 0 if len(side) == 1 else int(u) % 6 in (0, 1))
                k.set(x, y, z, ('stripped_spruce_wood[axis=y]' if post or corner else 'spruce_planks' if y != 2 else 'stripped_spruce_wood[axis=%s]' % ('x' if side == 'n' else 'z')) if lip else
                      'mud_bricks' if corner and len(side) == 1 else 'air')
            k.set(x, 5, z, 'stripped_spruce_wood[axis=%s]' % ('x' if side == 'n' else 'z') if lip else 'spruce_planks' if k.pick((x, z, wall), {'a': 6, 'b': 1}) == 'a' else 'mud_bricks')
            k.air(x, 6, z, x, 9, z)
            if lip and d < 15.2 and int(u) % 7 < 4:
                k.set(x, 6, z, 'mud_brick_slab[type=bottom]')
    # Three rooms under the walk that have a door, and what each was for.
    for x, z in ((9, 27), (9, 28)):
        k.air(x, 1, z, x, 3, z)
    for x, z in ((23, 15), (24, 15)):
        k.air(x, 1, z, x, 3, z)
    for x, z in ((39, 31), (39, 32)):
        k.air(x, 1, z, x, 3, z)
    # West: where they slept, seven to a room.
    for z in (24, 31, 34):
        k.bed(6, 1, z, 'north', 'gray')
    k.set(6, 1, 29, 'barrel[facing=up]').set(6, 2, 29, 'lantern').set(8, 1, 36, 'light_gray_wool').set(7, 1, 36, 'light_gray_wool').set(8, 1, 22, 'spruce_trapdoor[facing=west,half=bottom,open=true]').set(6, 1, 36, 'barrel[facing=up]')
    for z in (26, 27, 33):
        k.set(6, 3, z, 'spruce_slab[type=top]')
    k.set(8, 4, 25, LAMP).set(7, 4, 33, DIM)
    # North: the charges for the gun, in racks, none of them gone.
    for x in range(17, 30):
        if x in (20, 26):
            k.fill(x, 1, 12, x, 3, 12, 'polished_deepslate')
        elif x not in (22, 23, 24):
            k.fill(x, 1, 12, x, 1, 12, 'polished_deepslate').set(x, 2, 12, 'verdant_froglight[axis=y]' if x < 26 else 'iron_bars').set(x, 3, 12, 'iron_bars' if x < 26 else 'air')
    k.set(28, 1, 13, 'barrel[facing=up]').set(29, 1, 14, 'spruce_planks').set(18, 1, 14, 'barrel[facing=north]').set(28, 2, 13, 'lantern')
    # East: the bench where the armour was kept going.
    k.fill(42, 1, 28, 42, 1, 30, 'smithing_table').set(42, 1, 31, 'blast_furnace[facing=west]').set(42, 2, 31, 'iron_chain[axis=y]').set(42, 3, 31, 'iron_chain[axis=y]').set(42, 2, 28, 'waxed_weathered_copper_grate').set(42, 2, 30, 'lantern')
    k.set(42, 1, 34, 'anvil[facing=north]').set(41, 1, 36, 'waxed_weathered_cut_copper').set(42, 1, 36, 'barrel[facing=up]').set(42, 2, 36, 'waxed_oxidized_cut_copper_slab[type=bottom]').set(42, 1, 25, 'composter').set(41, 4, 34, LAMP)
    # Steps up, one on each side of the breach.
    for x0 in (10, 37):
        k.flight(x0, 1, 35, 'north', 5, 2, 'spruce_stairs', under='spruce_planks')
        k.fill(x0, 1, 29, x0 + 1, 4, 30, 'spruce_planks').fill(x0, 5, 29, x0 + 1, 5, 30, 'spruce_planks').air(x0, 6, 29, x0 + 1, 9, 34)
        for z in (29, 30):
            k.air(9 if x0 == 10 else 39, 6, z, 9 if x0 == 10 else 39, 6, z)
    k.air(9, 1, 27, 9, 3, 28)
    # A bridge from the walk to the turntable.
    for z in range(16, 24):
        for x in (17, 18):
            k.set(x, 5, z, 'spruce_planks').air(x, 6, z, x, 9, z)
        for x in (16, 19):
            if z < 22:
                k.set(x, 5, z, 'spruce_slab[type=top]' if z % 3 else 'stripped_spruce_wood[axis=y]').set(x, 6, z, 'spruce_fence')
    for x in (16, 19):
        k.fill(x, 1, 18, x, 4, 18, 'stripped_spruce_log[axis=y]')
    # The lookout.
    for x in (5, 9):
        for z in (33, 37):
            k.fill(x, 6, z, x, 24, z, 'stripped_spruce_log[axis=y]')
    for y0 in (7, 13):
        for a, b in (((5, y0, 33), (5, y0 + 4, 37)), ((9, y0, 37), (9, y0 + 4, 33)), ((5, y0 + 4, 37), (9, y0, 37))):
            k.beam(a, b, 'spruce_fence')
    k.fill(3, 19, 31, 11, 19, 39, 'spruce_planks')
    for x in range(3, 12):
        for z in range(31, 40):
            if x in (3, 11) or z in (31, 39):
                front = z == 31 or x == 3
                corner = x in (3, 11) and z in (31, 39)
                k.set(x, 20, z, 'waxed_oxidized_cut_copper' if front else 'spruce_fence' if not corner else 'stripped_spruce_log[axis=y]')
                if front:
                    k.set(x, 21, z, 'waxed_oxidized_cut_copper' if (x + z) % 4 == 0 or corner else 'air').set(x, 22, z, 'waxed_oxidized_cut_copper')
                elif corner:
                    k.fill(x, 21, z, x, 23, z, 'stripped_spruce_log[axis=y]')
    k.fill(2, 24, 30, 12, 24, 40, 'spruce_slab[type=bottom]').fill(4, 24, 32, 10, 24, 38, 'spruce_planks').fill(5, 25, 33, 9, 25, 37, 'spruce_slab[type=bottom]')
    k.fill(7, 6, 37, 7, 19, 37, 'stripped_spruce_log[axis=y]')
    for y in range(6, 20):
        k.set(7, y, 36, 'ladder[facing=north]')
    k.air(7, 20, 36, 7, 22, 36).set(7, 20, 37, 'spruce_fence').set(9, 20, 33, 'spruce_stairs[facing=south]').set(4, 20, 38, 'barrel[facing=up]').set(4, 21, 38, LAMP).set(9, 20, 38, 'light_gray_wool').set(8, 20, 38, 'light_gray_carpet')
    k.fill(7, 26, 35, 7, 37, 35, 'andesite_wall').set(7, 38, 35, 'waxed_lightning_rod[facing=up]')
    for i, w in enumerate((7, 8, 7, 5, 6)):
        for j in range(w):
            k.set(8 + j, 36 - i + (1 if j > 4 else 0), 35, 'orange_wool' if i != 2 else 'white_wool')
    return k


def redoubt_gun(k):
    """The gun on its turntable, with the cover still on the muzzle."""
    cx, cz = MID
    k.disc(cx, 0, cz, 8.4, 'polished_deepslate').drum(cx, 1, 4, cz, 8, {'light_gray_concrete': 4, 'smooth_stone': 1, 'andesite': 2})
    for i in range(16):
        a = math.tau * (i + 0.5) / 16
        k.fill(round(cx + math.cos(a) * 8.4), 1, round(cz + math.sin(a) * 8.4), round(cx + math.cos(a) * 8.4), 4, round(cz + math.sin(a) * 8.4), 'polished_deepslate')
    k.disc(cx, 5, cz, 8.4, 'polished_deepslate').disc(cx, 5, cz, 7.4, 'light_gray_concrete').disc(cx, 5, cz, 6.3, 'waxed_exposed_cut_copper', inner=5.3).disc(cx, 5, cz, 5.3, 'polished_deepslate')
    for x in range(cx - 9, cx + 10):
        for z in range(cz - 9, cz + 10):
            if math.hypot(x - cx, z - cz) < 8.6:
                k.air(x, 6, z, x, 9, z)
    # Two cheeks and a cog on each to raise it.
    for x in (cx - 4, cx + 4):
        for y in range(6, 15):
            half = 6.2 - (y - 6) * 0.55
            for z in range(cz - 6, cz + 9):
                if abs(z - (cz + 1)) <= half and math.hypot(x - cx, z - cz) < 8.4:
                    k.set(x, y, z, 'gray_concrete' if abs(z - (cz + 1)) < half - 1.2 and y > 6 else 'polished_deepslate')
    for x in (cx - 5, cx + 5):
        k.wheel(x, 12, cz + 1, 4, 'x', 'waxed_exposed_cut_copper', 'waxed_weathered_cut_copper', hub='orange_concrete', teeth=12, tooth='waxed_exposed_cut_copper')
    # The barrel.
    a, e = (cx, 8, cz + 5), (0, 0.7071, -0.7071)
    for x in range(cx - 5, cx + 6):
        for y in range(5, 42):
            for z in range(0, cz + 10):
                s = (y - a[1]) * e[1] + (z - a[2]) * e[2]
                if not -1.5 <= s <= 41:
                    continue
                q = math.hypot(x - a[0], (y - a[1]) * e[2] - (z - a[2]) * e[1])
                n = (s - 11) % 6
                if s < 8:
                    wide, block = 3.1, 'polished_deepslate' if int(s + 2) % 4 == 0 or q > 2.9 else 'gray_concrete'
                elif s > 37.4:
                    wide, block = 3.6, 'orange_wool'
                elif s > 36:
                    wide, block = 3.0, 'white_wool'
                elif n < 2.4:
                    wide, block = 3.3, 'waxed_cut_copper' if q > 2.4 else 'polished_deepslate'
                else:
                    wide, block = 1.7, 'light_gray_concrete'
                    if abs(abs(x - cx) - 2) < 0.4 and q < 2.9 and q > 2.2:
                        k.set(x, y, z, 'waxed_weathered_copper_grate')
                if q <= wide:
                    k.set(x, y, z, block)
    k.disc(cx, 10, cz + 7, 0, 'orange_concrete')
    # The strap that nobody undid.
    k.fill(cx - 3, 30, 9, cx - 3, 33, 9, 'iron_chain[axis=y]').fill(cx + 3, 28, 9, cx + 3, 33, 9, 'iron_chain[axis=y]')
    # A shield for the crew.
    for x in range(cx - 6, cx + 7):
        for y in range(6, 12):
            t = abs(x - cx)
            if y > 11 - max(0, t - 3) * 0.9:
                continue
            z = cz - 6 + (0 if t < 3 else 1 if t < 5 else 2)
            k.set(x, y, z, 'air' if y == 7 and t in (2, 3) else 'waxed_weathered_cut_copper' if t not in (0, 6) else 'polished_deepslate')
    # What the crew had up here.
    k.set(cx - 6, 6, cz + 2, 'gray_wool_stairs[facing=south]').set(cx - 6, 6, cz, 'grindstone[face=floor,facing=north]').set(cx - 5, 6, cz - 3, 'waxed_weathered_copper_grate').set(cx - 5, 7, cz - 3, 'lantern')
    k.set(cx + 6, 6, cz + 2, 'barrel[facing=up]').set(cx + 6, 6, cz + 1, 'barrel[facing=west]').set(cx + 6, 7, cz + 2, DIM).set(cx + 2, 6, cz - 4, 'barrel[facing=up]').set(cx + 5, 6, cz - 3, 'spruce_slab[type=bottom]')
    k.flight(cx - 5, 1, cz + 12, 'north', 5, 3, 'spruce_stairs')
    k.fill(cx - 5, 5, cz + 6, cx - 3, 5, cz + 7, 'polished_deepslate').air(cx - 5, 6, cz + 5, cx - 3, 8, cz + 7)
    return k


def redoubt_cellar(k):
    """The round room under the gun: the pivot, a map with the north filled in, bunks and the strongbox."""
    cx, cz = MID
    k.air(cx + 1, 1, cz + 6, cx + 2, 3, cz + 9)
    k.fill(cx, 1, cz + 8, cx, 3, cz + 8, 'stripped_spruce_log[axis=y]').fill(cx + 3, 1, cz + 8, cx + 3, 3, cz + 8, 'stripped_spruce_log[axis=y]').fill(cx, 4, cz + 8, cx + 3, 4, cz + 8, 'stripped_spruce_log[axis=x]')
    k.disc(cx, 0, cz, 7.4, 'spruce_planks').disc(cx, 0, cz, 3.2, 'polished_deepslate')
    for y in range(1, 5):
        k.disc(cx, y, cz, 1.6, 'waxed_exposed_cut_copper' if y == 3 else 'polished_deepslate')
    k.fill(cx - 1, 2, cz + 2, cx + 1, 2, cz + 2, 'air')
    for a in range(0, 360, 45):
        t = math.radians(a + 22.5)
        k.beam((cx + math.cos(t) * 2, 4, cz + math.sin(t) * 2), (cx + math.cos(t) * 6.6, 4, cz + math.sin(t) * 6.6), 'stripped_spruce_wood[axis=y]')
    for x, z, lamp in ((cx + 4, cz + 4, LAMP), (cx - 4, cz + 4, 'lantern[hanging=true]'), (cx - 4, cz - 4, 'lantern[hanging=true]'), (cx + 4, cz - 3, 'lantern[hanging=true]')):
        k.set(x, 4, z, lamp)
    # The map. Every pin is in the north.
    k.fill(cx + 4, 1, cz - 2, cx + 5, 1, cz + 1, 'spruce_slab[type=top]')
    for x, z, c in ((cx + 4, cz - 2, 'orange'), (cx + 5, cz - 2, 'orange'), (cx + 4, cz - 1, 'white'), (cx + 5, cz - 1, 'light_gray'), (cx + 4, cz, 'white'), (cx + 5, cz, 'white'), (cx + 5, cz + 1, 'light_gray')):
        k.set(x, 2, z, c + '_carpet')
    k.set(cx + 4, 2, cz + 1, 'lantern').chair(cx + 4, 1, cz + 3, 'north', 'spruce_stairs')
    k.bed(cx - 6, 1, cz + 1, 'north', 'gray').bed(cx - 6, 1, cz - 2, 'north', 'gray').set(cx - 5, 1, cz + 3, 'barrel[facing=up]').set(cx - 5, 2, cz + 3, 'candle[candles=3,lit=true]').set(cx - 6, 3, cz, 'spruce_slab[type=top]').set(cx - 6, 3, cz + 1, 'spruce_slab[type=top]')
    k.fill(cx + 3, 1, cz - 6, cx + 3, 1, cz - 5, 'polished_deepslate').set(cx + 3, 2, cz - 6, 'observer[facing=north]').set(cx + 3, 2, cz - 5, LAMP).set(cx - 3, 1, cz - 5, 'polished_deepslate').set(cx - 3, 2, cz - 5, DIM).set(cx - 4, 1, cz - 5, 'barrel[facing=up]')
    k.loot(cx, 1, cz - 6, 'south', 'last_position_strongbox').air(cx, 2, cz - 6, cx, 3, cz - 5).set(cx - 1, 1, cz - 6, 'chiseled_polished_blackstone').set(cx + 1, 1, cz - 6, 'chiseled_polished_blackstone')
    return k


def redoubt_yard(k):
    """The tractor the furrow went through, the traverses, a kitchen by the steps and the armour at its posts."""
    # The tractor: three parts of it are still there.
    for x in range(27, 46):
        gone = 32.4 + 0.9 * k.noise(x, 3, 1.3) < x < 38.2
        if gone or x > 43 or x < 28:
            continue
        for z in range(41, 46):
            for y in range(1, 5):
                wheel = z in (41, 45)
                if wheel:
                    r = min(math.hypot(x - wx, (y - 2) * 1.0) for wx in (30, 41))
                    if r <= (2.3 if x < 36 else 1.8):
                        k.set(x, y, z, 'black_concrete' if r > 1.1 else 'waxed_weathered_cut_copper')
                elif y == 1:
                    k.set(x, y, z, 'polished_deepslate')
                elif y == 2:
                    k.set(x, y, z, 'orange_concrete')
                elif y == 3:
                    k.set(x, y, z, 'orange_concrete' if x > 38 or x == 28 else 'air')
                elif y == 4 and x > 39:
                    k.set(x, y, z, 'gray_concrete')
    k.set(30, 3, 43, 'gray_wool_stairs[facing=west]').set(28, 4, 42, 'light_gray_stained_glass_pane').set(28, 4, 43, 'light_gray_stained_glass_pane').set(28, 4, 44, 'light_gray_stained_glass_pane')
    k.fill(41, 5, 42, 41, 6, 42, 'waxed_weathered_copper_grate')
    # The traverses, so that nobody can look straight in.
    for x0, out in ((4, 3), (47, 48)):
        for z in range(38, 45):
            top = 4 - (abs(z - 41) > 2)
            k.fill(x0, 1, z, x0, top, z, 'mud_bricks').set(x0, top + 1, z, 'mud_brick_slab[type=bottom]').fill(out, 1, z, out, max(1, top - 2), z, 'coarse_dirt')
    # The kitchen: a stove, a pot, a table for eight and seven bowls.
    k.set(13, 1, 41, 'cobblestone').set(14, 1, 41, 'smoker[facing=south]').set(15, 1, 41, 'cauldron').set(14, 2, 41, 'cobblestone_wall').set(14, 3, 41, 'cobblestone_wall').set(14, 4, 41, 'iron_chain[axis=y]')
    k.fill(11, 1, 44, 15, 1, 44, 'spruce_slab[type=top]')
    for x in range(11, 16):
        k.set(x, 1, 45, 'spruce_stairs[facing=south]').set(x, 1, 43, 'spruce_stairs[facing=north]' if x != 14 else 'air')
    k.set(11, 2, 44, 'white_candle[candles=2,lit=true]').set(13, 2, 44, 'flower_pot').set(15, 2, 44, 'flower_pot').set(17, 1, 44, 'barrel[facing=up]').set(17, 1, 45, 'composter')
    for x in (10, 18):
        k.fill(x, 1, 42, x, 4, 42, 'spruce_fence').fill(x, 1, 46, x, 3, 46, 'spruce_fence')
    for x in range(10, 19):
        for z in range(41, 47):
            k.set(x, 5 if z < 44 else 4, z, 'light_gray_wool' if (x, z) not in ((12, 45), (13, 45), (13, 46), (18, 46)) and not (x in (13, 14, 15) and z == 41) else 'air')
    # A lamp on the east end of the wall, still pointed the right way.
    k.fill(41, 6, 36, 41, 9, 36, 'stripped_spruce_log[axis=y]').fill(40, 10, 34, 42, 12, 36, 'gray_concrete').fill(40, 10, 33, 42, 12, 33, 'ochre_froglight').set(41, 11, 33, 'ochre_froglight')
    # The armour at its posts.
    for x, z, yaw in ((6, 26, 90), (11, 18, 135), (14, 15, 135), (20, 12, 180), (28, 12, 0), (40, 21, 225), (42, 32, 270)):
        k.air(x, 6, z, x, 7, z)
        k.stand(x, 6, z, yaw, 'plate')
    return k


def furrow(k, x, z):
    """How far a place is from the middle of the burn: straight in from the south and out through the wall."""
    return abs(x - (37.0 - (47 - z) * 0.075)) + 0.55 * k.noise(x, z, 0.8, 9)


def redoubt_ground(k):
    for x in range(52):
        for z in range(48):
            burn = furrow(k, x, z)
            if z > 13 and burn < 3 and k.free(x, 0, z):
                k.set(x, 0, z, k.pick((x // 2, z // 2), BURNT) if burn < 2 or k.rng.random() < 0.6 else 'coarse_dirt')

    def height(x, z):
        d = far_out(x, z)
        edge = min(x, z, 51 - x, 47 - z)
        burn = furrow(k, x, z)
        rough = k.noise(x, z, 0.5)
        h = 0.35 if d < 19 + 1.2 * rough or abs(z - 41) < 2 or 20 < x < 24 and z > 30 else 0
        if d >= 19.9 and z < 40:
            fall = max(0, z - 36) * 1.1
            h = max(h, 4.6 - (d - 19.9) * 0.85 + 0.5 * rough - fall)
            if side_of(x, z)[0] == 'ne' or z < 14 and x > 28:
                h = min(h, max(0.3, (abs(x - 33.5) - 4.5) * 0.9))
        for px, pz, r, top in ((3, 41, 3.4, 3.2), (48, 41, 3.4, 3.2), (24, 45, 3, 1.4), (45, 45, 3, 1.6)):
            h = max(h, top - math.hypot(x - px, z - pz) * top / r + 0.4 * k.noise(x, z, 0.6, 5))
        if burn < 4.4 and z > 14:
            h = 0 if burn < 3 else max(h, 1.3 - abs(burn - 3.6))
        return min(h, 0.45 + edge * 0.9)

    def soil(x, z):
        d = far_out(x, z)
        if d < 14.6:
            return 'gravel' if k.noise(x, z, 0.4, 3) > 0.1 else 'packed_mud' if k.noise(x, z, 0.5, 8) > -0.2 else 'coarse_dirt'
        return k.soil(x, z)
    k.heap(height, soil=soil)
    # Boards over the mud on the ways people walked.
    for a, b in (((11, 38), (20, 42)), ((17, 24), (17, 40))):
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        for i in range(n + 1):
            x, z = round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)
            if i % 5 != 4:
                k.set(x, 0, z, 'spruce_planks').set(x + 1, 0, z, 'spruce_planks')
    k.scatter(12, 16, 36, 46, 1, ('mud_brick_slab[type=bottom]', 'cobbled_deepslate_slab[type=bottom]', 'dead_bush'), 0.012)
    return k


WET = {'mossy_cobblestone': 4, 'tuff': 3, 'cobbled_deepslate': 2, 'dark_prismarine': 1, 'prismarine_bricks': 1}
TIDE = {'calcite': 2, 'diorite': 2, 'dead_bubble_coral_block': 2, 'tuff': 1}
DRY = {'stone': 4, 'andesite': 4, 'cobblestone': 2}


def sea_stone(y, dry=DRY, wet=WET):
    """What a wall of the harbour looks like at a height. The water stood in the middle of the sixth block."""
    return wet if y < 6 else TIDE if y == 6 else dry


def inland_lighthouse():
    """A lighthouse on its rock with its boats still afloat. The sea was left out."""
    k = Works('inland_lighthouse', (46, 45, 36),
              "LORE: a place the copy got wrong (LORE 7, Miscopied places). A lighthouse on its rock with everything a sea needs and no sea. The tide mark goes round the rock at one height. A "
              "fishing boat, a dinghy and a buoy lie at their moorings at that height with nothing under them. The lens came out at twice the size, so it stands where the lamp room was and "
              "wears the roof as a hat. The keeper put blue glass in the window that used to have the view. The "
              "Lamp Room suit is this lamp at the wrong size and the Kept Light mob is this lamp walking. PURPOSE: a landmark that is visible from far off, day and night, with a climb and a chest "
              "at the top. ROUTES: from the north up the steps in the rock, from the east up the harbour stair, from the south under the boat's keel or up the iron ladder on the quay. The tower door is in "
              "the yard, a stair winds up past the store and comes out inside the lens beside the lamp. A pane is missing there and lets out onto the gallery. A plank goes from the quay to the boat. "
              "SCALE: 46x45x36, the rock 9 high, the tower 20 on top of it, the lens 11 across.")
    k.ways_in((19, 1, 0), (24, 1, 35), (45, 1, 23), (0, 1, 16))
    lighthouse_rock(k)
    lighthouse_tower(k)
    lighthouse_lens(k)
    lighthouse_cottage(k)
    lighthouse_boats(k)
    lighthouse_ground(k)
    return k


def rock_high(k, x, z):
    e = math.hypot((x - 22.5) / 16.5, (z - 13.5) / 10.5) + 0.07 * k.noise(x, z, 0.45) + 0.04 * k.noise(x, z, 1.4, 5)
    return min(9, int((1.13 - e) * 33))


def lighthouse_rock(k):
    """The rock with its tide mark, the quay along its south side and the steps."""
    for x in range(46):
        for z in range(36):
            h = rock_high(k, x, z)
            for y in range(0, h + 1):
                k.set(x, y, z, k.pick((x // 2, y // 2, z // 2), sea_stone(y)) if y != h or h < 9 else {'stone': 3, 'andesite': 3, 'cobblestone': 1, 'gravel': 1})
            if 0 < h < 5 and k.rng.random() < 0.10:
                k.set(x, h + 1, z, k.rng.choice(['dead_tube_coral_fan[waterlogged=false]', 'dead_horn_coral[waterlogged=false]', 'dead_bubble_coral[waterlogged=false]', 'sea_pickle[pickles=2,waterlogged=false]']))
    # The quay.
    for x in range(5, 36):
        for z in range(20, 26):
            for y in range(0, 9):
                face = z == 25 or x in (5, 35)
                if y == 8:
                    k.set(x, y, z, 'polished_andesite' if face or z == 20 and x > 21 else {'stone_bricks': 5, 'cracked_stone_bricks': 1, 'andesite': 1})
                else:
                    k.set(x, y, z, k.pick((x // 2, y, z), sea_stone(y, {'stone_bricks': 4, 'andesite': 1}, {'mossy_stone_bricks': 4, 'dark_prismarine': 1, 'tuff': 1})))
            k.air(x, 9, z, x, 12, z)
    for x in range(5, 36, 6):
        for y in range(0, 7):
            k.set(x, y, 26, k.pick((x, y), sea_stone(y, {'polished_andesite': 1}, {'mossy_stone_bricks': 2, 'mossy_cobblestone': 1})))
        k.set(x, 7, 26, 'stone_brick_stairs[facing=north]')
    for x in (8, 14, 20, 26, 32):
        k.set(x, 9, 25, 'polished_blackstone_wall').set(x, 10, 25, 'polished_blackstone_slab[type=bottom]')
    for y in range(1, 9):
        k.set(23, y, 26, 'ladder[facing=south]')
    k.air(23, 9, 25, 23, 11, 26)
    # The stair on the east end, green up to the mark.
    k.flight(43, 1, 22, 'west', 8, 3, 'stone_brick_stairs', under='stone_bricks')
    for x in range(36, 44):
        for z in range(20, 23):
            for y in range(0, 7):
                if k.get(x, y, z) == 'stone_bricks':
                    k.set(x, y, z, k.pick((x, y, z), sea_stone(y, {'stone_bricks': 1}, {'mossy_stone_bricks': 3, 'mossy_cobblestone': 1})))
                elif 'stairs' in str(k.get(x, y, z)) and y < 6:
                    k.set(x, y, z, 'mossy_stone_brick_stairs[facing=west]')
    k.fill(36, 9, 25, 36, 9, 25, 'air')
    # The steps in the rock on the north side and the yard they come up to.
    k.flight(20, 1, 0, 'south', 9, 3, 'cobblestone_stairs', under='stone')
    for i in range(9):
        for x in (17, 21):
            k.set(x, i + 1, i, k.pick((x, i), sea_stone(i, {'cobblestone': 1}, {'mossy_cobblestone': 1})))
            if i > 1 and i % 3 != 1:
                k.set(x, i + 2, i, 'cobblestone_wall')
    for x in range(17, 22):
        for z in range(9, 20):
            if math.hypot(x - 27, z - 14) > 5.4:
                k.set(x, 9, z, {'stone_bricks': 3, 'andesite': 3, 'cobblestone': 2}).air(x, 10, z, x, 14, z)
    for x in (17, 18, 19):
        k.set(x, 9, 20, 'stone_brick_stairs[facing=north]').air(x, 10, 20, x, 13, 20)
    return k


def tower_wide(y):
    return 5.8 - (y - 10) * 0.095


def lighthouse_tower(k):
    """The tower in its two colours with the stair and what was kept on the way up."""
    cx, cz = 27, 14
    k.disc(cx, 9, cz, 6.6, 'polished_andesite').disc(cx, 8, cz, 6.6, 'stone')
    for y in range(10, 28):
        r = tower_wide(y)
        red = 15 <= y < 19 or 23 <= y < 27
        for x in range(cx - 8, cx + 9):
            for z in range(cz - 8, cz + 9):
                d = math.hypot(x - cx, z - cz)
                if d <= r - 1:
                    k.set(x, y, z, 'air')
                elif d <= r:
                    k.set(x, y, z, 'polished_andesite' if y == 10 else 'red_concrete' if red else {'white_concrete': 7, 'calcite': 1})
                elif d <= r + 0.8 and y in (10,):
                    k.set(x, y, z, 'polished_andesite_stairs[facing=%s]' % ('west' if x - cx > abs(z - cz) else 'east' if cx - x > abs(z - cz) else 'north' if z > cz else 'south'))
    k.disc(cx, 9, cz, 4.8, 'polished_andesite')
    # Floors on the way, a ring wide round the stair.
    for y in (17, 23):
        k.disc(cx, y, cz, tower_wide(y) - 1, 'spruce_planks')
    k.spiral(cx, cz, 10, 28, 'smooth_stone_slab', 'polished_andesite', r=2, turn=0.5)
    # Door and windows.
    k.air(cx - 6, 10, cz, cx - 4, 12, cz)
    k.door(cx - 5, 10, cz, 'west', 'dark_oak_door').set(cx - 6, 9, cz, 'polished_andesite')
    for z in (cz - 1, cz + 1):
        k.fill(cx - 6, 10, z, cx - 6, 12, z, 'polished_andesite')
    k.fill(cx - 6, 13, cz - 1, cx - 6, 13, cz + 1, 'polished_andesite').set(cx - 6, 14, cz, 'lantern').set(cx - 5, 12, cz, 'white_concrete').set(cx - 6, 12, cz, 'air')
    for y, dx, dz, out in ((13, 0, 1, 'south'), (20, 1, 0, 'east'), (20, 0, 1, 'south'), (20, -1, 0, 'west'), (25, 0, -1, 'north'), (25, -1, 0, 'west'), (14, 1, 0, 'east'), (25, 0, 1, 'south')):
        r = tower_wide(y)
        for j in (0, 1):
            for d in range(int(r) - 1, int(r) + 2):
                x, z = cx + dx * d, cz + dz * d
                if r - 1 < d <= r:
                    k.set(x, y + j, z, 'glass_pane')
        d = int(r) + 1
        k.set(cx + dx * d, y - 1, cz + dz * d, 'smooth_stone_slab[type=top]').set(cx + dx * d, y + 2, cz + dz * d, 'smooth_stone_slab[type=bottom]')
    # Below: oil and wick. Above: the chair he sat in and the log.
    for a, y, things in ((40, 10, ('barrel[facing=up]', 'barrel[facing=up]')), (75, 10, ('barrel[facing=up]',)), (300, 10, ('waxed_exposed_copper', 'heavy_weighted_pressure_plate')), (330, 10, ('waxed_exposed_copper',)), (270, 10, ('spruce_shelf[facing=south]',)),
                         (45, 18, ('barrel[facing=up]', 'lantern')), (130, 18, ('oak_shelf[facing=east]',)), (225, 18, ('barrel[facing=up]',)), (315, 18, ('light_gray_wool',)),
                         (45, 24, ('lectern[facing=west]',)), (135, 24, ('barrel[facing=up]', 'candle[candles=3,lit=true]')), (225, 24, ('spruce_stairs[facing=south]',)), (315, 24, ('cartography_table',))):
        r = tower_wide(y) - 1.5
        x, z = round(cx + math.cos(math.radians(a)) * r), round(cz + math.sin(math.radians(a)) * r)
        for j, thing in enumerate(things):
            if k.empty(x, y + j, z):
                k.set(x, y + j, z, thing)
    for x, y, z in ((3, 16, 1), (-3, 16, -1), (1, 22, 3), (-1, 22, -3), (3, 27, -1), (-3, 27, 1), (2, 13, -3)):
        k.set(cx + x, y, cz + z, 'lantern[hanging=true]' if y != 13 else LAMP)
    # The gallery on its corbels.
    for y, r in ((25, 4.9), (26, 5.6), (27, 6.4)):
        for x in range(cx - 8, cx + 9):
            for z in range(cz - 8, cz + 9):
                d = math.hypot(x - cx, z - cz)
                a = math.degrees(math.atan2(z - cz, x - cx)) % 30
                if tower_wide(y) < d <= r and (y == 27 or a < 11 or a > 19):
                    k.set(x, y, z, 'polished_andesite')
    for x in range(cx - 9, cx + 10):
        for z in range(cz - 9, cz + 10):
            d = math.hypot(x - cx, z - cz)
            if d <= 7.5 and not (d <= 2.35 and (x, z) != (cx, cz)):
                k.set(x, 28, z, 'polished_deepslate' if d > 6.5 else 'smooth_stone')
            if 6.5 < d <= 7.5:
                k.set(x, 29, z, 'iron_bars')
    return k


LENS = {29: 4.7, 30: 4.8, 31: 5.3, 32: 6.0, 33: 6.7, 34: 7.1, 35: 7.2, 36: 7.1, 37: 6.7, 38: 6.0, 39: 5.0, 40: 3.6}


def lighthouse_lens(k):
    """The lens at twice its size, with the old lamp room round its feet and the roof on top of it."""
    cx, cz = 27, 14
    for y, r in LENS.items():
        for x in range(cx - 8, cx + 9):
            for z in range(cz - 8, cz + 9):
                d = math.hypot(x - cx, z - cz)
                if d > r:
                    continue
                shell = d > r - 1 or d > LENS.get(y + 1, 0) and y > 34 or d > LENS.get(y - 1, 9) and y < 35 or y == 40
                if not shell:
                    k.set(x, y, z, 'air')
                    continue
                a = math.degrees(math.atan2(z - cz, x - cx)) % 360
                off = abs((a + 45) % 90 - 45) * math.pi / 180 * r
                eye = math.hypot(off, y - 35)
                rib = abs(a % 45 - 22.5) * math.pi / 180 * r < 0.55
                k.set(x, y, z, 'waxed_cut_copper' if y == 29 or rib else 'ochre_froglight' if eye < 0.8 else 'yellow_stained_glass' if eye < 2.2 else 'waxed_exposed_cut_copper' if eye < 3.0 else
                      'white_stained_glass' if y % 2 else 'light_blue_stained_glass')
    # The lamp on its post, too small for all that glass.
    k.fill(cx, 29, cz, cx, 32, cz, 'polished_andesite').ball(cx, 34, cz, 1.3, 'ochre_froglight').set(cx, 36, cz, 'waxed_copper_block').fill(cx, 37, cz, cx, 39, cz, 'iron_chain[axis=y]')
    # The pane that is out, and the frame it used to have.
    k.air(cx - 1, 29, cz + 4, cx + 1, 31, cz + 5)
    k.set(cx + 2, 29, cz + 5, 'white_stained_glass').set(cx - 3, 29, cz + 5, 'light_blue_stained_glass_pane')
    for i in range(8):
        a = math.radians(45 * i + 8)
        x, z = cx + math.cos(a) * 5.4, cz + math.sin(a) * 5.4
        if i == 2:
            continue
        k.fill(round(x), 29, round(z), round(x), 29 + i % 3, round(z), 'iron_bars')
    # The roof, a hat now, and not straight.
    for y, r, ox, oz in ((41, 4.2, 1, 0), (42, 3.2, 1, 0), (43, 1.9, 0, 0)):
        for x in range(cx - 6, cx + 8):
            for z in range(cz - 6, cz + 7):
                d = math.hypot(x - cx - ox, z - cz - oz)
                tilt = (x - cx - ox) * 0.16
                if d <= r and k.empty(x, round(y - tilt), z):
                    k.set(x, round(y - tilt), z, 'polished_deepslate' if y == 41 and d > r - 1 else 'waxed_oxidized_cut_copper')
    k.set(cx, 44, cz, 'waxed_oxidized_lightning_rod[facing=up]')
    k.loot(cx - 3, 29, cz, 'east', 'keeper_locker').set(cx + 3, 29, cz, 'barrel[facing=up]').set(cx + 3, 30, cz, 'lantern')
    return k


def lighthouse_cottage(k):
    """Two rooms and a chimney, a table laid for one, and a window with blue glass in it."""
    k.fill(6, 9, 9, 15, 9, 17, 'stone_bricks').fill(7, 9, 10, 14, 9, 16, 'spruce_planks')
    for x in range(5, 17):
        for z in range(8, 19):
            for y in range(0, 9):
                if k.free(x, y, z) or k.empty(x, y, z):
                    k.set(x, y, z, k.pick((x // 2, y // 2, z // 2), sea_stone(y)))
    k.ring(6, 10, 9, 15, 13, 17, {'white_concrete': 6, 'calcite': 2}).ring(6, 10, 9, 15, 10, 17, 'stone_bricks').air(7, 10, 10, 14, 13, 16)
    for x in (6, 15):
        for z in (9, 17):
            k.fill(x, 10, z, x, 13, z, 'stone_bricks')
    k.gable(6, 9, 15, 17, 14, 'deepslate_tile_stairs', 'white_concrete', axis='x', over=1, ridge='deepslate_tile_slab[type=bottom]', trim='polished_andesite_stairs')
    k.air(7, 14, 10, 14, 14, 16).fill(7, 14, 13, 14, 14, 13, 'stripped_spruce_log[axis=x]')
    k.door(15, 10, 13, 'east', 'dark_oak_door').set(16, 13, 13, 'smooth_stone_slab[type=bottom]').set(16, 12, 14, 'lantern').set(16, 11, 14, 'spruce_fence')
    for x in (8, 9, 12, 13):
        k.set(x, 11, 17, 'glass_pane').set(x, 12, 17, 'glass_pane').set(x, 11, 9, 'glass_pane').set(x, 12, 9, 'glass_pane')
    for x in (8, 12):
        k.set(x, 10, 18, 'spruce_trapdoor[facing=south,half=top,open=false]').set(x + 1, 10, 18, 'spruce_trapdoor[facing=south,half=top,open=false]')
    # The window to the west. This is the one with the view.
    k.fill(6, 11, 12, 6, 12, 14, 'blue_stained_glass').fill(6, 12, 12, 6, 12, 14, 'light_blue_stained_glass').set(8, 10, 13, 'spruce_stairs[facing=east]').set(7, 10, 15, 'barrel[facing=up]').set(7, 11, 15, 'candle[candles=2,lit=true]')
    # Stove, table for one, bed, shelves.
    k.fill(14, 10, 10, 14, 10, 10, 'smoker[facing=south]').set(13, 10, 10, 'barrel[facing=up]').set(13, 11, 10, 'flower_pot').set(12, 10, 10, 'cauldron')
    k.chimney(14, 10, 11, 19, 'stone_bricks')
    k.set(11, 10, 13, 'spruce_fence').set(11, 11, 13, 'spruce_pressure_plate').set(12, 10, 13, 'spruce_stairs[facing=east]')
    k.bed(8, 10, 10, 'east', 'blue').shelves(10, 10, 16, 'north', 3, 3).set(14, 10, 16, 'barrel[facing=north]').set(14, 11, 16, 'lantern').set(10, 13, 13, 'lantern[hanging=true]')
    k.rug(9, 12, 10, 14, 10, 'blue', 'light_gray')
    # The line in the yard: a jersey and one sock.
    k.fill(5, 10, 19, 5, 12, 19, 'spruce_fence').fill(13, 10, 19, 13, 12, 19, 'spruce_fence').fill(6, 12, 19, 12, 12, 19, 'iron_chain[axis=x]').fill(7, 11, 19, 8, 11, 19, 'blue_wool').set(7, 10, 19, 'air').set(11, 11, 19, 'light_gray_wool')
    return k


def lighthouse_boats(k):
    """The boat, the dinghy and the buoy, each at the height the water had."""
    mid = 30
    for x in range(2, 24):
        half = 3.1 if 4 < x < 17 else 2.6 if x <= 4 else 3.1 - (x - 16) * 0.44
        for y in range(4, 10):
            w = half - {4: 2.4, 5: 0.9, 6: 0.3}.get(y, 0)
            if y < 7 and x > 18:
                w -= (7 - y) * (x - 18) * 0.35
            if w < 0.2 or y == 9 and x < 18 or y < 5 and not 4 <= x <= 19 or y > 7 and x > 23:
                continue
            for z in range(mid - 3, mid + 4):
                if abs(z - mid) > w:
                    continue
                inner = abs(z - mid) <= w - 1 and 2 < x < 22 and not (x > 19 and abs(z - mid) > w - 1.4)
                if y > 7 and inner:
                    k.set(x, y, z, 'air')
                elif y == 7 and inner:
                    k.set(x, y, z, 'spruce_planks')
                else:
                    k.set(x, y, z, 'red_concrete' if y < 6 else 'white_concrete' if y in (6, 8, 9) else 'blue_concrete')
    # The wheelhouse, the mast and the winch.
    k.fill(4, 8, 28, 9, 11, 32, 'white_concrete').air(5, 8, 29, 8, 10, 31).fill(3, 11, 27, 10, 11, 33, 'light_gray_concrete').fill(5, 11, 29, 8, 11, 31, 'spruce_planks')
    k.fill(9, 9, 28, 9, 9, 32, 'white_concrete').fill(9, 10, 28, 9, 10, 32, 'glass_pane').fill(5, 10, 28, 8, 10, 28, 'glass_pane').fill(5, 10, 32, 8, 10, 32, 'glass_pane').air(9, 8, 30, 9, 10, 30)
    k.set(8, 8, 31, 'barrel[facing=west]').set(8, 9, 31, 'grindstone[face=floor,facing=west]').set(8, 8, 29, 'spruce_stairs[facing=east]')
    k.set(5, 8, 29, 'light_gray_wool').set(5, 8, 30, 'light_gray_wool').set(5, 8, 31, 'barrel[facing=up]').set(5, 9, 31, 'lantern').set(6, 12, 30, LAMP).fill(8, 12, 32, 8, 14, 32, 'iron_bars')
    k.fill(12, 8, 30, 12, 20, 30, 'stripped_spruce_log[axis=y]').set(12, 21, 30, LAMP)
    k.beam((12, 11, 30), (19, 17, 30), 'stripped_spruce_wood[axis=x]').beam((12, 19, 30), (19, 17, 30), 'iron_chain[axis=x]')
    k.fill(19, 13, 30, 19, 16, 30, 'iron_chain[axis=y]').fill(18, 10, 29, 20, 12, 31, 'brown_wool').set(18, 10, 29, 'air').set(20, 10, 31, 'air').set(18, 12, 31, 'orange_wool').set(20, 12, 29, 'orange_wool').set(19, 9, 30, 'brown_wool')
    k.set(15, 8, 28, 'barrel[facing=up]').set(14, 8, 28, 'barrel[facing=up]').set(15, 8, 32, 'composter').set(16, 8, 32, 'grindstone[face=floor,facing=north]').set(11, 8, 32, 'orange_wool').set(10, 8, 32, 'orange_wool')
    # Her anchor has a good grip on the grass.
    k.fill(24, 2, 30, 24, 8, 30, 'iron_chain[axis=y]').fill(24, 0, 30, 24, 1, 30, 'polished_deepslate').set(23, 1, 30, 'polished_deepslate_stairs[facing=west]').set(25, 1, 30, 'polished_deepslate_stairs[facing=east]').set(23, 9, 30, 'iron_chain[axis=x]').set(24, 9, 30, 'iron_chain[axis=x]')
    # The plank from the quay.
    k.air(11, 9, 25, 12, 11, 25).fill(11, 8, 26, 12, 8, 26, 'spruce_slab[type=top]').set(11, 8, 27, 'spruce_stairs[facing=north]').set(12, 8, 27, 'spruce_stairs[facing=north]').air(11, 9, 27, 12, 11, 28)
    # The dinghy on its painter.
    for x in range(29, 35):
        for z in range(28, 31):
            if x == 34 and z != 29:
                continue
            k.set(x, 6, z, 'spruce_planks')
            if z != 29 or x in (29, 34):
                k.set(x, 7, z, 'spruce_slab[type=bottom]')
    k.set(31, 7, 29, 'spruce_slab[type=bottom]').beam((28, 7, 29), (27, 9, 25), 'iron_chain[axis=z]')
    # The buoy.
    for y, r in ((4, 0.5), (5, 1.3), (6, 1.8), (7, 1.8), (8, 1.1)):
        k.disc(40, y, 30, r, 'red_concrete' if y != 6 else 'white_concrete')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.fill(40 + dx, 9, 30 + dz, 40 + dx, 10, 30 + dz, 'iron_bars')
    k.disc(40, 11, 30, 1.2, 'red_concrete').set(40, 12, 30, LAMP).fill(40, 1, 30, 40, 3, 30, 'iron_chain[axis=y]').fill(39, 0, 29, 41, 0, 31, 'cobbled_deepslate')
    # On the quay: pots, a coil of rope, fish boxes, a derrick and a light at the end.
    for x, z, things in ((8, 21, ('composter', 'composter')), (9, 21, ('composter',)), (9, 22, ('composter',)), (15, 24, ('brown_carpet',)), (22, 22, ('barrel[facing=up]', 'barrel[facing=up]')), (23, 21, ('barrel[facing=south]',)),
                         (28, 23, ('spruce_slab[type=bottom]',)), (29, 23, ('spruce_slab[type=bottom]',)), (31, 21, ('light_gray_wool',)), (32, 21, ('light_gray_wool', 'orange_wool'))):
        for j, thing in enumerate(things):
            k.set(x, 9 + j, z, thing)
    k.fill(26, 9, 24, 26, 15, 24, 'stripped_spruce_log[axis=y]').beam((26, 10, 24), (31, 15, 29), 'spruce_fence').fill(31, 9, 29, 31, 14, 29, 'iron_chain[axis=y]')
    k.fill(6, 9, 23, 6, 12, 23, 'polished_andesite').set(6, 13, 23, 'verdant_froglight[axis=y]').fill(5, 14, 22, 7, 14, 24, 'waxed_oxidized_cut_copper_slab[type=bottom]').set(6, 15, 23, 'waxed_oxidized_lightning_rod[facing=up]')
    return k


def lighthouse_ground(k):
    """What the sea left at the foot of the rock: sand, shingle, weed gone dry."""
    def height(x, z):
        edge = min(x, z, 45 - x, 35 - z)
        e = math.hypot((x - 22.5) / 16.5, (z - 15.5) / 12.5) + 0.12 * k.noise(x, z, 0.4)
        h = 0.35 if e < 1.34 else 0
        if 24 < z and 4 < x < 36:
            h = max(h, 0.35 if z < 33 + 1.6 * k.noise(x, z, 0.6) else 0)
        for px, pz, r, top in ((3, 22, 4, 1.8), (42, 16, 4, 2.2), (36, 8, 5, 2.4), (8, 4, 4, 1.8), (38, 31, 3, 1.2)):
            h = max(h, top - math.hypot(x - px, z - pz) * top / r + 0.4 * k.noise(x, z, 0.7, 5))
        if 17 < x < 21 and z < 3:
            h = min(h, 0.3)
        return min(h, 0.45 + edge * 0.8)

    def soil(x, z):
        n = k.noise(x, z, 0.35, 21)
        return 'gravel' if n < -0.15 else 'coarse_dirt' if n < 0.1 else 'sand' if n < 0.55 else 'mossy_cobblestone' if n > 0.8 else 'tuff'
    k.heap(height, under='gravel', soil=soil)
    for _ in range(26):
        x, z = k.rng.randint(1, 44), k.rng.randint(1, 34)
        if k.free(x, 1, z) and k.get(x, 0, z) in ('gravel', 'sand', 'tuff', 'coarse_dirt'):
            k.set(x, 1, z, k.rng.choice(['dead_tube_coral_fan[waterlogged=false]', 'dead_fire_coral[waterlogged=false]', 'dead_brain_coral_fan[waterlogged=false]', 'sea_pickle[pickles=1,waterlogged=false]', 'dead_bush']))
    return k


TEAL = {'stone_brick': 'prismarine_brick', 'stone_bricks': 'prismarine_bricks', 'cracked_stone_bricks': 'prismarine_bricks', 'mossy_stone_bricks': 'prismarine', 'cobblestone': 'prismarine', 'andesite': 'prismarine', 'stone': 'prismarine',
        'polished_andesite': 'dark_prismarine', 'deepslate_tiles': 'dark_prismarine', 'deepslate_tile': 'dark_prismarine', 'tuff': 'dark_prismarine', 'smooth_basalt': 'dark_prismarine', 'polished_basalt': 'dark_prismarine',
        'basalt': 'dark_prismarine', 'moss_block': 'prismarine', 'gravel': 'prismarine', 'coarse_dirt': 'dark_prismarine', 'spruce_planks': 'warped_planks', 'spruce': 'warped', 'stripped_spruce_wood': 'stripped_warped_hyphae',
        'stripped_spruce_log': 'stripped_warped_stem', 'oak_log': 'warped_stem', 'hay_block': 'cyan_concrete', 'red_concrete': 'cyan_concrete', 'white_concrete': 'light_blue_concrete', 'chiseled_stone_bricks': 'dark_prismarine',
        'white_wool': 'light_blue_wool', 'light_gray_wool': 'cyan_wool', 'spruce_log': 'warped_stem'}
KINDS = ('_stairs', '_slab', '_wall', '_fence', '_trapdoor', '_fence_gate')


def reflected(block):
    """What a block looks like in the water: the other way up and gone green. None for a thing that cannot hang."""
    name, _, state = block.partition('[')
    if name in ('lantern',):
        return 'soul_lantern[hanging=true]' if 'hanging=true' not in state else 'soul_lantern'
    if name.endswith('_leaves'):
        return 'warped_wart_block'
    if name.endswith(('_carpet', '_plate')) or name in ('candle', 'flower_pot', 'lever', 'white_candle', 'short_grass', 'fern', 'torch'):
        return None
    if name == 'cobblestone_wall' or name.endswith('_wall'):
        return 'prismarine_wall'
    if name.endswith('_fence'):
        return 'warped_fence'
    for kind in KINDS:
        if name.endswith(kind):
            stem = name[:-len(kind)]
            name = TEAL.get(stem, TEAL.get(stem + 's', 'prismarine')).replace('bricks', 'brick').replace('_planks', '') + kind
            break
    else:
        name = TEAL.get(name, name)
    flip = {'half=top': 'half=bottom', 'half=bottom': 'half=top', 'type=top': 'type=bottom', 'type=bottom': 'type=top', 'hanging=true': 'hanging=false'}
    state = ','.join(flip.get(part, part) for part in state.rstrip(']').split(',')) if state else ''
    if name.endswith('_stairs') and 'half=' not in state:
        state += (',' if state else '') + 'half=top'
    return name + ('[' + state + ']' if state else '')


def deck_high(x):
    """The road over the bridge, in half blocks: 24 on the banks, 32 at the crown."""
    d = min(1.0, abs(x - 25.5) / 16.5)
    return round((32 - 8 * d * d) * 2) / 2


CRAG = {'andesite': 3, 'tuff': 3, 'stone': 2, 'smooth_basalt': 2, 'polished_basalt[axis=y]': 2}
FEET = (7, 22)


def bridge_over_nothing():
    """A bridge between two crags and all of it once more upside down. The copy took both and left the river."""
    k = Works('bridge_over_nothing', (52, 45, 32),
              "LORE: a place the copy got wrong (LORE 7, Miscopied places; deep copy gear: a thing and its echo). A high stone bridge ran from crag to crag over a river. The copy could not tell the bridge from "
              "what the water made of it, so it kept both and left the river. The crags stand on the tips of their own reflections and the two arches make one circle. In the middle hangs a boat that was "
              "on its way through and had a mast a hand too long. A cart was crossing. It has one wheel over the edge. PURPOSE: a landmark that is a great circle from far off and a stretch where Stacked "
              "mobs fit. ROUTES: in at the foot of either crag and up a stair inside it, through the green half and the grey one, to the road. From the west crag it goes on to the top. Or up the ladder in "
              "the middle: through the bridge that hangs, where somebody camps, up one mast to the boat and up the other to the road. A landing stage runs out from the west stair at the line where the water "
              "was. SCALE: 52x45x32, the crown of the road 32 up, the circle 20 across, the tops of the crags 37 up.", zone_facts={'deck': {'lit': True}})
    k.ways_in((26, 1, 0), (26, 1, 31), (0, 1, 22), (51, 1, 10))
    c = 16
    for west in (True, False):
        bridge_crag(k, west)
    bridge_span(k, c)
    bridge_cart(k, c)
    bridge_toll(k, c)
    bridge_stage(k)
    bridge_boat(k, c)
    # Everything over the line of the water once more under it.
    for x in range(52):
        for z in range(32):
            for y in range(20, 39):
                block = k.get(x, y, z)
                other = reflected(block) if block not in (None, 'air') else None
                if other:
                    k.set(x, 39 - y, z, other)
    # Nobody lives in the toll house down there.
    k.fill(42, 11, 21, 45, 15, 23, 'prismarine_bricks').fill(43, 13, 20, 44, 15, 20, 'dark_prismarine')
    for west in (True, False):
        bridge_stair(k, west)
    bridge_camp(k, c)
    bridge_ground(k)
    k.zone('deck', 14, 25, c - 2, 37, 36, c + 2)
    return k


def crag_at(west):
    """The crag on the east side is the one on the west side turned round the middle of the bridge."""
    return (lambda u, v: (u, v)) if west else (lambda u, v: (51 - u, 32 - v))


def crag_high(k, u, v):
    """How high the west crag stands in the middle of one of its columns, 0 where there is none. A terrace carries the road and the peak stands behind it."""
    base = math.hypot((u - 7) / 7.7, (v - 19) / 12.4)
    if base > 1:
        return 0
    t = k.pick((u, v, 'high'), {0: 1, 1: 2, 2: 2, 3: 1})
    if v < 18.4:
        return 20 + t if base > 0.9 else 23
    peak = math.hypot((u - FEET[0]) / 7.4, (v - FEET[1]) / 9.2)
    return 36 if peak < 0.5 else max(20 + t, round(36 - 15 * ((peak - 0.5) / 0.5) ** 0.75) + t - 1)


def bridge_crag(k, west):
    """One crag from the line of the water up: columns of stone two blocks thick, each with its own top."""
    at = crag_at(west)
    trees = []
    for u in range(16):
        for v in range(32):
            i = u // 2
            j = (v + i % 2) // 2
            mid = (i * 2 + 0.5, j * 2 - i % 2 + 0.5)
            high = crag_high(k, *mid)
            if not high:
                continue
            x, z = at(u, v)
            stone = k.pick((i, j, west), CRAG)
            for y in range(20, high + 1):
                k.set(x, y, z, 'calcite' if y == 20 else stone)
            road = 12.5 < v < 18.4 and high == 23
            if road:
                k.set(x, 23, z, k.pick((x, z), {'stone_bricks': 4, 'cobblestone': 3, 'andesite': 2}))
            elif high < 36:
                k.set(x, high, z, 'moss_block' if k.noise(x, z, 0.4, 3) > -0.45 else 'coarse_dirt')
                if (u, v) == (round(mid[0] - 0.5), round(mid[1] - 0.5)):
                    trees.append((x, high + 1, z, u, v))
            else:
                k.set(x, 36, z, k.pick((x, z), {'stone': 3, 'andesite': 2, 'cobblestone': 1}))
    # The ring of short columns on the top, which is what the whole of it stands on at the other end.
    for n in range(10):
        a = math.tau * (n + 0.5) / 10
        x, z = at(round(FEET[0] + math.cos(a) * 3.6), round(FEET[1] + math.sin(a) * 4.4))
        k.fill(x, 36, z, x, 38, z, 'polished_basalt[axis=y]')
    # Trees on the ledges and green between them.
    for x, y, z, u, v in trees:
        spot = k.pick((u, v, west, 'tree'), {'tree': 2, 'bush': 3, 'fern': 3, 'none': 3})
        if spot == 'tree' and (v < 11 or v > 26 or u < 4) and y < 34:
            k.tree(x, y, z, h=k.rng.randint(4, 5), r=1.9 if west else 1.6, kind='round' if west else 'tall', log='oak_log' if west else 'spruce_log', leaves='oak_leaves' if west else 'spruce_leaves')
        elif spot == 'bush' and k.empty(x, y, z):
            k.set(x, y, z, 'azalea_leaves[persistent=true]')
        elif spot == 'fern' and k.empty(x, y, z) and k.get(x, y - 1, z) == 'moss_block':
            k.set(x, y, z, 'fern')
    return k


def bridge_span(k, c):
    """The arch, the walls over it and the road, all above the line of the water."""
    for x in range(10, 42):
        for y in range(20, 34):
            d = math.hypot(x - 25.5, y - 19.5)
            top = deck_high(x)
            if y > math.ceil(top) - 1 or d < 10.2:
                continue
            for z in range(c - 3, c + 4):
                face = abs(z - c) == 3
                if y == 20:
                    k.set(x, y, z, 'calcite')
                elif d < 12.4:
                    a = int(math.degrees(math.atan2(y - 19.5, x - 25.5)) // 9)
                    k.set(x, y, z, ('polished_andesite' if a % 2 else 'stone_bricks') if face else 'stone_bricks')
                elif not face:
                    k.set(x, y, z, 'andesite')
                else:
                    k.set(x, y, z, k.pick((x // 3, y), {'stone_bricks': 5, 'cracked_stone_bricks': 1, 'andesite': 2, 'mossy_stone_bricks': 1}))
    for x in range(9, 43):
        top = deck_high(x)
        block = math.ceil(top) - 1
        rock = [z for z in range(c - 3, c + 4) if not k.empty(x, block + 4, z)]
        for z in range(c - 3, c + 4):
            if z in rock:
                continue
            k.air(x, block + 1, z, x, block + 5, z)
            if abs(z - c) == 3 and (12 < x < 39 or not rock or abs(z - rock[0]) > 3):
                k.set(x, block, z, 'polished_andesite').set(x, block + 1, z, 'stone_brick_wall')
                if 12 < x < 39:
                    k.soft(x, block, z + (1 if z > c else -1), 'stone_brick_stairs[facing=%s,half=top]' % ('north' if z > c else 'south'))
                continue
            rut = abs(z - c) == 1
            slab = top != int(top)
            k.set(x, block, z, 'stone_brick_slab[type=bottom]' if slab and not rut else 'cobblestone_slab[type=bottom]' if slab else 'cobblestone' if rut else 'stone_bricks')
            if slab:
                k.set(x, block - 1, z, 'stone_bricks')
    # Posts with a lamp, in pairs.
    for x in (12, 19, 32, 39):
        block = math.ceil(deck_high(x)) - 1
        for z in (c - 3, c + 3):
            k.set(x, block + 1, z, 'chiseled_stone_bricks').fill(x, block + 2, z, x, block + 3, z, 'stone_brick_wall').set(x, block + 4, z, 'lantern')
    # The road goes on for as far as it was copied: to the edge of the terrace and one step more.
    for west in (True, False):
        at = crag_at(west)
        for v in range(13, 18):
            for u in range(3):
                x, z = at(u, v)
                if k.empty(x, 23, z) and ((u + v) % 4 or not k.empty(x, 21, z)):
                    k.set(x, 23, z, 'cobblestone' if v % 2 else 'stone_bricks')
                    k.soft(x, 22, z, 'stone_brick_stairs[facing=%s,half=top]' % ('east' if west else 'west'))
    return k


def bridge_cart(k, c):
    """What stood on the crown that day: a cart, with a horse's shafts and no horse. One wheel went through the parapet."""
    y, m = 32, c - 2
    k.air(22, y, c - 3, 29, y, c - 3)
    k.set(22, y - 1, c - 3, 'stone_brick_stairs[facing=west]').set(29, y - 1, c - 3, 'stone_brick_stairs[facing=east]')
    for x in (24, 27):
        for z in (m - 2, m + 2):
            way = 'north' if z < m else 'south'
            k.set(x, y, z, 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % way).set(x, y + 1, z, 'spruce_trapdoor[facing=%s,half=top,open=true]' % way)
    k.fill(24, y, m, 27, y, m, 'stripped_spruce_wood[axis=x]').fill(23, y + 1, m - 1, 28, y + 1, m + 1, 'spruce_planks')
    k.fill(23, y + 2, m - 1, 26, y + 3, m + 1, 'hay_block[axis=x]').fill(24, y + 4, m, 25, y + 4, m, 'hay_block[axis=z]').set(27, y + 2, m + 1, 'red_concrete').set(27, y + 2, m - 1, 'white_concrete')
    for z in (m - 1, m + 1):
        k.set(29, y + 1, z, 'spruce_fence').set(30, y + 1, z, 'spruce_fence')
    return k


def bridge_toll(k, c):
    """The toll house at the edge of the east terrace and the bar over the road. Nobody has paid, so the bar is up."""
    x0, z0, x1, z1, f = 41, 20, 46, 24, 23
    k.fill(x0, f, z0, x1, f, z1, 'stone_bricks').ring(x0, f + 1, z0, x1, f + 4, z1, {'stone_bricks': 4, 'andesite': 1}).air(x0 + 1, f + 1, z0 + 1, x1 - 1, f + 4, z1 - 1)
    for x in (x0, x1):
        for z in (z0, z1):
            k.fill(x, f + 1, z, x, f + 4, z, 'polished_andesite')
        k.soft(x, f - 1, z1, 'stone_brick_stairs[facing=north,half=top]')
    k.hip(x0, z0, x1, z1, f + 5, 'deepslate_tile_stairs', over=1)
    k.air(43, f + 1, z0, 44, f + 3, z0)
    for x, z in ((x0, 22), (x1, 22), (43, z1), (44, z1)):
        k.set(x, f + 2, z, 'spruce_fence')
    k.set(42, f + 1, 23, 'spruce_planks').set(43, f + 1, 23, 'spruce_planks').set(43, f + 1, 22, 'spruce_stairs[facing=north]').set(45, f + 1, 23, 'barrel[facing=up]').set(44, f + 4, 22, 'lantern[hanging=true]')
    k.fill(x0, f + 5, 22, x1, f + 5, 22, 'stripped_spruce_log[axis=x]')
    for z in (c - 3, c + 3):
        k.air(40, f + 1, z, 40, f + 5, z).set(40, f + 1, z, 'chiseled_stone_bricks')
    for i in range(5):
        k.set(40, f + 2 + i, c + 3, 'white_concrete' if i % 2 else 'red_concrete')
    return k


def bridge_stage(k):
    """A landing stage at the line of the water, with a way to it out of the west crag."""
    k.fill(10, 20, 21, 17, 20, 23, 'spruce_planks')
    for x in range(10, 18):
        for z in (21, 22, 23):
            if not k.empty(x, 21, z) or not k.empty(x, 22, z):
                k.air(x, 21, z, x, 23, z)
    for x, z in ((15, 24), (18, 24), (18, 20)):
        k.fill(x, 20, z, x, 21, z, 'stripped_spruce_log[axis=y]')
    k.set(18, 22, 24, 'lantern').set(16, 21, 23, 'barrel[facing=up]').set(17, 21, 23, 'brown_carpet')
    return k


def bridge_boat(k, c):
    """A boat that was on its way through. Its mast was a hand too long and it has been stuck ever since."""
    m = c + 1
    for x in range(21, 31):
        d = abs(x - 25.5)
        half = 0 if d > 4 else 1
        for z in range(m - half, m + half + 1):
            k.set(x, 20, z, 'red_concrete')
            edge = abs(z - m) == half or d > 4
            if edge:
                k.set(x, 21, z, 'white_concrete')
        if d > 4:
            k.set(x, 22, m, 'white_concrete')
    # The bigger half of the deck is open, the bow has a lid.
    k.fill(22, 21, m, 23, 21, m, 'spruce_slab[type=top]').set(29, 21, m, 'spruce_stairs[facing=east]').set(24, 21, m, 'barrel[facing=up]')
    k.fill(26, 22, m, 26, 29, m, 'stripped_spruce_log[axis=y]')
    k.fill(27, 23, m, 31, 23, m, 'stripped_spruce_log[axis=x]').set(21, 23, m, 'lantern')
    for y, x0, x1 in ((24, 27, 31), (25, 27, 31), (26, 27, 30), (27, 27, 29), (28, 27, 28), (24, 23, 25), (25, 23, 25), (26, 24, 25), (27, 25, 25)):
        for x in range(x0, x1 + 1):
            k.set(x, y, m, 'light_gray_wool' if (x, y) in ((28, 25), (29, 25), (24, 25)) else 'white_wool')
    k.set(26, 21, m, 'stripped_spruce_log[axis=y]')
    return k


def bridge_stair(k, west):
    """The stair inside a crag, from the ring of columns it stands on up to the road. The one in the west goes on to the top."""
    at = crag_at(west)
    x, z = at(*FEET)
    top = 36 if west else 23
    if not west:
        k.fill(x - 2, 28, z - 2, x + 2, 36, z + 2, 'stone')
    k.spiral(x, z, 1, top, 'stone_brick_slab', 'polished_andesite', r=2, turn=-0.0625 if west else 0.4375)
    for y in range(1, top + 2):
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                block = k.get(x + dx, y, z + dz) or ''
                if y < 20 and block.startswith('stone_brick_slab'):
                    k.set(x + dx, y, z + dz, block.replace('stone_brick_slab', 'prismarine_brick_slab'))
        k.set(x, y, z, ('sea_lantern' if y < 20 else 'shroomlight') if y % 5 == 4 else 'dark_prismarine' if y < 20 else 'polished_andesite')
    # A door to the road, and one below in every direction there is ground.
    for u in (6, 7):
        px, pz = at(u, 19)
        k.air(px, 24, pz, px, 26, pz)
    for u, v in ((3, 22), (3, 21), (2, 22), (2, 21), (7, 18), (6, 18), (7, 17), (6, 17), (11, 22), (11, 23), (12, 22), (12, 23)):
        px, pz = at(u, v)
        k.air(px, 1, pz, px, 2, pz)
    if west:
        k.set(x, 38, z, 'lantern')
        # A bench for whoever climbed all the way, with the whole circle in front of it.
        k.fill(x - 1, 37, z + 3, x + 1, 37, z + 3, 'spruce_stairs[facing=south]').set(x + 2, 37, z + 3, 'air')
    # Some of the columns that hang have a light at the tip.
    for u in range(16):
        for v in range(32):
            px, pz = at(u, v)
            low = next((y for y in range(1, 20) if not k.empty(px, y, pz)), 20)
            if 5 < low < 19 and k.get(px, low, pz) in ('prismarine', 'dark_prismarine') and k.pick((u, v, west, 'tip'), {0: 1, 1: 9}) == 0:
                k.set(px, low, pz, 'sea_lantern')
    return k


def bridge_camp(k, c):
    """The ladder in the middle, from the bed of the river to the road, and the bottom of the circle, where somebody slept."""
    z = c + 2
    for y in range(0, 10):
        if y < 8:
            k.set(26, y, z - 1, 'stripped_spruce_log[axis=y]')
    k.air(26, 1, z, 26, 31, z)
    for y in range(1, 32):
        k.set(26, y, z, 'ladder[facing=south]')
    k.loot(23, 10, c - 2, 'east', 'road_cache')
    k.set(28, 10, c - 2, 'light_gray_carpet').set(29, 10, c - 2, 'light_gray_wool').set(27, 10, c - 2, 'lantern').set(22, 10, c, 'campfire[lit=false]')
    return k


def bridge_ground(k):
    """The bed the river would have had: shingle and stones in the line of the arch, worn earth round the feet of the crags and what fell off the cart."""
    feet = [crag_at(w)(*FEET) for w in (True, False)]

    def height(x, z):
        edge = min(x, z, 51 - x, 31 - z)
        bed = abs(x - 25.5 + 3 * k.noise(1, z, 0.25)) < 7 + 2.4 * k.noise(x, z, 0.5)
        h = 0.35 if bed else 0
        for west, (fx, fz) in zip((True, False), feet):
            d = math.hypot(x - fx, (z - fz) * 0.85)
            h = max(h, 2.6 - abs(d - 4.9) * 0.8 + 0.7 * k.noise(x, z, 0.6, 5), 0.35 if d < 6.6 + 1.4 * k.noise(x, z, 0.5, 8) else 0)
            # The ways in stay clear.
            u, v = crag_at(west)(x, z)
            if v in (21, 22) and u < 7 or u in (6, 7) and 8 < v < 22 or v in (22, 23) and 7 < u < 17:
                h = 0.4 if d < 8 or bed else 0
        for px, pz, r, top in ((17, 5, 3.4, 1.8), (35, 27, 3.4, 2.0), (15, 28, 3.0, 1.6), (38, 3, 2.6, 1.4)):
            h = max(h, top - math.hypot(x - px, z - pz) * top / r + 0.4 * k.noise(x, z, 0.7, 5))
        return min(h, 0.45 + edge * 0.9)

    def soil(x, z):
        n = k.noise(x, z, 0.5, 21)
        return ('gravel' if n < 0.1 else 'stone' if n < 0.4 else 'tuff') if 15 < x < 36 else k.soil(x, z)
    k.heap(height, soil=soil)
    for x, y, z, b in ((24, 1, 9, 'hay_block[axis=x]'), (25, 1, 9, 'hay_block[axis=x]'), (27, 1, 8, 'hay_block[axis=z]'), (23, 1, 7, 'stone_brick_wall'), (28, 1, 10, 'stone_brick_stairs[facing=east]'), (22, 1, 10, 'stone_brick_stairs[facing=south,half=top]')):
        if k.empty(x, 0, z):
            k.set(x, 0, z, 'gravel')
        k.set(x, y, z, b)
    return k


LINING = {'cobblestone': 4, 'mossy_cobblestone': 2, 'stone_bricks': 2, 'mossy_stone_bricks': 1}
TURF = 19


def standing_well():
    """A village well that came out upside down. It stands on the ridge of its own roof."""
    k = Works('standing_well', (36, 45, 34),
              "Lore: Miscopied place, the wrong way up (LORE 7 row 'Miscopied places', proposal B7). The copy took the village well and turned it over with everything that was fast to it. It balances "
              "on the ridge of its roof. Over that hang the windlass, the curb and a round of turf with the grass on the underside, then the shaft goes up where it should go down, still in the earth "
              "it was dug through. The rope falls upwards. The bucket hangs under the water, the water stands on top and nobody has worked out who winds it. The records file it as a non-conforming "
              "site. Purpose: a landmark that reads from far off and a climb with a view. Routes: in at either end of the roof, which is a valley now, up the steps pegged to a pole, round the "
              "inside of the shaft on a ledge to the bucket, where the cache is, then out through a gap in the lining and up some planks to the rim round the water. Scale: 36x45x34, the roof 23 long, "
              "the round of turf 27 across, the shaft 11 wide and 20 high.", zone_facts={'chamber': {'lit': False}})
    k.ways_in((18, 1, 0), (18, 1, 33), (0, 1, 17), (35, 1, 17))
    well_plug(k)
    well_roof(k)
    well_shaft(k)
    well_ground(k)
    k.zone('chamber', 14, TURF + 2, 13, 22, 35, 21)
    return k


def plug_wide(y, a):
    """How far out the earth round the shaft reaches at a height, by the angle."""
    at = {0: 13.6, 1: 13.3, 2: 12.4, 3: 11.4, 4: 10.6, 6: 9.8, 9: 9.0, 11: 8.2, 13: 6.6, 14: 5.0}
    j = y - TURF
    if j > 13:
        return 0
    low = max(q for q in at if q <= j)
    high = min(q for q in at if q >= j)
    r = at[low] + (at[high] - at[low]) * ((j - low) / (high - low) if high > low else 0)
    r += 0.5 * math.sin(a * 5 + y * 0.45) + 0.35 * math.sin(a * 9 - y * 0.8) + (1.3 * math.sin(a * 3 + 1) if j > 6 else 0)
    # Where the earth has dropped off the lining shows.
    off = abs((math.degrees(a) - 62 + 180) % 360 - 180)
    if j > 3 and off < 34 + 7 * math.sin(y * 0.9):
        r = min(r, 6.9)
    return r


def well_plug(k):
    """The turf with its grass underneath, the curb, the earth the shaft was dug through and the shaft where it comes out of it."""
    cx, cz = 18, 17
    for y in range(TURF - 3, 41):
        for x in range(36):
            for z in range(34):
                d, a = math.hypot(x - cx, z - cz), math.atan2(z - cz, x - cx)
                if d <= 5.4:
                    continue
                if d <= 6.7:
                    course = y in (TURF - 3, 34, 40)
                    k.set(x, y, z, 'stone_bricks' if course else k.pick((x, y, z), LINING))
                    continue
                if y in (34, 40) and d <= 7.5:
                    k.set(x, y, z, 'stone_brick_stairs[facing=%s,half=top]' % ('west' if x - cx > abs(z - cz) else 'east' if cx - x > abs(z - cz) else 'north' if z > cz else 'south') if y == 34 else 'stone_bricks')
                    continue
                if y < TURF or d > plug_wide(y, a):
                    continue
                n = k.noise(x + y * 0.7, z - y * 0.4, 0.5)
                layer = y - TURF + n * 1.2
                k.set(x, y, z, 'moss_block' if y == TURF else 'coarse_dirt' if layer < 2.6 else 'rooted_dirt' if layer < 4 else 'packed_mud' if layer < 6 else 'clay' if layer < 7 else 'andesite' if layer < 10 and n > -0.2 else 'stone')
    # What the sample went through: a few old bones and a seam of coal.
    for a, j, block in ((150, 5, 'bone_block[axis=y]'), (156, 5, 'bone_block[axis=y]'), (162, 6, 'bone_block[axis=x]'), (250, 9, 'coal_ore'), (256, 9, 'coal_ore'), (262, 10, 'coal_ore'), (268, 10, 'coal_ore'), (320, 9, 'copper_ore'), (326, 9, 'copper_ore')):
        t = math.radians(a)
        r = plug_wide(TURF + j, t)
        for q in (r, r - 0.8):
            x, z = round(cx + math.cos(t) * q), round(cz + math.sin(t) * q)
            if not k.empty(x, TURF + j, z):
                k.set(x, TURF + j, z, block)
    # What grows on the underside, the way it did before.
    for _ in range(150):
        a, d = k.rng.random() * math.tau, k.rng.uniform(7.4, 12.8)
        x, z = round(cx + math.cos(a) * d), round(cz + math.sin(a) * d)
        if k.get(x, TURF, z) == 'moss_block' and k.empty(x, TURF - 1, z):
            t = k.rng.random()
            if t < 0.10:
                if d > 9:
                    k.ball(x, TURF - 1, z, 1.2, 'flowering_azalea_leaves[persistent=true]', squash=0.8)
            elif t < 0.2:
                k.set(x, TURF - 1, z, 'spore_blossom')
            else:
                k.set(x, TURF - 1, z, 'hanging_roots[waterlogged=false]')
    # The path to the well and the fence round it hang down as well.
    for i in range(7, 14):
        for w in (-1, 0, 1):
            if k.get(cx + w, TURF, cz - i):
                k.set(cx + w, TURF, cz - i, 'packed_mud').set(cx + w, TURF - 1, cz - i, 'air')
    for a in range(0, 360, 5):
        t = math.radians(a)
        x, z = round(cx + math.cos(t) * 11.4), round(cz + math.sin(t) * 11.4)
        if k.get(x, TURF, z) and not (abs(x - cx) < 2 and z < cz) and not 195 < a < 235:
            k.set(x, TURF - 1, z, 'spruce_fence')
            if a % 30 == 0:
                k.set(x, TURF - 2, z, 'spruce_fence')
    return k


def well_roof(k):
    """The roof in the shape of a valley, the two posts, the windlass and the rope."""
    cx, cz = 18, 17
    for x in range(7, 30):
        end = x in (7, 29)
        for j in range(0, 10):
            y = 2 + j
            for s, way in ((1, 'north'), (-1, 'south')):
                back = 'south' if s > 0 else 'north'
                k.set(x, y, cz + s * (1 + j), 'brick_stairs[facing=%s,half=top]' % way if not end else 'dark_oak_stairs[facing=%s,half=top]' % way)
                k.set(x, y + 1, cz + s * (1 + j), 'spruce_planks' if x % 6 == 0 and not end else 'spruce_stairs[facing=%s]' % back)
                for up in range(y + 2, y + 6):
                    if k.free(x, up, cz + s * (1 + j)):
                        k.set(x, up, cz + s * (1 + j), 'air')
        k.set(x, 1, cz, 'stripped_dark_oak_log[axis=x]').set(x, 2, cz, 'stripped_dark_oak_log[axis=x]').air(x, 3, cz, x, 7, cz)
        for s in (1, -1):
            k.set(x, 12, cz + s * 10, 'air').set(x, 12, cz + s * 11, 'air').set(x, 11, cz + s * 11, 'dark_oak_slab[type=bottom]' if not end else 'dark_oak_planks')
    # Steps in at both ends.
    for x, way in ((6, 'east'), (30, 'west')):
        out = -1 if x == 6 else 1
        for dz in (-1, 0, 1):
            k.set(x, 1, cz + dz, 'cobblestone').set(x, 2, cz + dz, 'cobblestone_stairs[facing=%s]' % way).set(x + out, 1, cz + dz, 'cobblestone_stairs[facing=%s]' % way)
            k.air(x, 3, cz + dz, x, 6, cz + dz)
    k.air(7, 3, cz - 1, 7, 6, cz + 1).air(29, 3, cz - 1, 29, 6, cz + 1).set(7, 3, cz - 1, 'spruce_stairs[facing=north]').set(7, 3, cz + 1, 'spruce_stairs[facing=south]').set(29, 3, cz - 1, 'spruce_stairs[facing=north]').set(29, 3, cz + 1, 'spruce_stairs[facing=south]')
    # Posts with their braces, now under the thing they used to stand on.
    for x, s in ((10, 1), (26, -1)):
        k.fill(x, 3, cz, x, TURF - 1, cz, 'stripped_dark_oak_log[axis=y]').fill(x + s, 4, cz, x + s, TURF - 1, cz, 'stripped_dark_oak_log[axis=y]')
        for z in (-1, 1):
            k.beam((x, 12, cz + z), (x, TURF - 1, cz + z * 6), 'stripped_dark_oak_wood[axis=y]')
    # The windlass and what is left of the rope on it.
    for x in range(12, 25):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if abs(dy) + abs(dz) < 2 or 14 <= x <= 21:
                    k.set(x, 12 + dy, cz + dz, 'brown_wool' if 14 <= x <= 21 and x != 18 else 'stripped_spruce_wood[axis=x]')
    k.fill(27, 12, cz, 30, 12, cz, 'stripped_spruce_wood[axis=x]').fill(30, 13, cz, 30, 15, cz, 'stripped_spruce_wood[axis=y]').fill(31, 15, cz, 32, 15, cz, 'stripped_spruce_wood[axis=x]')
    k.fill(cx, 14, cz, cx, 30, cz, 'iron_chain[axis=y]')
    return k


def well_shaft(k):
    """The pole with its pegs, the ledge round the shaft, the bucket and the water on top."""
    cx, cz = 18, 17
    for y in range(TURF - 3, 41):
        if y < 14 or y > 30:
            k.disc(cx, y, cz, 5.4, 'air')
            continue
        # The chain of the bucket hangs in the middle here.
        for x in range(12, 25):
            for z in range(11, 24):
                if (x, z) != (cx, cz) and math.hypot(x - cx, z - cz) <= 5.4:
                    k.set(x, y, z, 'air')
    k.spiral(cx, cz + 3, 6, TURF + 1, 'spruce_slab', 'stripped_spruce_log[axis=y]', r=2, turn=0.0)
    for x in range(12, 25):
        for z in range(11, 24):
            d = math.hypot(x - cx, z - cz)
            if d <= 5.4 and z > cz + 1 and math.hypot(x - cx, z - cz - 3) > 2.35:
                k.set(x, TURF + 1, z, 'spruce_planks')
    points = []
    for i in range(0, 58):
        a = math.radians(140 + i * 8)
        points.append((cx + math.cos(a) * 4.7, min(34, TURF + 2 + i * 0.26), cz + math.sin(a) * 4.7))
    cells = climb(k, points, slab='cobblestone_slab', head=3)
    for x, at, z in cells:
        # A second stone beside each step, so the ledge is wide enough to look down from.
        dx, dz = cx - x, cz - z
        n = math.hypot(dx, dz) or 1
        ix, iz = round(x + dx / n), round(z + dz / n)
        low = math.ceil(at) - 1
        if k.empty(ix, low, iz) and math.hypot(ix - cx, iz - cz) > 2.9:
            k.set(ix, low, iz, 'cobblestone_slab[type=%s]' % ('top' if at == int(at) else 'bottom')).air(ix, low + 1, iz, ix, low + 3, iz)
    # The bucket, bottom up. Somebody has laid a plank across to it.
    for y in (31, 32, 33):
        k.disc(cx, y, cz, 2.4, 'spruce_planks' if y != 32 else 'waxed_weathered_cut_copper')
        if y < 33:
            k.disc(cx, y, cz, 1.4, 'air')
    k.air(cx - 2, 34, cz - 2, cx + 2, 36, cz + 2)
    k.set(cx, 31, cz, 'iron_chain[axis=y]').set(cx, 32, cz, 'iron_chain[axis=y]')
    k.loot(cx, 34, cz + 1, 'north', 'standing_well').set(cx + 1, 34, cz + 1, 'lantern')
    a = math.radians(140 + 54 * 8)
    for r in (2.6, 3.2, 3.8):
        x, z = round(cx + math.cos(a) * r), round(cz + math.sin(a) * r)
        k.set(x, 33, z, 'spruce_slab[type=top]').air(x, 34, z, x, 36, z)
    # The water, held up by nothing anybody can see. It bulges, and its light is the only one in here.
    k.disc(cx, 37, cz, 5.4, 'light_blue_stained_glass')
    for y, r in ((38, 5.7), (39, 5.7), (40, 5.7), (41, 5.5), (42, 4.6), (43, 3.0)):
        inner = {41: 4.5, 42: 3.0, 43: 0}.get(y, 5.7)
        for x in range(12, 25):
            for z in range(11, 24):
                d = math.hypot(x - cx, z - cz)
                if d <= r:
                    k.set(x, y, z, 'water' if d <= inner else 'blue_stained_glass' if y < 43 else 'light_blue_stained_glass')
    for x, z in ((cx - 3, cz), (cx + 3, cz + 1), (cx, cz - 3), (cx + 1, cz + 3)):
        k.set(x, 37, z, 'sea_lantern').set(cx + (x - cx) // 2, 41, cz + (z - cz) // 2, 'sea_lantern')
    return cells


def well_ground(k):
    """The gap out of the shaft, the planks up to the rim, and what fell off on the way down."""
    cx, cz = 18, 17
    a = 140 + 57 * 8
    end = math.radians(a)
    points = [(cx + math.cos(end) * r, 34, cz + math.sin(end) * r) for r in (5, 6, 7, 8)]
    points += [(cx + math.cos(math.radians(a + i * 7)) * 7.9, min(41, 34 + i * 0.5), cz + math.sin(math.radians(a + i * 7)) * 7.9) for i in range(0, 17)]
    out = climb(k, points, slab='spruce_slab', head=3)
    for i, (x, at, z) in enumerate(out):
        low = math.ceil(at) - 1
        if i % 3 == 0 and math.hypot(x - cx, z - cz) > 6.8:
            t = math.atan2(z - cz, x - cx)
            k.beam((x, low - 1, z), (cx + math.cos(t) * 6.4, low - 3, cz + math.sin(t) * 6.4), 'spruce_fence')
    # The rim, one stone wide.
    for x in range(36):
        for z in range(34):
            if 5.6 < math.hypot(x - cx, z - cz) <= 7.5:
                k.air(x, 41, z, x, 44, z)
    k.fill(21, 35, 11, 21, 39, 11, 'stone_bricks')
    # Somebody has moved in at the bottom of the valley, out of the wind.
    k.set(23, 3, 17, 'light_gray_carpet').set(22, 3, 17, 'light_gray_wool').set(21, 4, 18, 'barrel[facing=up]').set(21, 5, 18, 'lantern').set(24, 4, 16, 'barrel[facing=up]').set(13, 4, 18, 'lantern')
    # Lumps that dropped off, turf up for once.
    for px, pz, r in ((28, 28, 2.6), (31, 25, 1.8), (6, 6, 2.0), (25, 31, 1.6)):
        k.rock(px, 1, pz, r, {'coarse_dirt': 3, 'rooted_dirt': 2, 'packed_mud': 2, 'cobblestone': 1}, squash=0.7)
    for x, z in ((12, 29), (23, 29), (15, 4), (26, 5), (9, 27)):
        k.set(x, 1, z, 'brick_slab[type=bottom]')

    def height(x, z):
        edge = min(x, z, 35 - x, 33 - z)
        d = abs(z - cz)
        h = 0.35 if math.hypot((x - cx) / 16.5, (z - cz) / 14) + 0.12 * k.noise(x, z, 0.5) < 1 or abs(z - cz) < 2 else 0
        if 5 < x < 31 and 1 <= d < 6:
            h = max(h, 2.6 - d * 0.55 + 0.4 * k.noise(x, z, 0.7))
        return min(h, 0.45 + edge * 0.9)
    k.heap(height)
    return k


SHINGLE = {'deepslate_tiles': 6, 'cracked_deepslate_tiles': 1, 'cobbled_deepslate': 1, 'polished_deepslate': 1}
TRIM = 'pale_oak_planks'
FRAME = 'stripped_dark_oak_wood[axis=y]'
BALES = {'hay_block[axis=x]': 1, 'hay_block[axis=y]': 1, 'hay_block[axis=z]': 1}
# The barn from the front: the corners of its gable, sixteen wide, eight to the eaves and seventeen to the ridge.
GABLE = ((0, 0), (0, 8), (3, 13), (8, 17), (13, 13), (16, 8), (16, 0))
SIDES = ('left', 'low', 'up', 'up', 'low', 'right')
# How long it is, where the first has its front and where the floor of the echo leaves the ground.
LONG, FRONT, FOOT = 31, 34, 22
FRAMES = (1, 7, 13, 19, 25, 30)
HALF = math.sqrt(0.5)


class Barn:
    """The same barn twice. A place in it is measured across (u), up from its floor (v) and back from its front doors (w). The echo has all of that on the slant."""

    def __init__(self, k, x0, rears=False):
        self.k, self.x0, self.rears = k, x0, rears

    def measure(self, x, y, z):
        if not self.rears:
            return x - self.x0, y - 0.5, FRONT - z
        return x - self.x0, (y - z + FOOT - 0.5) * HALF, LONG - (y + z - FOOT) * HALF

    def at(self, u, v, w):
        if not self.rears:
            return round(self.x0 + u), round(v + 0.5), round(FRONT - w)
        up, on = v / HALF + 0.5, (LONG - w) / HALF
        return round(self.x0 + u), round((on + up) / 2), round(FOOT + (on - up) / 2)

    def row(self, w):
        """Which board of a side wall a place is in."""
        return round((LONG - w) / HALF) // 2 if self.rears else int(w)

    def framed(self, w):
        return any(0 <= round((LONG - w) / HALF) - round((LONG - f) / HALF) <= 1 for f in FRAMES) if self.rears else w in FRAMES

    @staticmethod
    def edge(u, v):
        """The nearest side of the gable and how far inside it a place is."""
        best = None
        for (ax, ay), (bx, by), name in zip(GABLE, GABLE[1:], SIDES):
            n = math.hypot(bx - ax, by - ay)
            d = ((u - ax) * (by - ay) - (v - ay) * (bx - ax)) / n
            if best is None or d < best[0]:
                best = (d, name)
        return best

    def part(self, x, y, z):
        """What this barn has at a place: out, in, floor, wall, roof or gable, with the place in its own measure."""
        u, v, w = self.measure(x, y, z)
        d, name = self.edge(u, v)
        if name in ('low', 'up') and -1.15 <= d < 0 and -1.6 <= w <= LONG + 1.6 and v > 0:
            return 'roof', u, v, w, d
        if d < 0 or w < -0.5 or w > LONG + 0.5 or v < -1.1:
            return 'out', u, v, w, d
        if v < 0:
            return 'floor', u, v, w, d
        if w < 0.65 or w > LONG - 0.65:
            return 'gable', u, v, w, d
        if d < 1.05 and name in ('left', 'right'):
            return 'wall', u, v, w, d
        return 'in', u, v, w, d

    def block(self, part, u, v, w, d):
        k = self.k
        # A line drawn across the grain needs a little more width to stay in one piece.
        fat = 0.2 if self.rears else 0
        if part == 'roof':
            return 'polished_deepslate' if abs(u - 8) < 0.7 else TRIM if w < 0.65 or w > LONG - 0.65 else k.pick((int(u * 1.2), self.row(w) // 2, self.rears), SHINGLE)
        if part == 'gable':
            side = abs(u - 8)
            if side < 3.1 and v < 6:
                return 'air'
            if side < 1.6 and (7.2 if self.rears else 8.4) < v < 11.5:
                return 'air'
            if d < 1.05 + fat or side < 4.1 + fat and v < 7 + fat or side < 2.6 + fat and 7.4 - fat < v < 12.5 + fat:
                return TRIM
            return 'stone_bricks' if v < 1 else 'mangrove_planks' if int(u) % 2 else 'stripped_mangrove_wood[axis=y]'
        if v < 1:
            return 'stone_bricks'
        if v > 7 or w < 1.6 or w > LONG - 1.6:
            return TRIM
        bay = (w - 0.5) % 6
        if 1.9 < bay < 4.1 and 2.4 < v < 4.8:
            return 'glass_pane' if k.pick(('pane', int(w // 6), u > 8, int(v), int(bay)), {'y': 4, 'n': 1}) == 'y' else 'air'
        if 0.9 < bay < 5.1 and 1.5 < v < 5.7:
            return TRIM
        return 'mangrove_planks' if self.row(w) % 2 else 'stripped_mangrove_wood[axis=y]'

    def fill(self, u0, v0, w0, u1, v1, w1, block, soft=True):
        """Everything between two corners in the measure of this barn, whichever way it stands."""
        corners = [self.at(u, v, w) for u in (u0, u1) for v in (v0, v1) for w in (w0, w1)]
        lo, hi = [min(c[i] for c in corners) - 1 for i in range(3)], [max(c[i] for c in corners) + 1 for i in range(3)]
        for x in range(lo[0], hi[0] + 1):
            for y in range(max(1, lo[1]), hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    u, v, w = self.measure(x, y, z)
                    if u0 <= u <= u1 and v0 <= v <= v1 and w0 <= w <= w1 and (not soft or self.k.empty(x, y, z)):
                        self.k.set(x, y, z, block)
        return self


def doubled_barn():
    """One barn twice. The second rears out of the first at an angle of half a right one and takes everything inside it along."""
    k = Works('doubled_barn', (42, 43, 52),
              "Lore: Miscopied place, twice (LORE 7 row 'Miscopied places', proposal B8; deep copy gear: 'a thing and its echo'). The copy took one barn and then kept the echo as well. The echo begins in "
              "the middle of the first, four blocks to the side, and nobody had told it which way was up. It rears out of the roof with its stalls, its bales and its lamps in the same places as in the "
              "other and a slab of the yard still on its belly. Its floor is a stair now and its great doors open on the sky. It has not come down. Somebody has put props under it all the same and one of "
              "them is too short. The records file it as a non-conforming site that people loot. Purpose: an odd looting stop with a hayloft and three caches. Routes: the great doors at the north lead "
              "through the level barn to the stair, the ones at the south into the workshop under it with a way round in the west. Bales and a ladder go up to the loft. The loft goes on up both sides of "
              "the echo to the high window. There is a heap of hay under the top doors for people in a hurry. Scale: two barns 16 wide and 32 long, 17 to the ridge, the echo 37 up, the silo 24.",
              zone_facts={'floor': {'lit': True}})
    k.ways_in((18, 1, 51), (18, 1, 0), (41, 1, 30), (0, 1, 24))
    one, two = Barn(k, 10.5), Barn(k, 14.5, rears=True)
    barn_shells(k, one, two)
    barn_frames(k, one, two)
    barn_floors(k)
    barn_lofts(k)
    barn_insides(k, one, two)
    barn_doors(k, one, two)
    barn_yard(k)
    k.zone('floor', 12, 1, 4, 25, 4, 21)
    return k


def barn_shells(k, one, two):
    """The two hulls with one room between them: where one barn runs through the inside of the other its boards are gone."""
    hull = ('roof', 'gable', 'wall')
    for x in range(9, 33):
        for z in range(1, 48):
            for y in range(1, 41):
                a, b = one.part(x, y, z), two.part(x, y, z)
                if a[0] == b[0] == 'out':
                    continue
                block = two.block(*b) if b[0] in hull and a[0] != 'in' else one.block(*a) if a[0] in hull and b[0] not in ('in', 'floor') else 'air'
                k.set(x, y, z, block)
    return k


def barn_frames(k, one, two):
    """Posts, ties, collars and rafters of both."""
    for barn, other in ((one, two), (two, one)):
        for x in range(11, 31):
            for z in range(3, 47):
                for y in range(1, 38):
                    part, u, v, w, d = barn.part(x, y, z)
                    if part != 'in' or not barn.framed(w):
                        continue
                    if barn is one and z > 18 and other.part(x, y, z)[0] != 'out' or barn is two and w > 27:
                        continue
                    post = v < 7.9 and min(abs(u - p) for p in (1.5, 4.5, 11.5, 14.5)) < 0.3
                    if post or 7.1 < v < 7.8 or 12.1 < v < 12.8 or d < 1.2 and barn.edge(u, v)[1] in ('low', 'up'):
                        k.set(x, y, z, FRAME)
    return k


def barn_floors(k):
    """One level floor and one that is a stair fourteen wide, with the ground it stood on still under it."""
    for x in range(11, 27):
        for z in range(3, 35):
            k.set(x, 0, z, {'spruce_planks': 5, 'packed_mud': 2, 'coarse_dirt': 1})
    for x in range(15, 31):
        k.set(x, 0, FOOT, 'spruce_planks')
        for i in range(1, 23):
            z = FOOT + i
            sill = x == 30 or x == 15 and i > 11
            k.set(x, i, z, 'stone_bricks' if sill else k.pick((x, i, 'step'), {'spruce_stairs[facing=south]': 5, 'mud_brick_stairs[facing=south]': 1}))
        for z in range(FOOT + 2, FOOT + 24):
            for y in range(1, z - FOOT):
                deep, on = z - FOOT - y, y + z - FOOT
                rim = x in (15, 30) or on > 41
                if on > 44 or deep > (1.6 if rim else 2.4 + 1.1 * k.noise(x, on, 0.45, 9)):
                    continue
                k.set(x, y, z, {'stone_bricks': 3, 'cobblestone': 3} if rim else {'coarse_dirt': 4, 'rooted_dirt': 3, 'packed_mud': 1, 'cobblestone': 1})
    for x in range(16, 30):
        for z in range(FOOT + 4, FOOT + 24):
            for y in range(2, 22):
                if k.get(x, y, z) == 'rooted_dirt' and k.empty(x, y - 1, z) and k.rng.random() < 0.6:
                    k.set(x, y - 1, z, 'hanging_roots')
    return k


def barn_lofts(k):
    """The loft of the first runs round three sides of it. On the slant it is a stair along either wall, with a landing under the high window."""
    for z in range(4, 34):
        for x in range(12, 26):
            west, north, east = x < 15 or x == 15 and z < 30, z < 14 and (x < 22 or z > 11), x > 21 and 11 < z < 19
            if west or north or east:
                k.set(x, 8, z, 'spruce_planks').air(x, 9, z, x, 10, z)
    for z in range(14, 30):
        if z not in (17, 18, 19):
            k.set(15, 9, z, 'spruce_fence')
    for x in range(16, 22):
        k.set(x, 9, 13, 'spruce_fence')
    for z in range(14, 18):
        k.set(22, 9, z, 'spruce_fence')
    k.set(22, 9, 18, 'spruce_fence').set(22, 9, 13, 'spruce_fence')
    for x in (16, 17, 18, 19, 26, 27, 28, 29):
        for z in range(18, 36):
            y = z - 10
            k.set(x, y, z, 'spruce_stairs[facing=south]').set(x, y - 1, z, 'spruce_stairs[facing=north,half=top]')
            k.air(x, y + 1, z, x, y + 3, z)
            if x in (19, 26) and z > 18:
                k.set(x, y + 1, z, 'spruce_fence')
                if z % 4 == 0:
                    k.set(x, y + 2, z, 'lantern')
    k.fill(16, 25, 36, 29, 25, 37, 'spruce_planks').fill(20, 25, 35, 25, 25, 35, 'spruce_planks').air(16, 26, 36, 29, 27, 37).fill(20, 26, 35, 25, 26, 35, 'spruce_fence')
    return k


def barn_insides(k, one, two):
    """The same stalls, bales and lamps twice over, each lot level with its own floor."""
    for barn in (one, two):
        for w in (26, 19, 15):
            barn.fill(1, 0, w - 0.4, 3.6, 2, w + 0.4, 'dark_oak_planks')
        barn.fill(1, 0, 27, 2.6, 1.2, 28.6, BALES).fill(1, 0, 16.4, 2.6, 1.2, 18.4, BALES).fill(1, 1, 17.4, 1.6, 2.2, 18.4, BALES)
        # Bales that make steps to the loft.
        for i in range(7):
            barn.fill(12, 0, 28.6 - i, 14.1, i + 1.1, 29.4 - i, BALES)
        # Some that nobody has put away.
        for u, w in ((12.5, 11), (13.5, 10), (13.5, 5), (2.5, 9), (2.5, 4)):
            if barn is two:
                barn.fill(u - 0.6, 0, w - 0.6, u + 0.6, 1.1, w + 0.6, BALES)
        # A lamp on a bracket at every post along the middle and one on every stall.
        for f in FRAMES[:-1]:
            for u, side in ((4.5, 1), (11.5, -1)):
                x, y, z = barn.at(u, 4.5, f)
                for dy, dz in ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0)):
                    if k.get(x, y + dy, z + dz) == 'stripped_dark_oak_wood' and k.empty(x + side, y + dy, z + dz) and k.empty(x + side, y + dy - 1, z + dz):
                        k.set(x + side, y + dy, z + dz, 'spruce_fence').set(x + side, y + dy - 1, z + dz, 'lantern[hanging=true]')
                        break
        for w in (26, 19, 15):
            x, y, z = barn.at(3.5, 2, w)
            while not k.empty(x, y, z):
                y += 1
            if k.get(x, y - 1, z) == 'dark_oak_planks':
                k.set(x, y, z, 'lantern')
    # The stalls of the first are the ones that were used.
    k.set(12, 1, 20, 'cauldron').set(12, 1, 21, 'composter').set(12, 1, 11, 'air')
    # A ladder at the north end, for people who do not trust bales.
    k.ladder(13, 4, 1, 8, 'south', back='mangrove_planks').air(13, 9, 4, 13, 10, 4)
    k.loot(12, 9, 8, 'east', 'doubled_barn').set(12, 9, 10, 'hay_block[axis=z]').set(12, 9, 11, 'hay_block[axis=x]').set(12, 10, 11, 'hay_block[axis=x]').set(20, 9, 5, 'hay_block[axis=y]').set(21, 9, 5, 'hay_block[axis=x]').set(18, 9, 12, 'lantern')
    k.set(12, 9, 5, 'light_gray_wool').set(12, 9, 6, 'light_gray_carpet')
    k.loot(28, 26, 37, 'north', 'doubled_barn').set(17, 26, 37, 'hay_block[axis=x]').set(17, 27, 37, 'lantern').set(25, 26, 37, 'lantern')
    # The workshop under the slant, where the props were made.
    k.loot(25, 1, 30, 'west', 'doubled_barn', 'barrel')
    k.fill(22, 1, 33, 25, 1, 33, 'stripped_spruce_log[axis=x]').fill(22, 2, 33, 24, 2, 33, 'stripped_spruce_log[axis=x]').fill(23, 1, 32, 25, 1, 32, 'stripped_spruce_log[axis=x]')
    k.set(12, 1, 32, 'smithing_table').set(12, 1, 31, 'crafting_table').set(12, 2, 31, 'lantern').set(12, 1, 30, 'grindstone[face=floor,facing=east]')
    k.pendant(19, 5, 32, 'lantern[hanging=true]').pendant(24, 3, 29, 'lantern[hanging=true]')
    k.set(17, 1, 30, 'spruce_fence').set(19, 1, 30, 'spruce_fence').fill(16, 2, 30, 20, 2, 30, 'spruce_slab[type=bottom]')
    return k


def barn_doors(k, one, two):
    """The sliding doors with their white cross, all pushed open, the hoists over the high windows, the vanes and a landing somebody has nailed to the doors in the sky."""
    for barn, back in ((one, False), (one, True), (two, False)):
        for x in range(10, 32):
            for z in range(1, 50):
                for y in range(1, 34):
                    u, v, w = barn.measure(x, y, z)
                    w = w - LONG if back else -w
                    if not 0.6 < w < 1.6 or not k.empty(x, y, z):
                        continue
                    if 0.3 <= u <= 5.5 and 0.1 <= v <= 6.4:
                        t = (v - 0.1) / 6.3 * 5.2
                        k.set(x, y, z, TRIM if min(abs(u - 0.3 - t), abs(5.5 - u - t)) < (0.52 if barn is two else 0.62) else 'dark_oak_planks')
                    elif 0.3 <= u <= 12 and 6.4 < v <= 7.4:
                        k.set(x, y, z, 'polished_deepslate')
    # The hoists. The chain is the only thing up there that hangs straight.
    k.fill(18, 14, 0, 18, 14, 4, 'stripped_dark_oak_log[axis=z]')
    k.dangle(18, 13, 0, 2, end='hay_block[axis=x]').set(18, 10, 0, 'hay_block[axis=x]')
    k.beam((22, 32, 34), (22, 37, 39), FRAME)
    k.dangle(22, 36, 39, 5, end='hay_block[axis=x]').set(22, 30, 39, 'hay_block[axis=x]')
    for x, z in ((18, 9), (22, 24)):
        y = 17
        while not k.empty(x, y, z):
            y += 1
        k.fill(x, y, z, x, y + 1, z, 'iron_bars').set(x, y + 2, z, 'polished_deepslate').set(x, y + 2, z - 1, 'polished_deepslate_stairs[facing=south]').set(x, y + 2, z + 1, 'polished_deepslate')
    k.fill(20, 22, 45, 25, 22, 47, 'spruce_planks')
    for x in (20, 25):
        k.fill(x, 23, 45, x, 23, 47, 'spruce_fence').beam((x, 21, 47), (x, 19, 45), 'stripped_spruce_log[axis=y]').set(x, 24, 47, 'lantern')
    return k


def barn_yard(k):
    """The silo, the props under the echo, a wagon beside it, two scarecrows and a fence that gave up."""
    cx, cz, r = 6, 12, 4
    for y in range(0, 20):
        for x in range(cx - 5, cx + 6):
            for z in range(cz - 5, cz + 6):
                d = math.hypot(x - cx, z - cz)
                if d <= r - 0.6:
                    k.set(x, y, z, 'air' if y else 'stone_bricks')
                elif d <= r + 0.35:
                    k.set(x, y, z, 'stone_bricks' if y < 2 else 'waxed_weathered_cut_copper' if y % 5 == 1 else 'light_gray_concrete' if (x * 3 + z) % 4 else 'smooth_stone')
    k.dome(cx, 20, cz, r + 0.6, 'waxed_weathered_cut_copper', ribs=8, rib='waxed_oxidized_cut_copper', squash=0.8)
    k.air(cx + 3, 1, cz - 1, cx + 5, 2, cz + 1).fill(cx + 4, 3, cz - 1, cx + 4, 3, cz + 1, 'polished_deepslate')
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 3, cz + 4):
            h = 3.2 - math.hypot(x - cx + 2, z - cz) * 0.75
            for y in range(1, int(h) + 1):
                if k.empty(x, y, z) and math.hypot(x - cx, z - cz) <= r - 0.6:
                    k.set(x, y, z, 'hay_block[axis=y]')
    for y in range(1, 19):
        k.set(cx, y, cz - 3, 'ladder[facing=south]')
    k.fill(cx - 2, 18, cz - 2, cx + 2, 18, cz + 2, 'spruce_slab[type=top]').set(cx, 18, cz - 3, 'ladder[facing=south]').air(cx - 1, 19, cz - 3, cx + 1, 20, cz + 3)
    k.set(cx + 4, 19, cz, 'air').set(cx + 4, 20, cz, 'air').set(cx + 2, 19, cz - 1, 'lantern').set(cx - 2, 19, cz + 1, 'barrel[facing=up]')
    # Props with a pad under each. Nobody has seen them carry anything and the one in the middle does not reach.
    for x, z in ((15, 38), (29, 38), (16, 43), (29, 43), (23, 42)):
        top = next(y for y in range(4, 24) if not k.empty(x, y, z)) - (3 if x == 23 else 1)
        k.fill(x, 0, z, x, top, z, 'stripped_spruce_log[axis=y]').fill(x - 1, 0, z - 1, x + 1, 0, z + 1, 'cobblestone')
        k.soft(x, 1, z - 1, 'cobblestone_stairs[facing=south]').soft(x, 1, z + 1, 'cobblestone_stairs[facing=north]')
        if x != 23:
            k.set(x, top - 5, z + 1, 'spruce_fence').set(x, top - 5, z - 1, 'spruce_fence').set(x, top - 6, z + 1, 'lantern[hanging=true]')
    # A heap of hay for people who do not want to walk back down.
    for x in range(18, 28):
        for z in range(45, 52):
            h = 3.6 - math.hypot((x - 22.5) * 0.8, z - 49) * 0.95 + 0.3 * k.noise(x, z, 0.8)
            for y in range(1, int(h) + 1):
                k.set(x, y, z, BALES)
    # A wagon where it is dry.
    for x in (34, 37):
        for z in (22, 26):
            k.set(x, 1, z, 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % ('north' if z == 22 else 'south')).set(x, 2, z, 'spruce_trapdoor[facing=%s,half=top,open=true]' % ('north' if z == 22 else 'south'))
    k.fill(33, 2, 23, 38, 2, 25, 'spruce_planks').fill(34, 1, 24, 37, 1, 24, 'stripped_spruce_wood[axis=x]').fill(34, 3, 23, 35, 3, 25, BALES).set(34, 4, 24, 'hay_block[axis=x]').set(39, 2, 23, 'spruce_fence').set(39, 2, 25, 'spruce_fence')
    # Two scarecrows. The echo of the one stands as the barn does.
    k.fill(35, 1, 39, 35, 2, 39, 'spruce_fence').set(35, 3, 39, 'hay_block[axis=y]').set(34, 3, 39, 'spruce_fence').set(36, 3, 39, 'spruce_fence').set(35, 4, 39, 'carved_pumpkin[facing=south]')
    k.beam((38, 1, 42), (38, 3, 40), 'spruce_fence').set(38, 4, 39, 'hay_block[axis=y]').set(38, 4, 40, 'spruce_fence').set(37, 4, 39, 'spruce_fence').set(39, 4, 39, 'spruce_fence').set(38, 5, 38, 'carved_pumpkin[facing=south]').set(38, 5, 39, 'spruce_fence').set(38, 4, 38, 'spruce_fence')
    k.fence([(2, 40), (9, 40)], 1, post='spruce_fence', bars='spruce_fence', h=1, every=3, gaps=0.25, cap='air')
    k.fence([(2, 28), (2, 40)], 1, post='spruce_fence', bars='spruce_fence', h=1, every=3, gaps=0.3, cap='air')
    k.set(5, 1, 36, 'cauldron').set(6, 1, 36, 'hay_block[axis=x]').set(7, 1, 32, 'hay_block[axis=z]').set(8, 1, 32, 'hay_block[axis=x]')
    for x in range(1, 41):
        for z in range(18, 48):
            if not k.empty(x, 1, z):
                k.soft(x, 0, z, 'coarse_dirt')

    def height(x, z):
        edge = min(x, z, 41 - x, 51 - z)
        h = 0.35 if math.hypot((x - 20) / 20.5, (z - 26) / 26) + 0.12 * k.noise(x, z, 0.5) < 1 or abs(x - 18.5) < 2.6 else 0
        return min(h, 0.45 + edge * 0.9)

    def soil(x, z):
        n = k.noise(x, z, 0.4, 13)
        return 'packed_mud' if abs(x - 18.5 + k.noise(3, z, 0.3)) in (1.5, 2.5) or n > 0.45 else 'coarse_dirt' if n > -0.35 else 'gravel'
    k.heap(height, soil=soil)
    return k


BRICK = {'bricks': 12, 'granite': 1}
STEPS = {'stone_bricks': 7, 'andesite': 2, 'cracked_stone_bricks': 1}
# Bays of the house that is not there, by the columns of the wall between its cross walls.
BAYS = {'a': (7, 15), 'b': (17, 25), 'c': (27, 35)}


def tread(x):
    """How high somebody stands on the great stair."""
    return 1 if x < 2 else x if x < 9 else 8 if x < 13 else x - 4 if x < 20 else 15 if x < 24 else x - 8 if x < 31 else 22 if x < 35 else x - 12 if x < 42 else 29 if x < 44 else x - 14 if x < 52 else 37


def house_top(x):
    """The outline of the house that stood against the wall, eaves at 28 and a flat top at 35."""
    return min(35, 28 + int(min(x - 6, 36 - x) * 1.4) + 1)


def stair_to_nowhere():
    """One wall of a tall house with the print of every room on it. The stair up its other side goes on past the end of it and over its roof."""
    k = Works('stair_to_nowhere', (64, 50, 28),
              "Lore: Miscopied place (LORE 7 row 'Miscopied places', proposal B9). The copy kept the outside stair and one wall of a building and left the building behind, so it stands in open country "
              "and is not an endless interior. The wall still has the paper, the tiles and the fireplaces of fourteen rooms on it and here and there a bit of their floor with what stood on it. The "
              "stair climbs the other side and does not stop where the wall does. It goes on over nothing until it is higher than the chimneys. At its top a front door stands in the air with the light "
              "on over it and behind the door there are two steps of a hall. The records file it as a non-conforming site. Somebody has put a pole under it to be safe and somebody tops up the tub under "
              "the door. Purpose: a lookout and a landmark; the climb ends at a doorway into air, with a lit landing that tells a traveller someone expects them. "
              "Routes: up from the west end; or from the south through the arch under the first landing. Every landing has a door into what is left of a room: a kitchen laid for two, a bathroom, a "
              "bedroom with a ladder to the attic. The only way down is back or a drop, and the drop from the hall ends in the tub. Scale: 64x50x28, the wall 31 long and 35 high, the door 36 up.")
    k.ways_in((0, 1, 16), (10, 1, 27), (10, 1, 0))
    stair_wall(k)
    stair_prints(k)
    stair_floors(k)
    stair_climb(k)
    stair_rooms(k)
    stair_top(k)
    stair_pole(k)
    stair_ground(k)
    return k


def stair_wall(k):
    """The wall itself: brick on the street side with stone bands, stacks on top, a strip of the roof still on it."""
    for x in range(6, 37):
        top = house_top(x)
        for y in range(0, top + 1):
            band = y in (7, 14, 21, 28) or y == 1
            quoin = x in (6, 36) or x in (7, 35) and y % 4 < 2
            for z in (12, 13, 14):
                k.set(x, y, z, 'smooth_stone' if z == 14 and band else 'polished_andesite' if z == 14 and quoin else k.pick((x, y, z), BRICK))
        for z in range(10, 17):
            if z in (12, 13, 14) or k.noise(x, z, 0.8, 4) > -0.25:
                k.set(x, top + 1, z, 'deepslate_tile_slab[type=bottom]' if top == 35 else 'deepslate_tile_stairs[facing=%s]' % ('east' if x < 20 else 'west'))
                if top < 35:
                    k.soft(x, top, z, 'deepslate_tiles')
    # A cornice where the roof was flat.
    for x in range(11, 32):
        k.set(x, 35, 15, 'stone_brick_stairs[facing=north,half=top]').set(x, 35, 11, 'stone_brick_stairs[facing=south,half=top]')
    # Teeth where the front and the back of the house were bonded in.
    for x in (5, 37):
        for y in range(1, 28):
            if y % 3 and k.noise(y, x, 0.9, 6) > -0.4:
                k.set(x, y, 13, k.pick((x, y), BRICK))
    # Two stacks. One of them still draws.
    for x0, h, pots in ((12, 40, 3), (27, 42, 3)):
        k.fill(x0, 34, 12, x0 + 4, h, 14, BRICK)
        for y in (37, h):
            k.ring(x0 - 1, y, 11, x0 + 5, y, 15, 'smooth_stone_slab[type=%s]' % ('bottom' if y == h else 'top')).fill(x0, y, 12, x0 + 4, y, 14, 'smooth_stone')
        for i in range(pots):
            k.set(x0 + i * 2, h + 1, 13, 'terracotta').set(x0 + i * 2, h + 2, 13, 'decorated_pot' if i else 'flower_pot')
    k.set(12, 42, 13, 'campfire[lit=true]')
    k.fill(33, 33, 13, 33, 40, 13, 'iron_bars').fill(31, 39, 13, 35, 39, 13, 'iron_bars').fill(32, 37, 13, 34, 37, 13, 'iron_bars')
    # Windows, with the sky in them from both sides.
    for x0, storeys in ((7, (1, 2, 3)), (10, (2, 3, 4)), (18, (0, 2, 3, 4)), (23, (3, 4)), (32, (0, 1))):
        for s in storeys:
            y = 7 * s + 3
            if y + 2 > house_top(x0) - 1 or y + 2 > house_top(x0 + 1) - 1:
                continue
            for x in (x0, x0 + 1):
                for j in range(3):
                    broken = k.pick(('w', x, y + j), {'n': 3, 'y': 1}) == 'y'
                    k.set(x, y + j, 12, 'air').set(x, y + j, 14, 'air').set(x, y + j, 13, 'air' if broken else 'glass_pane')
                if y - 1 > tread(x) + 2 or y < tread(x) - 6:
                    k.set(x, y - 1, 15, 'smooth_stone_slab[type=top]')
                k.set(x, y + 3, 14, 'smooth_stone')
            for x in (x0 - 1, x0 + 2):
                for j in range(3):
                    if k.get(x, y + j, 14) in ('bricks', 'granite'):
                        k.set(x, y + j, 14, 'polished_andesite')
    # A pipe for the rain.
    for y in range(17, 36):
        if y != 27:
            k.set(16, y, 15, 'waxed_weathered_lightning_rod[facing=up]')
    k.set(16, 36, 15, 'cauldron')
    return k


def print_room(k, bay, s, field, dado=None, low=2, line=None, torn=0.62):
    """What the wall keeps of a room: its paper, the board along the foot, the rail and the plaster that came away."""
    x0, x1 = BAYS[bay]
    f = 7 * s
    for x in range(x0, x1 + 1):
        for y in range(f + 1, f + 7):
            if y > house_top(x) or k.get(x, y, 12) in ('air', None):
                continue
            j = y - f
            block = field(x, y) if callable(field) else k.pick((x, y, s), field) if isinstance(field, dict) else field
            if dado and j <= low:
                block = dado(x, y) if callable(dado) else dado
            if j == 1 and not callable(dado):
                block = 'dark_oak_planks'
            if line and j == low + 1:
                block = line
            if j == 6:
                block = 'smooth_quartz'
            if k.noise(x * 1.1, y * 1.3, 0.55, 20 + s) > torn:
                continue
            k.set(x, y, 12, block)


def breast(k, x0, s, field, soot=True):
    """The chimney runs up through every room. Each has its own fireplace in it."""
    f = 7 * s
    for y in range(f + 1, f + 7):
        for x in range(x0, x0 + 4):
            inside = x0 < x < x0 + 3 and y <= f + 2
            bare = k.noise(x * 1.2, y, 0.6, 31) > 0.45
            k.set(x, y, 11, 'air' if inside else 'polished_andesite' if y == f + 3 or y < f + 3 else k.pick((x, y, 11), BRICK) if bare else field(x, y) if callable(field) else field)
            if inside:
                k.set(x, y, 12, 'blackstone' if soot else 'black_concrete')
    for x in range(x0, x0 + 4):
        k.set(x, f + 3, 10, 'smooth_stone_slab[type=top]')


def stair_prints(k):
    """Fourteen rooms, by the colour somebody chose for each."""
    def stripes(a, b, n=2):
        return lambda x, y: a if x // n % 2 else b

    def tiles(a, b):
        return lambda x, y: a if (x + y) % 2 else b

    def dots(a, b):
        return lambda x, y: b if x % 3 == 0 and y % 3 == 0 else a

    rooms = {('a', 0): ('white_terracotta', 'gray_terracotta'), ('b', 0): ('white_concrete', None), ('c', 0): (tiles('white_concrete', 'light_blue_concrete'), None),
             ('a', 1): (tiles('warped_planks', 'white_concrete'), None), ('b', 1): ('white_concrete', None), ('c', 1): (dots('red_concrete', 'red_wool'), 'dark_oak_planks'),
             ('a', 2): (dots('pink_wool', 'white_wool'), None), ('b', 2): (tiles('white_concrete', 'cyan_concrete'), None), ('c', 2): (stripes('blue_wool', 'light_blue_wool'), 'dark_oak_planks'),
             ('a', 3): (stripes('green_wool', 'lime_terracotta'), 'dark_oak_planks'), ('b', 3): ('magenta_terracotta', None), ('c', 3): (stripes('light_blue_wool', 'white_wool', 1), 'white_concrete'),
             ('a', 4): ({'white_wool': 3, 'bricks': 1}, None), ('b', 4): ('light_gray_wool', None), ('c', 4): ('white_wool', None)}
    for (bay, s), (field, dado) in rooms.items():
        print_room(k, bay, s, field, dado, line='smooth_quartz' if dado == 'dark_oak_planks' else None, torn=0.74 if s < 4 else 0.5)
        if bay != 'b':
            breast(k, 12 if bay == 'a' else 27, s, field if not isinstance(field, dict) else 'bricks')
    # The print of the stair the house had of its own. It has been climbed as often as the other one.
    for s, way in ((0, 1), (1, -1), (3, 1)):
        for i in range(9):
            x = 17 + i if way > 0 else 25 - i
            h = min(7, i + 1)
            for j in range(1, 7):
                if k.get(x, 7 * s + j, 12) in (None, 'air'):
                    continue
                if j < h:
                    k.set(x, 7 * s + j, 12, 'green_concrete' if s < 3 else 'purple_terracotta')
                elif j == h:
                    k.set(x, 7 * s + j, 12, 'dark_oak_planks')
    # Where pictures hung the paper kept its colour.
    for x, y, w, h, block in ((32, 11, 3, 2, 'orange_terracotta'), (33, 17, 2, 3, 'light_blue_wool'), (31, 18, 1, 2, 'light_blue_wool'), (8, 24, 1, 2, 'lime_terracotta'), (20, 25, 2, 2, 'pink_terracotta'), (28, 25, 2, 2, 'white_wool'),
                              (13, 11, 2, 2, 'light_blue_stained_glass'), (13, 18, 2, 2, 'white_wool'), (13, 25, 2, 2, 'lime_terracotta')):
        z = 11 if x in (13, 28) else 12
        for i in range(w):
            for j in range(h):
                if k.get(x + i, y + j, z) not in (None, 'air', 'bricks', 'granite'):
                    k.set(x + i, y + j, z, block)
    return k


def stair_floors(k):
    """What stuck to the wall of the floors and the cross walls. Three rooms kept enough to stand on."""
    deep = {('a', 1): 6.4, ('b', 2): 6.2, ('c', 3): 6.6, ('c', 4): 4.4}
    for s in range(1, 6):
        f = 7 * s
        for bay, (x0, x1) in BAYS.items():
            for x in range(x0, x1 + 1):
                if f > house_top(x):
                    continue
                d = deep.get((bay, s), 1.6) + 1.3 * k.noise(x, s * 7, 0.8, 9) - (0.9 if x in (x0, x1) else 0)
                for i in range(1, int(d) + 1):
                    k.set(x, f, 12 - i, 'smooth_stone_slab[type=top]' if s == 5 else 'polished_andesite' if (bay, s) == ('b', 2) and (x + i) % 2 else 'calcite' if (bay, s) == ('b', 2) else 'spruce_planks')
                if x % 2:
                    for i in range(1, int(d + 1.4) + 1):
                        k.set(x, f - 1 if (bay, s) in deep else f, 12 - i, 'stripped_dark_oak_log[axis=z]')
    for x in (6, 16, 26, 36):
        for y in range(1, house_top(x) + (0 if x in (6, 36) else 1)):
            d = 1.7 + 1.5 * k.noise(y, x, 0.5, 3) + (1.6 if y % 7 == 0 else 0) + (1.2 if y < 3 else 0)
            for i in range(1, int(d) + 1):
                k.soft(x, y, 12 - i, k.pick((x, y, i), BRICK))
    return k


def stair_climb(k):
    """The great stair with its arches. The wall ends at 36 and the stair has not noticed."""
    arches = ((15, 19), (22, 27), (30, 35))
    for x in range(2, 55):
        t = tread(x)
        flat = tread(x - 1) == t
        # Past the wall it carries nothing but itself, deep at the wall and thin where it has been going on for longest.
        low = 0 if x <= 36 else t - 1 - max(1, int(4.9 - (x - 36) * 0.2 + 1.5 * k.noise(x, 3, 0.9))) if x < 51 else t - 4 + int(abs(x - 52.5) * 0.8)
        hole = 0
        for a, b in arches:
            if a <= x <= b:
                q = (x - (a + b) / 2) / ((b - a) / 2 + 0.6)
                hole = t - 3 - round(2.6 * (1 - math.sqrt(max(0, 1 - q * q))))
        for z in range(15, 20) if x <= 36 else range(14, 20):
            edge = z == 19 or z == 14
            for y in range(max(0, low + (1 + (x > 43 and k.noise(x, z, 1.7) > 0) if edge and x > 36 else 0)), t - 1):
                if y == 0 or y > hole or x > 36:
                    k.set(x, y, z, 'polished_andesite' if y == hole + 1 and hole and edge else k.pick((x, y, z), STEPS))
            for y in range(1, hole + 1):
                k.set(x, y, z, 'air')
            if edge:
                k.set(x, t - 1, z, 'stone_bricks').set(x, t, z, 'stone_brick_wall')
                if 44 <= x < 51 and k.noise(x * 1.9, z, 0.8, 3) > 0.12:
                    k.set(x, t, z, 'air')
            else:
                k.set(x, t - 1, z, ('smooth_stone' if z in (15, 18) or x in (9, 12, 20, 23, 31, 34, 42, 52) else 'polished_andesite') if flat else 'stone_brick_stairs[facing=east]')
    for x in (13, 14, 20, 21, 28, 29, 36):
        for y in range(1, tread(x) - 3):
            k.set(x, y, 20, 'stone_bricks' if y > 2 else 'polished_andesite')
        k.set(x, max(1, tread(x) - 3), 20, 'stone_brick_stairs[facing=north]')
    # A string course that runs up under the steps, so the climb is drawn on the wall from far away.
    for x in range(3, 36):
        t = tread(x)
        if k.empty(x, t - 2, 20) and t > 3:
            k.set(x, t - 2, 20, 'smooth_stone_slab[type=top]')
    # Posts with lamps where the flights end.
    for x in (2, 9, 12, 20, 23, 31, 34, 42, 52):
        t = tread(x)
        for z in (19,) if x < 37 else (14, 19):
            k.set(x, t, z, 'chiseled_stone_bricks').set(x, t + 1, z, 'smooth_stone_slab[type=bottom]' if x in (9, 23, 31) else 'lantern')
    # The way through under the first landing.
    k.air(9, 1, 11, 12, 4, 20).air(10, 5, 11, 11, 5, 20)
    for z in (11, 20):
        k.set(9, 5, z, 'air').set(12, 5, z, 'air')
    for z in range(12, 20):
        k.set(9, 5, z, 'stone_brick_stairs[facing=west,half=top]').set(12, 5, z, 'stone_brick_stairs[facing=east,half=top]')
        for x in range(9, 13):
            k.set(x, 0, z, 'polished_andesite' if (x + z) % 2 else 'andesite')
    k.set(10, 5, 16, 'lantern[hanging=true]')
    # Doors from the landings into what is left of the rooms.
    for x, y in ((10, 8), (21, 15), (32, 22)):
        k.air(x, y, 12, x + 1, y + 2, 14).fill(x - 1, y, 14, x + 2, y + 3, 14, 'polished_andesite').air(x, y, 14, x + 1, y + 2, 14).set(x, y + 3, 14, 'smooth_stone').set(x + 1, y + 3, 14, 'smooth_stone')
        k.fill(x, y - 1, 12, x + 1, y - 1, 14, 'dark_oak_planks')
    k.door(32, 22, 14, 'south', 'spruce_door', opened=True)
    # The doors that nobody can use.
    k.fill(30, 29, 14, 32, 31, 14, 'polished_andesite').air(31, 29, 12, 31, 30, 14).door(31, 29, 14, 'south', 'dark_oak_door').set(31, 28, 15, 'smooth_stone_slab[type=top]')
    return k


def stair_rooms(k):
    """What stood on the bits of floor when the rest of the house was left out."""
    # The kitchen, with the stove on and the table laid.
    k.set(13, 8, 11, 'smoker[facing=north,lit=true]').set(14, 8, 11, 'cauldron')
    k.table(9, 8, 7, 2, 1, 'dark_oak').set(9, 9, 7, 'cake[bites=1]').set(10, 9, 7, 'candle[candles=2,lit=true]').chair(9, 8, 6, 'south').chair(10, 8, 8, 'north')
    k.set(7, 8, 10, 'barrel[facing=east]').set(7, 9, 10, 'decorated_pot').set(7, 8, 11, 'barrel[facing=east]').set(7, 9, 11, 'lantern').set(7, 8, 9, 'dark_oak_stairs[facing=west,half=top]').set(7, 9, 9, 'flower_pot')
    k.fill(12, 10, 10, 15, 10, 10, 'smooth_stone_slab[type=top]').set(12, 11, 10, 'decorated_pot').set(15, 11, 10, 'candle[candles=3]')
    # The bathroom. The seat has the best view of the house.
    k.set(17, 15, 9, 'quartz_stairs[facing=west]').set(18, 15, 9, 'quartz_slab').set(19, 15, 9, 'quartz_stairs[facing=east]').set(17, 15, 10, 'smooth_quartz').set(17, 16, 10, 'yellow_candle')
    k.set(24, 15, 6, 'quartz_stairs[facing=south]').set(24, 15, 7, 'smooth_quartz').set(24, 16, 7, 'smooth_quartz').set(25, 15, 11, 'cauldron').set(24, 15, 11, 'smooth_quartz').set(24, 16, 11, 'white_candle').set(25, 17, 11, 'light_blue_stained_glass_pane')
    k.set(20, 15, 11, 'iron_bars').set(19, 15, 11, 'iron_bars').set(19, 16, 11, 'white_carpet').rug(20, 8, 21, 9, 15, 'light_blue')
    # The bedroom.
    k.bed(29, 22, 5, 'south', 'white').set(28, 22, 6, 'barrel[facing=up]').set(28, 23, 6, 'lantern').rug(30, 7, 32, 9, 22, 'cyan', 'white')
    k.fill(27, 22, 8, 27, 24, 9, 'stripped_dark_oak_wood[axis=y]').set(27, 22, 10, 'dark_oak_stairs[facing=west]')
    k.ladder(34, 11, 22, 28, 'north', back='stripped_dark_oak_wood[axis=y]').air(34, 29, 11, 34, 30, 11)
    # The attic, with a chair for whoever is on the lookout.
    k.chair(31, 29, 8, 'north').set(30, 29, 8, 'barrel[facing=up]').set(30, 30, 8, 'lantern').set(32, 29, 8, 'spruce_fence').set(32, 30, 8, 'lightning_rod[facing=north]').set(28, 29, 10, 'barrel[facing=north]').set(27, 29, 10, 'white_wool')
    # On floors nobody can get to: a piano, a coat stand, a cistern, a basket of toys, a seat by the fire.
    k.fill(32, 15, 11, 34, 15, 11, 'dark_oak_stairs[facing=south,half=top]').set(33, 16, 11, 'black_candle')
    k.set(20, 22, 11, 'dark_oak_fence').set(20, 23, 11, 'dark_oak_fence').set(20, 24, 11, 'brown_wool')
    for x in (19, 20, 21):
        k.fill(x, 29, 10, x, 31, 11, 'waxed_weathered_cut_copper')
    k.fill(22, 30, 11, 25, 30, 11, 'waxed_weathered_lightning_rod[facing=east]')
    k.set(8, 15, 11, 'barrel[facing=up]').set(8, 16, 11, 'red_wool').set(33, 8, 11, 'dark_oak_stairs[facing=south]').set(32, 8, 11, 'barrel[facing=up]').set(32, 9, 11, 'candle')
    # The line with the washing.
    k.fill(31, 1, 1, 31, 12, 1, 'stripped_spruce_log[axis=y]').set(31, 13, 1, 'spruce_slab').fill(31, 12, 2, 31, 12, 11, 'iron_chain[axis=z]')
    for z, h, block in ((3, 2, 'white_wool'), (4, 2, 'white_wool'), (6, 1, 'red_wool'), (8, 2, 'light_blue_wool'), (9, 1, 'pink_wool')):
        k.fill(31, 12 - h, z, 31, 11, z, block)
    # The wash house at the foot of it, furnace, copper and trough.
    k.set(28, 1, 11, 'furnace[facing=north,lit=false]').set(29, 1, 11, 'cauldron').set(33, 1, 10, 'smooth_quartz').set(34, 1, 10, 'cauldron').set(35, 1, 10, 'smooth_quartz').set(27, 1, 8, 'barrel[facing=up]').set(28, 1, 7, 'white_wool')
    return k


def stair_top(k):
    """The last landing, the front door with a scrap of its house round it, what there is of the hall and the tub far below."""
    for y in range(33, 50):
        for z in range(9, 25):
            d = math.hypot((z - 16.5) / 5.4, (y - 40.4) / 6.6) + 0.12 * k.noise(z * 1.3, y, 0.9, 5)
            if d < 1:
                k.set(55, y, z, 'smooth_stone' if y == 36 else k.pick((y, z), BRICK))
            # The other side of it is the hall: a dark board, paper in two greens and a picture rail.
            if d < 0.93:
                k.set(56, y, z, k.pick((y, z), BRICK) if y < 37 or y > 44 else 'dark_oak_planks' if y < 39 else 'smooth_quartz' if y in (39, 43) else 'green_wool' if z % 2 else 'lime_terracotta')
    # The door on the porch side, the light over it and the roof of the porch.
    k.fill(55, 37, 15, 55, 41, 18, 'polished_andesite').fill(55, 41, 14, 55, 41, 19, 'smooth_stone').fill(55, 36, 14, 55, 36, 19, 'smooth_stone')
    k.air(55, 37, 16, 56, 38, 17).door(55, 37, 17, 'west', 'crimson_door', double=True).fill(55, 39, 16, 56, 39, 17, 'ochre_froglight').fill(56, 40, 15, 56, 40, 18, 'dark_oak_planks').fill(56, 37, 15, 56, 39, 15, 'dark_oak_planks').fill(56, 37, 18, 56, 39, 18, 'dark_oak_planks')
    k.fill(54, 41, 14, 54, 41, 19, 'deepslate_tile_stairs[facing=east]').fill(54, 42, 14, 54, 42, 19, 'air').fill(55, 42, 14, 55, 42, 19, 'deepslate_tiles')
    k.set(54, 40, 15, 'lantern[hanging=true]').set(54, 40, 18, 'lantern[hanging=true]')
    k.rug(53, 16, 54, 17, 37, 'red').set(54, 37, 18, 'potted_azalea_bush').set(54, 38, 14, 'bell[attachment=single_wall,facing=east]')
    k.set(54, 37, 14, 'stone_bricks').set(54, 38, 14, 'stone_brick_wall').set(54, 37, 19, 'stone_bricks').set(54, 38, 19, 'stone_brick_wall')
    # A window by the door with the blind half down.
    k.fill(55, 38, 20, 55, 40, 20, 'glass_pane').fill(56, 38, 20, 56, 40, 20, 'air').set(56, 40, 20, 'white_wool').set(54, 37, 20, 'smooth_stone_slab[type=top]')
    # Two steps of the hall: boards, a mat to wipe the feet on, a stand with one umbrella and the coat of whoever went first.
    for x in (57, 58):
        for z in range(14, 20):
            if x == 57 or 15 <= z <= 18:
                k.set(x, 36, z, 'polished_deepslate' if (x + z) % 2 else 'calcite').set(x, 35, z, 'spruce_planks' if x == 57 else 'air')
    k.fill(57, 34, 15, 57, 34, 18, 'dark_oak_stairs[facing=west,half=top]').set(57, 37, 16, 'brown_carpet').set(57, 37, 17, 'brown_carpet')
    k.set(57, 37, 19, 'flower_pot').set(57, 37, 14, 'dark_oak_stairs[facing=west,half=top]').set(57, 38, 14, 'candle[candles=1,lit=true]').set(57, 39, 18, 'tripwire_hook[facing=east]').set(57, 39, 15, 'tripwire_hook[facing=east]')
    k.loot(54, 37, 15, 'west', 'stair_to_nowhere')
    # The tub, and a towel.
    for y in range(0, 6):
        k.disc(60, y, 16.5, 3.5, 'spruce_planks' if y == 0 else 'waxed_weathered_cut_copper' if y in (2, 5) else 'stripped_spruce_wood[axis=y]')
        if y:
            k.disc(60, y, 16.5, 2.5, 'water')
    k.ladder(60, 21, 1, 5, 'south').set(62, 1, 21, 'spruce_fence').set(62, 2, 21, 'spruce_fence').set(62, 3, 21, 'white_wool').set(58, 1, 22, 'barrel[facing=up]').set(58, 2, 22, 'white_carpet').set(57, 1, 21, 'cauldron')
    return k


def stair_pole(k):
    """Somebody looked at the stair, did not trust it and put a pole under it."""
    x, z = 48, 17
    top = next(y for y in range(40, 1, -1) if not k.empty(x, y, z) and k.empty(x, y - 1, z)) - 1
    for y in range(1, top + 1):
        k.set(x, y, z, 'stripped_spruce_log[axis=y]')
    for y in range(7, top, 7):
        k.set(x, y, z, 'waxed_exposed_cut_copper')
    # Its head has a cap with two wedges and its foot stands on a stone that was at hand.
    for d, (dx, dz) in DIRS.items():
        k.soft(x + dx, top, z + dz, 'spruce_stairs[facing=%s,half=top]' % BACK[d]).set(x + dx, 1, z + dz, 'cobblestone_stairs[facing=%s]' % BACK[d])
    k.fill(x - 1, 0, z - 1, x + 1, 0, z + 1, 'cobblestone')
    # A second one leans on it. It was too short.
    k.beam((44, 1, 11), (47, 15, 16), 'spruce_wood[axis=y]').set(44, 0, 11, 'cobblestone')
    k.lamp(45, 1, 20, h=2, post='spruce_fence', light='lantern', foot='spruce_fence').set(44, 1, 18, 'barrel[facing=up]').set(44, 1, 17, 'spruce_planks').set(44, 2, 17, 'iron_trapdoor[half=bottom,open=false]').set(45, 1, 15, 'composter')
    k.fill(46, 1, 12, 46, 1, 14, 'spruce_log[axis=z]').set(46, 2, 13, 'spruce_log[axis=z]').set(47, 1, 13, 'spruce_log[axis=z]')
    return k


def stair_ground(k):
    """A strip of the street came along, and the floor of the house as far as anybody walked on it."""
    for x in range(1, 62):
        for z in range(21, 25):
            reach = 1 - abs(x - 28) / 33 + 0.35 * k.noise(x, z, 0.6, 8)
            if reach > 0.16 and k.empty(x, 1, z):
                k.set(x, 0, z, 'smooth_stone' if z == 24 else 'polished_andesite' if (x // 2 + z // 2) % 2 else 'andesite')
    for x in range(6, 37):
        for z in range(2, 12):
            if k.rng.random() < 1.15 - (12 - z) * 0.12 + 0.3 * k.noise(x, z, 0.7, 2) and not 8 < x < 13:
                bay = 'a' if x < 16 else 'b' if x < 26 else 'c'
                k.soft(x, 0, z, {'a': 'polished_andesite', 'b': 'calcite' if (x + z) % 2 else 'polished_deepslate', 'c': 'light_blue_terracotta' if (x + z) % 2 else 'white_terracotta'}[bay])
    for x in (6, 16, 26, 36):
        for z in range(3, 11):
            if k.noise(x, z, 0.9, 12) > -0.2 + (8 - z) * 0.12:
                k.soft(x, 1, z, k.pick((x, z), BRICK))
    # A lamp for the street, a bench, a box for letters.
    k.lamp(26, 1, 23, h=5, post='polished_blackstone_wall', arm='west', light='lantern', foot='polished_blackstone')
    k.bench(31, 1, 21, 'south', 3, 'dark_oak_stairs').set(35, 1, 22, 'red_concrete').set(35, 2, 22, 'red_concrete').set(35, 3, 22, 'polished_blackstone_slab')
    k.set(17, 1, 16, 'barrel[facing=up]').set(18, 1, 16, 'composter').set(16, 1, 17, 'cauldron').set(24, 1, 16, 'spruce_planks').set(25, 1, 16, 'barrel[facing=south]').set(24, 2, 16, 'lantern').set(33, 1, 16, 'composter').set(32, 1, 16, 'barrel[facing=up]')

    def height(x, z):
        edge = min(x, z, 63 - x, 27 - z)
        h = 0.35 if math.hypot((x - 31) / 33, (z - 14) / 13) + 0.14 * k.noise(x, z, 0.5) < 1 or abs(x - 10) < 2 or abs(z - 16) < 2 and x < 6 else 0
        return min(h, 0.45 + edge * 0.9)
    k.heap(height)
    return k


PLACES = {'last_position': last_position, 'inland_lighthouse': inland_lighthouse, 'bridge_over_nothing': bridge_over_nothing, 'standing_well': standing_well,
          'doubled_barn': doubled_barn, 'stair_to_nowhere': stair_to_nowhere}
