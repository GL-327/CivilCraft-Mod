"""The containment lab: MFLUX's own house in the yard is a padlock, and it stands open. The door is the keyhole, the hall behind it is the channel for the key
and the pins of the lock hang over everybody who walks in. Four glass cells stand along the hall with a gallery over them."""

import math
import sys

from capitol_plan import Piece
from capitol_yard import BASE, CU, LAMP, plate

X, Z = 112, -49                             # the middle
W, N, E, S = 105, -55, 119, -43             # the walls, what stands out of them is one block more
WHITE, GREY, DARK, STEEL, BLACK, BRASS = 'white_concrete', 'smooth_stone', 'gray_concrete', 'iron_block', 'black_concrete', 'waxed_copper_block'
UP = 6                                      # the floor of the gallery
PLATES = (0, 1, 5, 6, 7, 10, 11)            # the courses that stand out, as a lock is built of plates


def stripe(a):
    return 'yellow_concrete' if a % 4 < 2 else BLACK


def half(y):
    """Half the width of the lock at a height: its shoulders are round."""
    return 7 if y <= 12 else 6 if y == 13 else 5


def round_(dx, y, r, middle=8):
    return math.hypot(dx, y - middle) <= r


def key(dx, y, more=0):
    """Whether a cell lies in the keyhole, or in one that is wider by more."""
    return y > 0 and (round_(dx, y, 2.5 + more) or y <= 8 and abs(dx) <= 1 + more or y <= 2 and abs(dx) <= 2 + more)


def body(k):
    for y in range(15):
        h = half(y)
        for x in range(X - h, X + h + 1):
            for z in range(N, S + 1):
                if y == 0:
                    k.set(x, y, z, 'light_gray_concrete')
                elif abs(x - X) == h or z in (N, S) or y == 14:
                    k.set(x, y, z, CU if y == 12 else WHITE if y in PLATES or y > 12 else GREY)
    skin = [(x, z, x) for x in range(W, E + 1) for z in (N - 1, S + 1)] + [(x, z, z) for x in (W - 1, E + 1) for z in range(N, S + 1)]
    for x, z, a in skin:
        for y in PLATES:
            k.set(x, y, z, BASE if y < 2 else stripe(a + y) if y < 7 else WHITE)
        if a in ((W, E) if z in (N - 1, S + 1) else (N, Z, S)):
            k.fill(x, 2, z, x, 4, z, 'quartz_pillar[axis=y]').fill(x, 8, z, x, 9, z, 'quartz_pillar[axis=y]')
    # Windows for the cells and for the gallery over them.
    for x in (W, E):
        for z in (-53, -47):
            k.fill(x, 2, z, x, 4, z + 2, 'glass').fill(x, 8, z, x, 9, z + 2, 'glass')
    for s in (-1, 1):
        k.fill(X + 5 * s, 2, N, X + 6 * s, 4, N, 'glass').fill(X + 6 * s, 8, N, X + 6 * s, 9, N, 'glass')
    k.fill(X - 6, 2, S, X - 5, 4, S, 'glass').fill(X - 6, 8, S, X - 5, 9, S, 'glass')
    # A strip of daylight on both sides of the pins.
    for x in (X - 2, X + 2):
        k.fill(x, 14, -53, x, 14, -46, 'glass')


def fronts(k):
    """The keyhole in its steel plate, and at the back a round window over the goods door and the spare key on its hook."""
    for dx in range(-6, 7):
        for y in range(1, 14):
            x = X + dx
            if key(dx, y, 1):
                k.set(x, y, N - 1, 'air')
                k.set(x, y, N, BLACK if not key(dx, y) else 'air' if y < 6 else 'gray_stained_glass')
            elif round_(dx, y, 5.3) or abs(dx) <= 4 and y < 6:
                k.set(x, y, N - 1, STEEL if y > 1 else 'polished_deepslate')
            if round_(dx, y, 3.5, 9) and y > 6:
                k.set(x, y, S, 'glass' if round_(dx, y, 2.5, 9) else BLACK).set(x, y, S + 1, 'air' if round_(dx, y, 2.5, 9) else STEEL)
            elif y < 6 and abs(dx) < 3:
                k.set(x, y, S + 1, 'air' if abs(dx) < 2 and y < 5 else STEEL)
                if abs(dx) < 2 and y < 5:
                    k.set(x, y, S, 'air')
    k.fill(X - 1, 0, S + 1, X + 1, 0, S + 1, 'light_gray_concrete').fill(X - 2, 0, N - 1, X + 2, 0, N - 1, 'light_gray_concrete')
    for y in range(1, 13):
        for x in range(X + 4, E + 1):
            k.set(x, y, S, DARK).set(x, y, S + 1, 'air')
            bow = 1.4 < math.hypot(x - 117, y - 10) <= 2.4
            if bow or x == 117 and 2 <= y < 9 or x == 116 and y in (2, 3, 5):
                k.set(x, y, S + 1, BRASS)
    k.set(117, 11, S + 1, 'polished_deepslate').set(X, 4, S + 1, LAMP).set(X, 5, N, LAMP)
    plate(k, X + 3, 3, S + 1, 'south', 'SPARE KEY', 'For the day we', 'have to close')


def shackle(k):
    """The bow of the lock. Its west leg sits in the roof and the other one has sprung out of its hole."""
    for x in range(X - 6, X + 7):
        for y in range(14, 28):
            r = math.hypot(x - X, y - 21)
            if 2.6 < r <= 5.6 if y >= 21 else abs(x - X + 4) <= 1 or abs(x - X - 4) <= 1 and y > 18:
                k.fill(x, y, Z - 1, x, y, Z + 1, STEEL)
    k.air(X + 3, 20, Z - 1, X + 3, 20, Z + 1)
    for s in (-1, 1):
        for x in range(X + 4 * s - 2, X + 4 * s + 3):
            for z in range(Z - 2, Z + 3):
                dx, dz = abs(x - X - 4 * s), abs(z - Z)
                if dx + dz < 4 and 2 in (dx, dz):
                    k.set(x, 15, z, 'polished_deepslate')
                elif dx < 2 and dz < 2 and s > 0:
                    k.set(x, 14, z, BLACK)
        for z in (N + 1, S - 1):
            k.set(X + 5 * s, 15, z, 'shroomlight').set(X + 5 * s, 16, z, 'polished_deepslate_slab')


def hall(k):
    for z in range(N + 1, S):
        for dx in range(-2, 3):
            k.set(X + dx, 0, z, stripe(z + 60) if abs(dx) == 2 else WHITE)
        for s in (-1, 1):
            post = z in (N + 1, S - 1, Z if s < 0 else Z - 1)
            k.fill(X + 3 * s, 1, z, X + 3 * s, 5, z, DARK if post else 'glass').set(X + 3 * s, UP, z, STEEL if z % 3 else 'sea_lantern')
            k.fill(X + 4 * s, UP, z, X + 6 * s, UP, z, DARK if post else 'glass').set(X + 3 * s, UP + 1, z, 'iron_bars')
    k.fill(W + 1, 1, Z, W + 3, 5, Z, WHITE).fill(E - 3, 1, Z - 1, E - 1, 5, Z - 1, WHITE)
    for x in range(X - 1, X + 2):
        for z in range(Z - 1, Z + 2):
            k.set(x, 0, z, STEEL if (x, z) == (X, Z) else stripe(x + z))
    # The bridge at the south end.
    k.fill(X - 2, UP, S - 3, X + 2, UP, S - 1, WHITE).fill(X - 2, UP + 1, S - 3, X + 2, UP + 1, S - 3, 'iron_bars').fill(X - 3, UP + 1, S - 2, X - 3, UP + 1, S - 1, 'air').fill(X + 3, UP + 1, S - 2, X + 3, UP + 1, S - 1, 'air')
    # The pins. All of them stand at the same line, so the lock is open.
    for z, long in ((-53, 2), (-51, 1), (-49, 3), (-47, 2)):
        k.fill(X, 12, z, X, 13, z, 'iron_chain[axis=y]').fill(X, 10, z, X, 11, z, STEEL).fill(X, 10 - long, z, X, 9, z, BRASS).set(X, 9 - long, z, 'waxed_lightning_rod[facing=down]')
    for x in (X - 4, X + 4):
        for z in (-53, -50, -47, -45):
            k.set(x, 13, z, 'sea_lantern')


def cells(k):
    # One: a bit of the End. Nobody has seen its tenant for a while.
    k.fill(106, 0, -54, 108, 0, -50, 'end_stone').fill(106, 1, -54, 107, 1, -54, 'end_stone').set(106, 1, -53, 'end_stone').set(106, 2, -54, 'pearlescent_froglight')
    k.fill(106, 1, -50, 106, 3, -50, 'obsidian').set(106, 4, -50, 'end_rod[facing=up]').set(108, 1, -50, 'crying_obsidian')
    k.set(107, 1, -52, 'chorus_plant[down=true,up=true]').set(107, 2, -52, 'chorus_plant[down=true,up=true,north=true]').set(107, 2, -53, 'chorus_plant[south=true,up=true]')
    k.set(107, 3, -53, 'chorus_flower[age=5]').set(107, 3, -52, 'chorus_plant[down=true,up=true]').set(107, 4, -52, 'chorus_flower[age=5]')
    # Two: a tenant with good manners and a hole in the glass.
    k.fill(116, 0, -54, 118, 0, -51, 'spruce_planks').fill(116, 1, -53, 117, 1, -52, 'red_carpet').fill(115, 1, -53, 115, 3, -52, 'air')
    k.set(115, 3, -52, 'glass_pane').set(115, 4, -53, 'glass_pane').set(115, 1, -51, 'glass_pane').fill(114, 1, -53, 114, 1, -52, 'brown_carpet')
    k.set(118, 1, -53, 'dark_oak_stairs[facing=east]').set(118, 1, -52, 'dark_oak_slab[type=top]').set(118, 2, -52, 'lantern')
    k.fill(117, 1, -54, 118, 2, -54, 'bookshelf').set(118, 3, -54, 'potted_fern').set(117, 3, -54, 'decorated_pot').set(116, 1, -54, 'barrel[facing=up]').set(116, 2, -54, 'cake')
    k.fill(117, 1, -51, 118, 1, -51, 'hay_block[axis=x]').set(117, 2, -51, 'white_carpet').set(118, 2, -51, 'red_wool')
    # Three: the sea.
    k.fill(106, 0, -48, 108, 0, -44, 'sand').fill(106, 1, -48, 108, 5, -44, 'water')
    k.set(107, 0, -46, 'sea_lantern').set(106, 0, -44, 'sea_lantern').fill(106, 1, -48, 106, 4, -48, 'prismarine_bricks').set(107, 4, -48, 'dark_prismarine').fill(108, 1, -48, 108, 4, -48, 'prismarine_bricks')
    k.fill(106, 1, -44, 106, 2, -44, 'dark_prismarine').set(107, 1, -44, 'tube_coral_block').set(108, 1, -44, 'brain_coral_block').set(108, 2, -44, 'sea_pickle[pickles=4,waterlogged=true]')
    for x, z, top in ((108, -46, 3), (106, -46, 4)):
        k.fill(x, 1, z, x, top - 1, z, 'kelp_plant').set(x, top, z, 'kelp[age=25]')
    k.set(107, 1, -47, 'fire_coral_fan[waterlogged=true]')
    # Four: the stair to the gallery. The staff keep visitors in it.
    k.fill(115, 1, -49, 115, 3, -48, 'air').fill(116, 0, -49, 118, 0, -44, 'moss_block')
    k.fill(117, 1, -47, 117, UP - 1, -45, 'glass')
    k.fill(116, 1, -44, 118, 3, -44, WHITE)
    for i in range(3):
        k.fill(116, 1, -47 + i, 116, 1 + i, -47 + i, WHITE).set(116, 1 + i, -47 + i, 'quartz_stairs[facing=south]')
        k.set(118, 4 + i, -45 - i, 'quartz_stairs[facing=north]').set(118, 3 + i, -45 - i, 'quartz_stairs[facing=south,half=top]')
        k.air(118, 5 + i, -45 - i, 118, 9, -45 - i)
    k.air(118, UP, -44, 118, UP, -44).fill(117, UP + 1, -46, 117, UP + 1, -44, 'iron_bars').set(117, UP, -47, DARK)
    k.set(118, 1, -46, 'oak_stairs[facing=east]').set(118, 1, -45, 'azalea').set(117, 2, -44, 'sea_lantern')


def gallery(k):
    """Desks that look into the cells and cores of rock from places the company has been to."""
    k.console(X - 4, UP + 1, -50, 'west', 3, DARK, 'quartz_stairs')
    k.set(X - 5, UP + 1, -49, 'dark_oak_stairs[facing=west]')
    k.set(118, UP + 1, -51, 'dark_oak_slab[type=top]').set(118, UP + 2, -51, 'flower_pot').set(118, UP + 1, -52, 'dark_oak_stairs[facing=north]')
    plate(k, 118, UP + 2, -50, 'west', 'RESERVED', 'for cell 2')
    for x, name, rock in ((106, 'THE NETHER', ('magma_block', 'netherrack', 'blackstone')), (107, 'THE END', ('end_stone', 'purpur_block', 'end_stone')), (108, 'THE DEEP DARK', ('deepslate', 'sculk', 'deepslate')),
                          (116, 'A MANGROVE', ('muddy_mangrove_roots', 'moss_block', 'mud')), (117, 'AN ICE FIELD', ('blue_ice', 'packed_ice', 'snow_block')), (118, 'A REEF', ('sand', 'fire_coral_block', 'tube_coral_block'))):
        k.set(x, UP + 1, N + 1, DARK)
        for i, b in enumerate(rock):
            k.set(x, UP + 2 + i, N + 1, b)
        k.set(x, UP + 5, N + 1, 'polished_deepslate_slab')
        k.sign(x, UP + 1, N + 2, 'pale_oak_wall_sign[facing=south]', name, 'Core sample')


def main():
    k = Piece('capitol_containment_lab')
    body(k)
    fronts(k)
    shackle(k)
    hall(k)
    cells(k)
    gallery(k)
    for s in (-1, 1):
        k.sign(X + 2 * s, 3, N - 1, 'pale_oak_wall_sign[facing=north]', *(('CONTAINMENT LAB', 'Rigs that hold', 'wild creatures') if s < 0 else ('MFLUX', 'Mind the pins', 'over your head')))
    plate(k, X - 2, 2, -50, 'east', 'CELL 1', 'Enderman', 'Was here only', 'a moment ago')
    plate(k, X + 2, 2, -51, 'west', 'CELL 2', 'Lets itself out', 'and is back', 'for dinner')
    plate(k, X - 2, 2, -47, 'east', 'CELL 3', 'Guardian', 'It is shy')
    plate(k, X + 2, 2, -47, 'west', 'CELL 4', 'Visitors', 'Please do not', 'feed them')
    k.station('containment_spawner', X, 1, Z, 'north')
    k.mark('keyhole', X, 1, -53).mark('gallery', X - 5, UP + 1, -46).mark('bridge', X, UP + 1, -44)
    k.marker('containment_lab.door', X, 1, N - 2, 'north')
    k.entrance(X, 1, N - 1).entrance(X, 1, S + 1)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
