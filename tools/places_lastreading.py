"""The places of Last Reading (D9), the deepest post MFLUX held, where everybody carries a needle that climbs while they stand still. The closing room is a ring of eight vault doors
for which the walls never came. The siren post hangs four horns over a shaft to call somebody up. The gauge house is a gauge whose needle stood still while the house turned. Bunker 4 sleeps
nine on a turntable so that nobody lies in one place. The spare suit is one suit in size 144. The core store keeps what the drill brought up, which is a slice of the same house every time.
copy_100.py calls draw(c).

Ash, poured grey and steel do the work. Orange is a suit or a wheel somebody has to turn, yellow and black is an edge and red is a lamp that means it is shut."""

import math

from craft import BACK
from joinery import letters
from places_forms import pixels
from places_sculpt import (Potter, capsule, cells, drift, finish, hung, melt, oval, pipe, smooth)

ASH = {'cc:ash_drift': 12, 'light_gray_concrete_powder': 1}
POUR = {'cc:poured_grey': 9, 'polished_andesite': 1, 'cyan_terracotta': 1}
CORE = 'cc:poured_grey'
PALE = {'light_gray_concrete': 6, 'smooth_stone': 1}
STEEL = {'smooth_stone': 14, 'iron_block': 1}
DARK = {'gray_concrete': 6, 'polished_deepslate': 2}
SLAG = 'cc:slag_crust'
COPPER = {'waxed_copper_block': 5, 'waxed_exposed_copper': 2}
OAK = {'dark_oak_planks': 6, 'stripped_dark_oak_wood[axis=y]': 1}
DEAL = {'spruce_planks': 7, 'stripped_spruce_wood[axis=y]': 2}
RED = 'redstone_lamp[lit=true]'
BULB = 'waxed_copper_bulb[lit=true]'
CHAIN = 'iron_chain[axis=y]'
YELLOW, BLACK, ORANGE = 'yellow_concrete', 'black_concrete', 'orange_concrete'


def stripe(n, wide=2):
    """Yellow and black by turns along an edge."""
    return YELLOW if int(n // wide) % 2 == 0 else BLACK


def turned(k, cx, cz, angle, reach, ys, paint, deep=None):
    """Draws something flat that faces any way: paint(u, y, w) names a block or None, u runs to the right of somebody who looks out along the angle (degrees from the east by the south)
    and w out along it. reach is how far u goes and deep how far w goes to either side."""
    a = math.radians(angle)
    n, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    deep = reach if deep is None else deep
    big = math.hypot(reach, deep) + 1
    for x in range(math.floor(cx - big), math.ceil(cx + big) + 1):
        for z in range(math.floor(cz - big), math.ceil(cz + big) + 1):
            dx, dz = x - cx, z - cz
            u, w = dx * t[0] + dz * t[1], dx * n[0] + dz * n[1]
            if abs(u) > reach or abs(w) > deep:
                continue
            for y in ys:
                block = paint(u, y, w)
                if block:
                    k.set(x, y, z, block)
    return k


def leaning(k, x, y, z, dx, dz, h=4, arm=3, chain=2):
    """A post of the fence as the post draws it: the arm at its top leans out over the drop and a chain hangs from it."""
    k.fill(x, y, z, x, y + h - 1, z, 'gray_concrete')
    n = math.hypot(dx, dz) or 1
    last = (x, y + h, z)
    k.set(*last, 'gray_concrete')
    for i in range(1, arm + 1):
        p = (round(x + dx / n * i), y + h - (i > 1), round(z + dz / n * i))
        if p[0] != last[0] and p[2] != last[2]:
            k.soft(p[0], p[1], last[2], 'iron_bars')
        k.set(*p, 'iron_bars')
        last = p
    for j in range(1, chain + 1):
        k.soft(last[0], last[1] - j, last[2], CHAIN)
    return k


def digits(text, big):
    """Which cells of a plate are paint: (u, v) from the middle of the word, u to the right and v up, each dot big blocks wide."""
    dots, wide = pixels(text)

    def on(u, v):
        i, j = math.floor(u / big + wide / 2), math.floor(5 / 2 - v / big)
        return (i, j) in dots
    return on


# 1. The Final Desk

RING, CLEAR, MID = 34, 10.2, 9
PLATE = {'smooth_stone': 9, 'polished_andesite': 2}


def spoke(rr, th, n, half):
    """Whether a point of a wheel lies on one of its n spokes."""
    part = 360 / n
    return abs(rr * math.sin(math.radians((th + part / 2) % part - part / 2))) <= half


def leaf(u, v, w):
    """A vault door seen from its own middle: u across, v up and w out of the room. Its wheel is on the inside."""
    rr, th = math.hypot(u, v), math.degrees(math.atan2(v, u)) % 360
    if rr > CLEAR:
        return None
    if 0.5 <= w < 2.5:
        return DARK if rr > 9.1 else PLATE
    if -0.5 <= w < 0.5:
        return None if rr > 9.4 else BLACK if rr > 8.4 else PLATE
    if -2.5 <= w < -0.5:
        return None if rr > 8.7 else DARK if rr > 7.6 else PLATE
    if -3.5 <= w < -2.5:
        return DARK if rr < 2.4 else DARK if 5.7 <= rr < 7.1 and spoke(rr, th, 8, 1.4) else COPPER if rr < 8.4 and spoke(rr, th, 8, 0.6) else None
    if -4.5 <= w < -3.5:
        return DARK if rr < 1.6 else None
    if -5.5 <= w < -4.5:
        return 'smooth_stone' if rr < 1.1 else ORANGE if 3.4 <= rr < 4.6 or rr < 4.6 and spoke(rr, th, 4, 0.6) else None
    if 2.5 <= w < 3.5:
        return DARK if rr < 3.2 else COPPER if 7.2 <= rr < 8.4 and spoke(rr, th, 12, 0.7) else None
    return None


def arms(u, v, w):
    """What carries a door from its hinge."""
    return DARK if 2.5 <= w < 4.5 and 0 <= u <= 11.5 and abs(abs(v) - 1 - u * 0.44) <= 1.1 else None


def gate(k, cx, cz, angle, n, state='shut'):
    """One of the eight in its frame. state is shut, open or gone."""
    a = math.radians(angle)
    ox, oz = cx + math.cos(a) * RING, cz + math.sin(a) * RING
    small = digits(str(n), 1)
    swing = math.radians(50)

    def paint(u, y, w):
        v = y - MID
        rr, th = math.hypot(u, v), math.degrees(math.atan2(v, u)) % 360
        post = math.hypot(u - 11.5, w - 5.0)
        if post <= 1.6 and v <= 9 or post <= 2.3 and 4.8 <= abs(v) <= 7.2:
            if state != 'gone' or v <= -4 + u * 0.4:
                return STEEL if post > 1.6 else DARK
        if state == 'shut' and arms(u, v, w):
            return DARK
        if rr <= CLEAR:
            return leaf(u, v, w) if state == 'shut' else 'air' if abs(w) < 4.5 else None
        if abs(w) < 2.5 and rr <= 13.2:
            return DARK if rr <= 11.2 else POUR
        if 2.5 <= abs(w) < 3.5 and rr <= 12.4:
            return BULB if w < 0 and rr > 11.3 and spoke(rr, th + 22.5, 8, 0.7) else DARK if spoke(rr, th, 24, 0.75) else POUR
        if y <= 5 and abs(u) <= 11.4 and abs(w) < (4.5 if y <= 2 else 3.5):
            return POUR
        if 12 <= v <= 19.4 and abs(u) <= 3.4 and abs(w) < 1.5:
            edge = abs(u) > 2.4 or v > 18.4
            return DARK if edge else YELLOW if abs(w) >= 0.5 and small(u if w < 0 else -u, v - 15.5) else BLACK
        if 12 <= v <= 14 and 3.4 < abs(u) <= 5 and abs(w) < 1.5:
            return (RED if state == 'shut' else 'redstone_lamp') if v > 12.5 else DARK
        return None
    turned(k, ox, oz, angle, 14.4, range(1, MID + 20), paint, 8)
    if state == 'open':
        def swung(u, y, w):
            du, dw = u - 11.5, w - 5.0
            p, q = du * math.cos(swing) - dw * math.sin(swing) + 11.5, du * math.sin(swing) + dw * math.cos(swing) + 5.0
            return arms(p, y - MID, q) or leaf(p, y - MID, q)
        turned(k, ox, oz, angle, 14, range(1, MID + 11), swung, 22)
    return k


def between(y):
    """Half the width of a piece of the wall at a height: it has to fit between two round frames."""
    return min(6.4, RING * math.tan(math.pi / 8) + 0.3 - math.sqrt(max(0.0, 13.2 ** 2 - (y - MID) ** 2)))


def final_desk(c):
    """Eight round doors as high as a house stand in a ring in a pit and there is no wall between them."""
    k = Potter(c.build('lastreading_final_desk', (109, 57, 109), 'the closing room. The doors were delivered first and the walls were to follow. The crew has locked all eight in order every night since. '
                       'One of them has come off its hinges and it fell outward'), grain=(3.0, 2.0))
    CX, CZ = 54, 52

    def way(x, z):
        return math.hypot(x - CX, z - CZ), math.degrees(math.atan2(z - CZ, x - CX)) % 360

    def recess(x, z):
        return abs(x - CX) <= 17.5 and CZ < z <= 107

    def floor(x, z, r, th):
        if r > 28.6:
            for q in range(16):
                a = math.radians(q * 22.5)
                if r < 31.5 and abs((x - CX) * math.sin(a) - (z - CZ) * math.cos(a)) < 1.5 and (x - CX) * math.cos(a) + (z - CZ) * math.sin(a) > 0:
                    return COPPER
            return POUR if r < 32.5 else {'cc:ash_drift': 6, 'cc:poured_grey': 3, 'light_gray_concrete': 2}
        if r > 27.5:
            return BLACK
        if r > 25.6:
            return COPPER if spoke(r, th, 36, 0.7) else DARK
        if 17.4 <= r < 19.4:
            return stripe(th, 7.5)
        if r < 4.6:
            return ORANGE if 1.5 < r < 3.2 else BLACK
        if spoke(r, th, 8, 0.55) or 11.6 <= r < 12.5:
            return 'polished_deepslate'
        if abs(r - 22.6) < 0.8 and spoke(r, th + 22.5, 8, 0.8):
            return RED
        return POUR if 12.5 <= r < 17.4 else PLATE

    # The pit: a flat floor, a step round it and a wall that holds the ash back.
    for x in range(109):
        for z in range(109):
            r, th = way(x, z)
            if r <= 44.5 or recess(x, z):
                k.set(x, 0, z, floor(x, z, r, th))
            elif r <= 49.5:
                k.fill(x, 0, z, x, 3, z, CORE).set(x, 4, z, stripe(th, 2.4) if r < 45.6 else {'cc:ash_drift': 5, 'light_gray_concrete': 2, 'cc:poured_grey': 2})
            elif r <= 51 or abs(x - CX) <= 19 and z > CZ:
                rib = spoke(r, th, 40, 0.8)
                k.fill(x, 0, z, x, 7, z, CORE).set(x, 8, z, stripe(th, 2.2))
                if r <= 51 and not rib:
                    k.fill(x, 5, z, x, 7, z, POUR)
    for x in range(109):
        for z in range(109):
            r, th = way(x, z)
            if 47.4 <= r <= 49.5 and spoke(r, th + 9, 20, 1.1) and not recess(x, z):
                k.fill(x, 5, z, x, 7 if r > 48.4 else 5, z, CORE)

    # The doors, numbered from the north by the east. Five stands open and seven has gone.
    for n in range(1, 9):
        gate(k, CX, CZ, n * 45 - 135, n, 'open' if n == 5 else 'gone' if n == 7 else 'shut')

    # Seven. It fell outward, on the step and the wall, and lies there with its wheel up. That is the way in from the west.
    up, over = math.sin(math.radians(26.6)), math.cos(math.radians(26.6))
    for x in range(0, 21):
        for z in range(CZ - 12, CZ + 13):
            top = -1
            for y in range(0, 16):
                out, high = CX - x - 44.5, y - 2.0
                s, m = out * over + high * up, high * over - out * up
                block = leaf(z - CZ, s, -m)
                edge = math.hypot(z - CZ, s)
                if not block and 8.6 < edge <= 10.4 and -0.6 <= m < 2.4:
                    block = ASH
                if block:
                    k.set(x, y, z, block)
                    top = max(top, y if m < 2.5 else -1)
                elif y > top >= 0 and edge < 10.4 and y > 0:
                    k.air(x, y, z, x, y, z)
            if top > 0:
                for y in range(0, top):
                    k.soft(x, y, z, {'cc:poured_grey': 5, 'gravel': 2, 'cc:ash_drift': 3})
            if top >= 0 or abs(z - CZ) < 11 and way(x, z)[0] <= 51:
                for y in range(1, round(8.4 - x * 0.45) + 1):
                    k.soft(x, y, z, ASH)
    for s in (-1, 1):
        for i, (d, r) in enumerate(((41, 2.4), (46, 3.0))):
            k.rock(CX - d, 1 + i, CZ + s * (11 + i % 2), r, CORE, 0.8)
        k.line((CX - 38, 1, CZ + s * 11), (CX - 43, 3, CZ + s * 13), DARK, 0.8)

    # The stair on the east side, down to the gap between two and three.
    k.flight(93, 1, 35, 'east', 4, 5, 'stone_brick_stairs', under=CORE).fill(97, 0, 35, 97, 4, 39, CORE)
    k.flight(98, 5, 35, 'east', 4, 5, 'stone_brick_stairs', under=CORE)
    for z in (34, 40):
        for i in range(10):
            k.fill(93 + i, 1, z, 93 + i, 2 + i - (i > 4) - (i > 5), z, POUR)
            k.set(93 + i, 3 + i - (i > 4) - (i > 5), z, 'smooth_stone_slab[type=bottom]')
        k.fill(103, 1, z, 103, 10, z, 'gray_concrete').set(103, 11, z, RED)
    k.fill(102, 8, 35, 104, 8, 39, PALE).air(102, 9, 35, 104, 12, 39)

    # One piece of the wall came and stands between one and two. The crew counts the nights on it.
    def piece(cx, cz, angle, lift, text, marks):
        word, deep = digits(text, 1), 1.6

        def paint(u, y, w):
            h = y - lift
            wide = between(h)
            if not 1 <= h <= 21 or abs(u) > wide or abs(w) > deep:
                return None
            if h >= 20 or h <= 1:
                return DARK
            if abs(w) > deep - 0.8:
                if word(u if w < 0 else -u, h - 16.5):
                    return YELLOW
                if marks and h < 14 and h % 4 and int(u + 40) % 2 == 0 and abs(u) < wide - 0.6 and (int(u + 40) // 2 + int(h // 4)) % 5:
                    return 'white_concrete'
            return PALE if abs(u) < wide - 1.1 else POUR
        turned(k, cx, cz, angle, 7, range(lift + 1, lift + 22), paint, 2)
    far = RING / math.cos(math.pi / 8)
    a = math.radians(-67.5)
    piece(round(CX + math.cos(a) * far), round(CZ + math.sin(a) * far), -90, 0, '1/8', True)

    # The second hangs on the crane.
    TX, TZ, HOOK = 20, 9, 38
    paint = {'yellow_concrete': 4, 'yellow_terracotta': 3}
    k.fill(TX - 4, 7, TZ - 4, TX + 4, 8, TZ + 4, POUR).fill(TX - 3, 9, TZ - 3, TX + 3, 9, TZ + 3, DARK)
    for y in range(10, 51):
        for sx in (-2, 2):
            for sz in (-2, 2):
                k.set(TX + sx, y, TZ + sz, paint)
        if y % 5 == 0:
            k.ring(TX - 2, y, TZ - 2, TX + 2, y, TZ + 2, paint)
        else:
            q = y % 5 - 2.5
            for sx, sz in ((round(q), -2), (-round(q), 2), (-2, round(q)), (2, -round(q))):
                k.soft(TX + sx, y, TZ + sz, 'iron_bars')
    k.ladder(TX, TZ + 1, 10, 50, 'north', back=paint)
    k.fill(TX - 3, 51, TZ - 3, TX + 3, 51, TZ + 3, DARK).set(TX, 51, TZ + 1, 'ladder[facing=north]')
    k.fill(TX - 1, 9, TZ + 1, TX + 1, 9, TZ + 1, DARK)
    for z in range(TZ - 8, HOOK + 7):
        for sx in (-1, 1):
            k.set(TX + sx, 52, z, paint)
        if z % 3 == 0:
            k.set(TX, 52, z, paint)
        h = 55 if TZ - 5 <= z <= HOOK - 3 else 54
        k.set(TX, h, z, paint)
        if z % 3 == 1 and abs(z - TZ - 1) > 1:
            k.fill(TX, 53, z, TX, h - 1, z, 'iron_bars')
    k.fill(TX - 2, 47, TZ - 8, TX + 2, 51, TZ - 5, CORE).fill(TX - 2, 49, TZ - 8, TX + 2, 49, TZ - 5, YELLOW)
    # The cab hangs under the arm, on the side of the pit. It has the best view of the post and one lever.
    k.fill(TX - 2, 47, TZ + 4, TX + 2, 47, TZ + 9, DARK).fill(TX - 2, 48, TZ + 4, TX + 2, 51, TZ + 9, paint).air(TX - 1, 48, TZ + 4, TX + 1, 50, TZ + 8)
    k.fill(TX - 1, 48, TZ + 9, TX + 1, 50, TZ + 9, 'glass_pane').fill(TX - 2, 49, TZ + 6, TX - 2, 50, TZ + 8, 'glass_pane').fill(TX + 2, 49, TZ + 6, TX + 2, 50, TZ + 8, 'glass_pane')
    k.fill(TX - 1, 47, TZ + 3, TX + 1, 47, TZ + 3, DARK).air(TX - 1, 48, TZ + 2, TX + 1, 50, TZ + 3)
    k.fill(TX - 1, 47, TZ - 1, TX + 1, 47, TZ + 2, DARK).set(TX, 47, TZ + 1, 'ladder[facing=north]').fill(TX, 48, TZ + 2, TX, 50, TZ + 2, paint)
    k.set(TX + 1, 48, TZ + 8, 'lever[face=floor,facing=south]').set(TX - 1, 48, TZ + 5, 'barrel[facing=up]').set(TX - 1, 49, TZ + 5, 'lantern')
    k.fill(TX - 1, 51, HOOK - 1, TX + 1, 51, HOOK + 1, DARK)
    for s in (-3, 0, 3):
        k.line((TX, 50, HOOK), (TX, 48, HOOK + s), CHAIN)
    piece(TX, HOOK, 180, 26, '2/8', False)

    # The desk. It has the north door for a back rest.
    X0, X1, Z0, Z1, UP = 46, 62, 22, 28, 7
    k.fill(X0, 1, Z0, X1, UP - 1, Z1, CORE).fill(X0, UP, Z0, X1, UP, Z1, PALE)
    for x in range(X0, X1 + 1):
        for z in range(18, Z0):
            for y in range(1, 7):
                k.soft(x, y, z, CORE)
    for x in range(X0, X1 + 1):
        k.set(x, UP, Z1, stripe(x))
    k.fill(X0 + 2, 1, Z1, X1 - 2, UP - 1, Z1, BLACK)
    letters(k, CX - 5, 1, Z1, '100', YELLOW, 'south')
    for i in range(7):
        for x in (X1 + 7 - i, X0 - 7 + i):
            for z in range(19, Z0):
                for y in range(1, i + 2):
                    k.soft(x, y, z, CORE)
    k.flight(X0 - 7, 1, Z0, 'east', 7, 6, 'stone_brick_stairs', under=CORE)
    k.flight(X1 + 7, 1, Z0 + 5, 'west', 7, 6, 'stone_brick_stairs', under=CORE)
    k.fill(CX - 3, UP + 1, 26, CX + 3, UP + 1, 26, 'dark_oak_slab[type=top]')
    for s in (-3, 3):
        k.set(CX + s, UP + 1, 26, 'dark_oak_planks').set(CX + s * 5 // 3 - (s < 0), UP + 1, 26, 'air')
    k.set(CX - 2, UP + 2, 26, 'lantern').set(CX + 2, UP + 2, 26, 'red_candle[candles=1,lit=true]').set(CX + 3, UP + 2, 26, 'stone_button[face=floor,facing=south]')
    k.set(CX - 3, UP + 2, 26, 'white_carpet').set(CX - 1, UP + 2, 26, 'white_carpet').chair(CX, UP + 1, 25, 'south', 'dark_oak_stairs')
    for s in (-1, 1):
        k.fill(CX + s * 7, UP + 1, 28, CX + s * 7, UP + 5, 28, 'gray_concrete').set(CX + s * 7, UP + 6, 28, RED)
        k.set(CX + s * 5, UP + 1, 28, 'iron_bars').set(CX + s * 6, UP + 1, 28, 'iron_bars')
    k.loot(CX - 5, UP + 1, 24, 'south', 'lastreading_final_desk').loot(CX + 5, UP + 1, 24, 'south', 'lastreading_final_desk')
    k.stand(CX - 6, UP + 1, 26, 0, 'sealsuit').stand(CX + 6, UP + 1, 26, 0, 'sealsuit')
    k.note(CX, UP + 2, 26, 'The Order',
           'Close the post. Lock every door in order. Seal the lower hatch. Report when it is done. Do not leave one door open to see whether it is still closing.',
           'Receipt, Post 100. Received. Closing.\nReceipt, Post 100. Received. Closing.\nReceipt, Post 100. Received. Closing.', facing='north')

    k.lair((CX, 1, CZ), (CX, 1, CZ + 28))

    # Four rooms in the wall of the pit, each at the end of a passage under the step.
    def room(x0, x1, z0, z1, floor_):
        k.fill(x0 - 1, 0, z0 - 1, x1 + 1, 6, z1 + 1, CORE).fill(x0, 0, z0, x1, 0, z1, floor_).air(x0, 1, z0, x1, 5, z1)
        for x in range(x0 - 2, x1 + 3):
            for z in range(z0 - 2, z1 + 3):
                if 0 <= x < 109 and 0 <= z < 109 and way(x, z)[0] > 51 and (x0 - 1 <= x <= x1 + 1 and z0 - 1 <= z <= z1 + 1):
                    k.fill(x, 7, z, x, 8, z, ASH)
        drift(k, (x0 + x1) / 2, (z0 + z1) / 2, 11.5, 3, 'cc:ash_drift', x0 + z0, y=9)
        for y, block in ((1, 'cyan_terracotta'), (2, 'cyan_terracotta'), (3, 'orange_terracotta'), (4, 'light_gray_concrete'), (5, 'light_gray_concrete')):
            k.fill(x0, y, z0 - 1, x1, y, z0 - 1, block).fill(x0, y, z1 + 1, x1, y, z1 + 1, block).fill(x0 - 1, y, z0, x0 - 1, y, z1, block).fill(x1 + 1, y, z0, x1 + 1, y, z1, block)
        for x in range(x0 + 3, x1, 5):
            k.fill(x, 5, z0, x, 5, z1, 'stripped_dark_oak_log[axis=z]').set(x, 5, z0 + 3, BULB).set(x, 5, z1 - 3, BULB)

    def passage(x0, x1, z, first):
        """Three wide and three high under the step, with a painted frame where it leaves the pit."""
        k.fill(x0, 0, z, x1, 0, z + 2, PALE).air(x0, 1, z, x1, 3, z + 2)
        for zz in (z - 1, z + 3):
            for y in range(1, 5):
                k.set(first, y, zz, stripe(y, 1))
        k.fill(first, 4, z, first, 4, z + 2, BLACK).set(first, 4, z + 1, RED)
    # The keys.
    room(92, 105, 5, 19, OAK)
    passage(80, 92, 17, 84)
    k.fill(92, 1, 5, 105, 1, 5, 'dark_oak_planks').fill(92, 2, 5, 105, 4, 5, 'spruce_planks').fill(92, 1, 6, 105, 1, 6, 'dark_oak_slab[type=top]')
    for i in range(8):
        x = 93 + i + i // 2
        k.set(x, 3, 6, 'air' if i == 6 else 'tripwire_hook[facing=south,attached=false]').set(x, 4, 5, 'yellow_terracotta' if i == 6 else YELLOW)
    k.set(95, 2, 6, 'lantern').set(104, 2, 6, 'candle[candles=2,lit=true]').set(99, 2, 6, 'white_carpet')
    k.fill(105, 1, 9, 105, 3, 17, 'barrel[facing=west]').fill(105, 3, 11, 105, 3, 14, 'air').set(105, 2, 13, 'chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_2_occupied=true]')
    k.rug(95, 10, 102, 13, 1, 'gray', 'orange').table(97, 1, 11, 4, 2, 'dark_oak', ('lantern', 'brown_candle[candles=3,lit=true]', 'white_carpet'))
    k.loot(103, 1, 18, 'north', 'lastreading_final_desk')
    k.note(97, 2, 6, 'Key Book',
           'Eight doors, eight keys. We sign for them at dusk. One, two, three, four, five, six, eight.',
           'You can walk round every one of them. We have reported it. We were told the wall is on its way and to lock what we have.', facing='south')
    hung(k, 94, 4, 12, 'lantern[hanging=true]')
    hung(k, 103, 4, 9, 'lantern[hanging=true]')
    # The ready room, where nobody is ready. Four beds and nothing to sit on.
    room(92, 105, 85, 99, PALE)
    passage(80, 92, 85, 84)
    for i in range(4):
        z = 87 + i * 3
        k.bed(103, 1, z, 'east', 'orange').set(105, 1, z + 1, 'barrel[facing=west]').set(105, 2, z + 1, 'lantern' if i % 2 else 'air').set(105, 3, z, 'yellow_terracotta')
    k.fill(94, 1, 99, 100, 1, 99, 'dark_oak_slab[type=top]').fill(94, 1, 99, 94, 1, 99, 'dark_oak_planks').fill(100, 1, 99, 100, 1, 99, 'dark_oak_planks')
    k.set(95, 2, 99, 'potted_dead_bush').set(98, 2, 99, 'candle[candles=3,lit=true]').set(100, 2, 99, 'cake[bites=5]')
    for i in range(4):
        k.fill(93 + i * 2, 1, 84, 93 + i * 2, 4, 84, 'smooth_stone')
    k.fill(92, 1, 92, 92, 3, 96, 'spruce_planks')
    for i, z in enumerate((92, 94, 96)):
        k.set(93, 3, z, 'tripwire_hook[facing=east,attached=false]')
    k.stand(95, 1, 95, 270, 'sealsuit').stove(97, 1, 99, 'north', 0)
    k.loot(105, 1, 86, 'west', 'lastreading_final_desk', 'barrel')
    k.note(94, 1, 89, 'Night Shift',
           'Locked up at 22:00. Locked up at 22:00. Locked up at 22:00. The doors are shut each morning and none of us shut them.',
           'We are told the post is closed. Somebody should tell the post.', facing='west')
    hung(k, 98, 4, 91, 'lantern[hanging=true]')
    hung(k, 95, 4, 97, 'lantern[hanging=true]')
    # The winch of the crane.
    room(4, 16, 5, 19, DARK)
    passage(16, 28, 17, 24)
    for x in range(8, 14):
        for y in range(1, 6):
            for z in range(6, 13):
                d = math.hypot(y - 3, z - 9)
                if d <= (2.5 if x in (8, 13) else 1.5):
                    k.set(x, y, z, ('orange_concrete' if d > 1.5 else DARK) if x in (8, 13) else 'stripped_dark_oak_log[axis=x]')
        if 8 < x < 13:
            k.soft(x, 5, 9, 'iron_chain[axis=x]').soft(x, 3, 7, 'iron_chain[axis=x]').soft(x, 3, 11, 'iron_chain[axis=x]')
    k.line((13, 5, 8), (16, 5, 6), CHAIN)
    k.fill(4, 1, 9, 6, 2, 12, 'smooth_stone').fill(4, 3, 10, 5, 3, 11, 'waxed_copper_block').set(7, 3, 9, 'waxed_copper_block').set(6, 3, 9, 'waxed_copper_block').set(7, 1, 11, 'lever[face=wall,facing=east]').set(5, 1, 13, RED)
    k.fill(14, 1, 5, 16, 2, 5, 'barrel[facing=south]').set(16, 1, 7, 'grindstone[face=floor,facing=west]').set(4, 1, 6, 'smithing_table').set(4, 1, 8, 'anvil[facing=north]')
    k.loot(4, 1, 17, 'east', 'lastreading_final_desk', 'barrel')
    k.note(16, 1, 12, 'Crane Log',
           'Lifted all eight doors in one week. Lifted the first piece of wall. Then the order came and it said to close, so we stopped where we were.',
           'The second piece is still on the hook. It turns a little at night. Nobody has told it to stop either.', facing='west')
    hung(k, 6, 4, 9, 'lantern[hanging=true]')
    hung(k, 13, 4, 14, 'lantern[hanging=true]')
    # A drain that ends in the ash. On low ground it comes out in the open.
    k.fill(0, 0, 84, 24, 5, 88, CORE).fill(0, 0, 85, 28, 0, 87, DARK).air(0, 1, 85, 28, 3, 87)
    for x in range(2, 25, 5):
        k.fill(x, 1, 84, x, 3, 84, 'waxed_exposed_copper').fill(x, 1, 88, x, 3, 88, 'waxed_exposed_copper').fill(x, 4, 85, x, 4, 87, 'waxed_exposed_copper')
        if x in (7, 17):
            k.set(x, 4, 86, BULB)
    for x in range(0, 25):
        for z in range(84, 89):
            if way(x, z)[0] > 51:
                k.fill(x, 6, z, x, 8, z, ASH)
    drift(k, 1, 86, 2.6, 1, 'cc:ash_drift', 5)

    # What stands about: the fence that leans in over the pit, drifts in the corners and the crates the doors came in.
    for q in range(24):
        a = math.radians(q * 15 + 5)
        x, z = round(CX + 50.4 * math.cos(a)), round(CZ + 50.4 * math.sin(a))
        if 33 <= z <= 41 and x > CX or abs(z - CZ) < 13 and x < CX or z > 100 or not (0 < x < 108 and 0 < z < 108) or k.empty(x, 8, z) or abs(x - TX) < 6 and z < 16:
            continue
        leaning(k, x, 9, z, CX - x, CZ - z)
    for q in range(12):
        a = math.radians(q * 30 + 11)
        x, z = round(CX + 46.6 * math.cos(a)), round(CZ + 46.6 * math.sin(a))
        if k.get(x, 4, z) and k.empty(x, 5, z) and not (abs(z - CZ) < 14 and x < CX) and not (32 < z < 42 and x > CX):
            k.fill(x, 5, z, x, 7, z, 'gray_concrete').set(x, 8, z, 'lantern')
    for i, (d, th, r, h) in enumerate(((43, -75, 4.0, 3), (43, 20, 3.6, 2), (43.6, 60, 4.2, 3), (43, 118, 3.4, 2), (43, 152, 3.8, 3), (43.4, -110, 3.6, 2), (42.6, -20, 3.0, 2))):
        drift(k, CX + d * math.cos(math.radians(th)), CZ + d * math.sin(math.radians(th)), r, h, 'cc:ash_drift', i)
    for i, (x, z, w, h, d) in enumerate(((60, 97, 6, 4, 4), (88, 62, 3, 3, 5))):
        k.fill(x, 1, z, x + w, h, z + d, 'spruce_planks')
        for xx in (x, x + w):
            for zz in (z, z + d):
                k.fill(xx, 1, zz, xx, h, zz, 'stripped_dark_oak_log[axis=y]')
        k.fill(x, h, z, x + w, h, z, 'stripped_dark_oak_log[axis=x]').fill(x, h, z + d, x + w, h, z + d, 'stripped_dark_oak_log[axis=x]')
    k.fill(61, 1, 96, 65, 3, 98, 'air').fill(61, 1, 99, 65, 1, 100, 'hay_block').set(62, 2, 100, ORANGE).set(64, 2, 99, 'hay_block')
    # Spare wheels, one flat on the floor and one against the wall, and rods for the bolts.
    for u in range(-5, 6):
        for v in range(-5, 6):
            rr, th = math.hypot(u, v), math.degrees(math.atan2(v, u)) % 360
            if 3.4 <= rr < 4.6 or rr < 3.4 and spoke(rr, th, 4, 0.6):
                k.soft(28 + u, 1, 80 + v, ORANGE)
                k.soft(45 + u, 6 + v, 106 if v > 0 else 105, ORANGE)
    for i, (y, z) in enumerate(((1, 102), (1, 103), (1, 104), (2, 103), (2, 102))):
        k.fill(56, y, z, 66 - i % 2, y, z, 'waxed_exposed_copper' if i % 2 else 'waxed_copper_block')
    k.note(27, 1, 41, 'Door Seven',
           'Seven came down on the night of the ninth. It fell outward. We looked for what had leaned on it. The ash in front of it was smooth.',
           'We have asked for a new hinge. Until it comes we lock it where it lies.', facing='east')
    k.note(70, 1, 25, 'Delivery Note',
           'For Post 100. Doors, round, eight. Received. Walls, one piece of eight. Received. The rest is to follow.',
           'Please do not close before it arrives.', facing='south')
    finish(k)


# 2. The Siren Post

def horn(k, x, z, mouth, throat, wide, thin, bend, skin, lining, lip, wall=2.0):
    """A horn that stands on end: wide at its mouth and thin at its throat, whichever of the two is higher."""
    lo, hi, to = min(mouth, throat), max(mouth, throat), 1 if throat > mouth else -1

    def size(y):
        return thin + (wide - thin) * max(0.0, abs(y - throat) / (hi - lo)) ** bend
    for y in range(lo, hi + 1):
        r, less, edge = size(y), size(y + to), abs(y - mouth) <= 1
        for a in range(math.floor(x - r) - 1, math.ceil(x + r) + 2):
            for b in range(math.floor(z - r) - 1, math.ceil(z + r) + 2):
                d = math.hypot(a - x, b - z)
                if d <= r + (0.7 if edge else 0):
                    outer = d > less or max(math.hypot(abs(a - x) + 1, b - z), math.hypot(a - x, abs(b - z) + 1)) > r
                    if d > r - min(wall, r * 0.6) or y == throat:
                        k.set(a, y, b, lip if edge else skin if outer else lining)
                    else:
                        k.air(a, y, b, a, y, b)
    return k


def siren_post(c):
    """Four horns as high as a house hang from a gantry with their mouths down. Out of the hatch under them comes a fifth."""
    k = Potter(c.build('lastreading_siren_post', (85, 63, 85), 'the plans say that outside is down, so the horns hang over the shaft and the fence leans in. There are four on the drawing. '
                       'The fifth came up through the hatch and nobody here ordered it'), grain=(2.8, 2.0))
    C = 42

    def way(x, z):
        return math.hypot(x - C, z - C), math.degrees(math.atan2(z - C, x - C)) % 360

    def spot(r, deg):
        return round(C + r * math.cos(math.radians(deg))), round(C + r * math.sin(math.radians(deg)))

    def rise(r, th):
        t = math.radians(th)
        x, z = r * math.cos(t), r * math.sin(t)
        return 10.4 - max(0.0, r - 31.4) * 0.6 + min(1.0, max(0.0, r - 31) / 3) * (0.9 * math.sin(x * 0.29 + z * 0.13) + 0.8 * math.sin(z * 0.31 - x * 0.17 + 2) + 0.4 * math.sin(t * 9))

    # The bank, the step inside it and the floor of the shaft.
    for x in range(85):
        for z in range(85):
            r, th = way(x, z)
            if r <= 17.3:
                ring = 12.4 <= r < 13.8
                k.set(x, 0, z, stripe(th, 9) if ring else DARK if r < 12.4 else {'cc:poured_grey': 4, 'cc:ash_drift': 3, 'light_gray_concrete': 1})
            elif r <= 23.5:
                k.fill(x, 0, z, x, 4, z, CORE).set(x, 5, z, stripe(th, 6) if r < 18.4 else {'light_gray_concrete': 3, 'cc:poured_grey': 3, 'cc:ash_drift': 2})
                if spoke(r, th, 36, 0.6) and r < 18.3:
                    k.fill(x, 1, z, x, 4, z, DARK)
            elif r <= 31:
                k.fill(x, 0, z, x, 9, z, CORE).set(x, 10, z, stripe(th, 4.6) if r < 24.6 else {'cc:ash_drift': 5, 'light_gray_concrete': 2, 'cc:poured_grey': 2})
                if r < 24.6:
                    k.fill(x, 6, z, x, 9, z, DARK if spoke(r, th, 30, 0.7) else POUR)
            else:
                h = round(min(10.4, rise(r, th)))
                if h > 4:
                    k.fill(x, 1, z, x, h, z, 'cc:ash_drift')
                    if h > 5 and (x * 7 + z * 13) % 97 < 3:
                        k.set(x, h, z, SLAG)

    # Two rooms under the walk on the bank, with a window on the shaft from one end to the other.
    def room(a0, a1, doors, floor_):
        for x in range(85):
            for z in range(85):
                r, th = way(x, z)
                if not a0 <= th <= a1:
                    continue
                if 24.6 <= r <= 30.2 and a0 + 2 <= th <= a1 - 2:
                    k.set(x, 5, z, floor_).air(x, 6, z, x, 9, z)
                    if r > 29.3:
                        k.fill(x, 6, z, x, 7, z, 'cyan_terracotta').set(x, 8, z, 'orange_terracotta').set(x, 9, z, PALE)
                    elif abs((th - a0) % 14 - 7) < 1.0:
                        k.set(x, 9, z, 'stripped_dark_oak_log[axis=y]')
                    if 27 < r < 28.2 and abs((th - a0) % 14) < 1.1:
                        k.set(x, 9, z, BULB)
                elif 23.5 < r < 24.6 and a0 + 3 <= th <= a1 - 3:
                    if any(abs(th - d) < 2.6 for d in doors):
                        k.air(x, 6, z, x, 8, z)
                    elif not spoke(r, th, 30, 0.7):
                        k.fill(x, 7, z, x, 8, z, 'light_blue_stained_glass')
    room(56, 124, (66, 114), PALE)
    room(236, 304, (246, 294), DARK)

    # The way in: up the bank from the west under the board, down to the step and down again to the floor.
    k.fill(0, 4, C - 3, 4, 4, C + 3, PALE).air(0, 5, C - 3, 4, 9, C + 3)
    k.flight(5, 5, C - 2, 'east', 6, 5, 'stone_brick_stairs', under=CORE)
    k.fill(5, 1, C - 2, 10, 4, C + 2, CORE)
    for z in (C - 3, C + 3):
        for x in range(3, 12):
            k.fill(x, 4, z, x, min(11, x + 1), z, 'dark_oak_planks')
        for x in (3, 7, 11):
            k.fill(x, 4, z, x, min(12, x + 2), z, 'dark_oak_log[axis=y]')
            k.set(x, min(13, x + 3), z, 'lantern')
    k.fill(11, 10, C - 2, 18, 10, C + 2, PALE)
    k.flight(23, 6, C + 2, 'west', 5, 5, 'stone_brick_stairs', under=CORE)
    k.flight(29, 1, C + 2, 'west', 5, 5, 'stone_brick_stairs', under=CORE)
    k.fill(24, 5, C - 2, 24, 5, C + 2, PALE).fill(24, 1, C - 2, 24, 4, C + 2, CORE)
    for z in (C - 3, C + 3):
        for i in range(5):
            k.soft(23 - i, 6 + i, z, DARK).soft(23 - i, 7 + i, z, 'iron_bars').soft(29 - i, 1 + i, z, DARK).soft(29 - i, 2 + i, z, 'iron_bars')

    # The board. Who goes in reads one side and who leaves reads the other.
    bx = 14
    for z in (C - 9, C + 9):
        k.fill(bx, 10, z, bx + 1, 28, z, DARK).fill(bx - 1, 10, z - 1, bx + 2, 11, z + 1, CORE)
        k.line((bx + 1, 12, z), (bx + 4, 10, z), DARK)
    k.fill(bx, 15, C - 8, bx + 1, 27, C + 8, 'white_concrete')
    for y in range(15, 28):
        for z in range(C - 8, C + 9):
            if y in (15, 27) or abs(z - C) == 8:
                k.fill(bx, y, z, bx + 1, y, z, stripe(z + y, 2))
    letters(k, bx, 22, C - 5, 'OUT', BLACK, 'west')
    letters(k, bx + 1, 22, C + 3, 'IN', BLACK, 'east')
    for j, half in enumerate((0, 1, 2)):
        for u in range(-half, half + 1):
            k.set(bx, 16 + j, C + u, 'red_concrete').set(bx + 1, 20 - j, C + u, 'red_concrete')
    k.fill(bx, 19, C, bx, 20, C, 'red_concrete').fill(bx + 1, 16, C, bx + 1, 17, C, 'red_concrete')
    for z in (C - 6, C + 6):
        k.set(bx - 1, 28, z, RED).set(bx, 28, z, DARK)

    # The gantry: four legs that lean together, tied twice.
    FOOT, HEAD, LOW, TOP = 20, 11, 11, 44

    def leg(y):
        return FOOT - (FOOT - HEAD) * (y - LOW) / (TOP - LOW)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.fill(C + sx * FOOT - 2, 10, C + sz * FOOT - 2, C + sx * FOOT + 2, 11, C + sz * FOOT + 2, CORE)
            for y in range(LOW + 1, TOP):
                x, z = round(C + sx * leg(y)), round(C + sz * leg(y))
                for a in (-1, 1):
                    for b in (-1, 1):
                        k.set(x + a, y, z + b, DARK)
                if y % 4 == 0:
                    k.ring(x - 1, y, z - 1, x + 1, y, z + 1, DARK)
                else:
                    q = -1 if y % 8 < 4 else 1
                    if y % 4 == 2:
                        for p in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                            k.set(x + p[0], y, z + p[1], 'iron_bars')
                if y in (17, 29, 41):
                    k.set(x, y, z, RED)
    for y in (22, 34):
        o = round(leg(y))
        for s in (-1, 1):
            k.fill(C - o, y, C + s * o, C + o, y, C + s * o, DARK).fill(C - o, y + 2, C + s * o, C + o, y + 2, C + s * o, DARK)
            k.fill(C + s * o, y, C - o, C + s * o, y, C + o, DARK).fill(C + s * o, y + 2, C - o, C + s * o, y + 2, C + o, DARK)
            for u in range(-o + 2, o - 1):
                if u % 3 == 0:
                    k.set(C + u, y + 1, C + s * o, 'iron_bars').set(C + s * o, y + 1, C + u, 'iron_bars')

    # The four that were ordered. Their mouths are down.
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, z = C + 10 * dx, C + 10 * dz
        horn(k, x, z, 21, 42, 6.7, 1.7, 2.3, COPPER, 'black_concrete', ORANGE)
        k.disc(x, 28, z, 4.6, DARK, 3.4).disc(x, 35, z, 2.9, DARK, 1.9)
        k.set(x, 33, z, RED).fill(x, 34, z, x, 41, z, CHAIN)
    # The deck over them, with the siren house on it and a hole to look down through.
    for x in range(C - 15, C + 16):
        for z in range(C - 15, C + 16):
            r, th = way(x, z)
            octo = max(abs(x - C), abs(z - C), (abs(x - C) + abs(z - C)) * 0.72)
            if octo > 14.6 or r < 2.2:
                continue
            k.set(x, 43, z, DARK if octo > 13.4 or (x - C) % 5 == 0 or (z - C) % 5 == 0 else 'smooth_stone').set(x, 44, z, stripe(th, 5) if octo > 13.4 else PLATE)
            if octo > 13.8:
                k.set(x, 45, z, 'iron_bars')
            if 7.6 < octo <= 8.8:
                post = (x + z) % 4 == 0
                k.fill(x, 45, z, x, 46, z, DEAL).fill(x, 47, z, x, 48, z, 'glass' if not post else DEAL).set(x, 49, z, DEAL).set(x, 50, z, DARK)
            elif octo <= 7.6:
                k.air(x, 45, z, x, 50, z)
    for j in range(8):
        half = 10.6 - j * 1.35
        for x in range(C - 11, C + 12):
            for z in range(C - 11, C + 12):
                octo = max(abs(x - C), abs(z - C), (abs(x - C) + abs(z - C)) * 0.72)
                if half - 1.9 < octo <= half:
                    k.set(x, 51 + j, z, COPPER if j % 2 else {'waxed_exposed_copper': 3, 'waxed_copper_block': 2})
    k.fill(C, 58, C, C, 61, C, 'iron_bars').set(C, 59, C, RED).set(C, 62, C, 'lightning_rod[facing=up]')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, z = C + 11 * dx, C + 11 * dz
        k.fill(x - 1, 45, z - 1, x + 1, 46, z + 1, COPPER).set(x, 47, z, BULB).set(x - 2 * dx, 45, z - 2 * dz, 'waxed_exposed_copper')
    # Doors of the siren house on the two sides where the catwalk and the lever are, then what it holds.
    for z in (C + 7, C + 8, C + 9):
        k.air(C - 5, 45, z, C - 4, 47, z)
    k.air(C - 5, 45, C + 9, C - 4, 47, C + 13)
    for x, z in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2), (-3, -1), (-3, 1), (3, -1), (3, 1), (-1, -3), (1, -3), (-1, 3), (1, 3)):
        k.set(C + x, 45, C + z, 'iron_bars')
    k.console(C - 2, 45, C - 7, 'south', 5).set(C + 5, 45, C - 5, 'lever[face=floor,facing=south]')
    k.fill(C + 6, 45, C - 2, C + 7, 46, C + 2, 'smooth_stone').set(C + 6, 47, C - 1, 'lever[face=floor,facing=west]').set(C + 6, 47, C + 1, 'lever[face=floor,facing=west]').set(C + 7, 47, C, RED)
    k.set(C - 7, 45, C - 2, 'barrel[facing=up]').set(C - 7, 45, C - 1, 'barrel[facing=east]').set(C - 7, 46, C - 2, 'lantern').set(C + 5, 45, C + 5, 'blue_wool').set(C + 4, 45, C + 5, 'gray_carpet')
    for x, z in ((C - 5, C - 5), (C + 5, C - 5), (C + 5, C + 5), (C - 5, C + 5)):
        k.fill(x, 50, z, x, 50, z, 'stripped_dark_oak_log[axis=y]').set(x, 49, z, 'lantern[hanging=true]')
    k.fill(C - 7, 50, C, C + 7, 50, C, 'stripped_dark_oak_log[axis=x]').fill(C, 50, C - 7, C, 50, C + 7, 'stripped_dark_oak_log[axis=z]')
    k.loot(C - 7, 45, C + 2, 'east', 'lastreading_siren_post')
    k.stand(C + 4, 45, C, 270, 'sealsuit')
    k.note(C - 4, 45, C - 6, 'Motor House',
           'There is a lever for on. We asked about off. They sent a second lever for on.',
           'If you stand at the rail you look straight down into it. We do not stand at the rail.', facing='south')

    # The stair tower on the bank and the catwalk from it to the deck.
    tx, tz = C - 4, C + 27
    k.fill(tx - 3, 9, tz - 3, tx + 3, 10, tz + 3, CORE)
    for y in range(11, 48):
        for a in (-3, 3):
            for b in (-3, 3):
                k.set(tx + a, y, tz + b, DARK)
        if y % 6 == 4:
            k.ring(tx - 3, y, tz - 3, tx + 3, y, tz + 3, DARK)
        elif y % 6 == 1 and y > 13:
            for u in range(-2, 3):
                for p in ((u, -3), (u, 3), (-3, u), (3, u)):
                    k.soft(tx + p[0], y, tz + p[1], 'iron_bars')
    k.fill(tx - 3, 44, tz - 3, tx + 3, 44, tz + 3, PLATE)
    k.spiral(tx, tz, 11, 44, 'smooth_stone_slab', 'polished_deepslate', 2, 0.5)
    for u in range(-3, 4):
        for p in ((u, 3), (-3, u), (3, u)):
            k.set(tx + p[0], 45, tz + p[1], 'iron_bars')
    for j in range(5):
        k.ring(tx - 4 + j, 48 + j, tz - 4 + j, tx + 4 - j, 48 + j, tz + 4 - j, COPPER if j % 2 else 'waxed_exposed_copper')
    k.set(tx, 52, tz, 'waxed_copper_block').set(tx, 51, tz, 'lantern[hanging=true]')
    for y in (22, 33):
        k.set(tx - 3, y, tz, RED).set(tx + 3, y, tz, RED)
    for z in range(C + 14, tz - 2):
        k.fill(tx - 1, 44, z, tx + 1, 44, z, 'smooth_stone').set(tx - 2, 44, z, DARK).set(tx + 2, 44, z, DARK).set(tx - 2, 45, z, 'iron_bars').set(tx + 2, 45, z, 'iron_bars')
        if z % 4 == 0:
            k.fill(tx - 1, 43, z, tx + 1, 43, z, DARK)
    k.air(tx - 1, 45, C + 13, tx + 1, 47, tz - 3)
    k.air(tx - 1, 11, tz - 3, tx + 1, 13, tz - 3)

    # The fifth. It pushed the plates of the hatch up on its way.
    for x in range(C - 13, C + 14):
        for z in range(C - 13, C + 14):
            r, th = way(x, z)
            part = abs((th + 22.5) % 45 - 22.5)
            if 5 < r <= 12.2 and part < 18.5 - (12.2 - r) * 0.7:
                y = 1 + int((12.2 - r) * 0.62)
                k.set(x, y, z, 'polished_deepslate' if part > 15.5 - (12.2 - r) * 0.7 or r > 11.2 else PLATE)
                if y > 1 and r < 8:
                    k.soft(x, y - 1, z, DARK)
    horn(k, C, C, 11, 0, 9.2, 4.0, 1.9, {'cc:slag_crust': 2, 'blackstone': 4, 'polished_blackstone_bricks': 1}, 'blackstone', {'polished_blackstone': 3, 'cc:slag_crust': 1}, 1.3)
    k.disc(C, 0, C, 2.7, {'cc:slag_crust': 2, 'blackstone': 1})
    # A bridge to listen from. It ends over the mouth and a ladder goes on.
    for x in range(C + 3, C + 25):
        k.fill(x, 11, C - 1, x, 11, C + 1, 'spruce_planks' if x % 5 else 'stripped_dark_oak_log[axis=z]').air(x, 12, C - 1, x, 14, C + 1)
        for z in (C - 2, C + 2):
            if x < C + 22:
                k.set(x, 11, z, 'dark_oak_planks').set(x, 12, z, 'dark_oak_fence')
    for x in (C + 9, C + 17):
        for z in (C - 2, C + 2):
            k.fill(x, 0, z, x, 10, z, 'dark_oak_log[axis=y]').set(x, 13, z, 'lantern')
    k.fill(C + 3, 12, C - 2, C + 3, 12, C - 1, 'dark_oak_fence').fill(C + 3, 12, C + 1, C + 3, 12, C + 2, 'dark_oak_fence')
    k.ladder(C + 2, C, 1, 11, 'west', back='dark_oak_planks')
    k.fill(C + 3, 11, C, C + 3, 11, C, 'spruce_planks').air(C + 3, 12, C, C + 3, 14, C)
    k.loot(C - 2, 1, C, 'east', 'lastreading_siren_post')
    k.set(C - 2, 1, C + 1, 'lantern').set(C - 1, 1, C - 2, 'white_candle[candles=2,lit=true]')
    k.note(C + 1, 1, C - 2, 'What It Says',
           'It is a very good copy of ours. It has the same dent.', 'It starts half a second before we do.', facing='south')
    k.note(C + 21, 12, C - 3, 'Listening Bridge',
           'There are four horns on the plan. We counted five. The fifth is under the hatch and it points up.',
           'Management says there is no fifth horn. Management has asked us to turn it down.', facing='west')
    k.fill(C + 20, 11, C - 4, C + 22, 11, C - 2, 'spruce_planks').soft(C + 21, 10, C - 3, 'dark_oak_planks')

    # What the two rooms hold. North the generator that has run since the third, south the people who mind it.
    for deg in (258, 270, 282):
        x, z = spot(28.6, deg)
        for a in range(-1, 2):
            for y in range(6, 9):
                for b in range(-1, 2):
                    if math.hypot(y - 7, b) < 1.5:
                        k.set(x + a, y, z + b, COPPER if a == 0 else 'smooth_stone')
        k.set(x, 7, z + 1, ORANGE).set(x + 2, 6, z, 'polished_deepslate')
    for deg in range(254, 288, 2):
        x, z = spot(29, deg)
        k.soft(x, 9, z, 'waxed_exposed_copper')
    x, z = spot(27, 300)
    k.loot(*(x - 1, 6, z), 'west', 'lastreading_siren_post', 'barrel')
    k.set(spot(27.4, 241)[0], 6, spot(27.4, 241)[1], 'lantern')
    for i, deg in enumerate((62, 69, 76)):
        x, z = spot(28.4, deg)
        k.bed(x, 6, z, 'west', 'gray')
    for deg in range(82, 110, 3):
        x, z = spot(25.6, deg)
        k.set(x, 6, z, 'polished_deepslate_stairs[facing=south]' if deg % 2 else 'smooth_stone')
        if deg % 9 == 1:
            k.set(x, 7, z, 'lever[face=floor,facing=north]')
    x, z = spot(28.4, 98)
    k.fill(x - 2, 6, z, x + 1, 6, z, 'dark_oak_slab[type=top]').set(x - 2, 6, z, 'dark_oak_planks').set(x + 1, 6, z, 'dark_oak_planks')
    k.set(x, 7, z, 'red_candle[candles=4,lit=true]').set(x - 1, 7, z, 'flower_pot').set(x + 1, 7, z, 'lantern')
    x, z = spot(28.2, 112)
    k.stove(x, 6, z, 'north', 0).set(x - 1, 6, z, 'barrel[facing=up]').set(x - 1, 7, z, 'honeycomb_block')
    k.note(*(spot(28.4, 88)[0], 6, spot(28.4, 88)[1]), 'Siren Test Sheet',
           'Siren tests at midday. This is not a test. It has been going since the third and we have run out of middays.',
           'The plans say the outside is down. We have checked the plans against the ground and both of them are right. Please do not read the fence the other way.', facing='north')
    k.note(*(spot(28.3, 119)[0], 6, spot(28.3, 119)[1]), 'Wax',
           'We pour it in our ears at breakfast and take it out on Sundays. On Sundays it is still going.', facing='north')

    # The fence. Every arm of it leans in over the shaft.
    for q in range(24):
        deg = q * 15 + 7.5
        x, z = spot(24.2, deg)
        if abs(z - C) < 5 or abs(x - tx) < 4 and z > C:
            continue
        leaning(k, x, 11, z, C - x, C - z, 4, 3, 3)
    for deg in (28, 62, 118, 152, 208, 242, 298, 332):
        x, z = spot(20.6, deg)
        k.fill(x, 6, z, x, 7, z, 'gray_concrete').set(x, 8, z, 'lantern')
    for i, (r, deg, w, h) in enumerate(((20.8, 40, 3.4, 2), (21, 140, 3.6, 2), (20.8, 222, 3.4, 2), (21, 318, 3.6, 2), (15.4, 60, 3, 1), (15.4, 200, 3, 1), (15, 330, 3.2, 1))):
        x, z = spot(r, deg)
        drift(k, x, z, w, h, 'cc:ash_drift', i, y=6 if r > 18 else 1)
    # The drain on the north side. Water would have been a kindness.
    k.fill(C - 2, 0, 0, C + 2, 5, C - 17, CORE).fill(C - 1, 0, 0, C + 1, 0, C - 15, DARK).air(C - 1, 1, 0, C + 1, 3, C - 15)
    for z in range(3, 26, 6):
        k.fill(C - 2, 1, z, C - 2, 3, z, 'waxed_exposed_copper').fill(C + 2, 1, z, C + 2, 3, z, 'waxed_exposed_copper').set(C, 4, z, BULB)
    finish(k)


# 3. The Gauge House

BRASS = {'waxed_cut_copper': 6, 'waxed_exposed_cut_copper': 2, 'waxed_copper_block': 1}
LINING = {'light_gray_concrete': 7, 'light_gray_terracotta': 1}


def gauge_house(c):
    """A pressure gauge on its pipe, as high as a tower, with the people who read it living in the case."""
    k = Potter(c.build('lastreading_gauge_house', (78, 72, 44), 'the instrument house, where one dial was read every hour on the hour by people who could not make it move. '
                       'They cleaned the glass, then they took it out. Then eight of them pulled the needle back with a capstan and the house leaned over instead'), grain=(2.8, 2.0))
    CX, CY, SX, SZ, TILT = 50, 40, 55, 19, 8

    def polar(x, y):
        return math.hypot(x - CX, y - CY), math.degrees(math.atan2(y - CY, x - CX)) % 360

    def at(value, r):
        a = math.radians(225 + TILT - 27 * value)
        return CX + r * math.cos(a), CY + r * math.sin(a)

    def half(y, r=20.6):
        return int(math.sqrt(max(0, r * r - (y - CY) ** 2)))

    # The ground it stands on, and the pipe it was screwed to.
    k.ground({'cc:ash_drift': 7, 'light_gray_concrete': 2, 'cc:poured_grey': 2}, lambda x, z: min(math.hypot((x - 54) / 23, (z - 21) / 20), math.hypot((x - 11) / 11, (z - 19) / 11), max(abs(x - 34) / 16, abs(z - 20) / 5)), 5)
    k.disc(SX, 0, SZ, 13.4, DARK).disc(SX, 0, SZ, 11, POUR)
    for q in range(12):
        a = math.radians(q * 30 + 15)
        k.set(SX + 12.3 * math.cos(a), 1, SZ + 12.3 * math.sin(a), 'polished_deepslate').set(SX + 12.3 * math.cos(a), 0, SZ + 12.3 * math.sin(a), COPPER)

    # The nut: six sides, two storeys and the front door.
    def nut(x, z, grow=0.0):
        dx, dz = abs(x - SX), abs(z - SZ)
        return max(dz, dx * 0.866 + dz * 0.5) <= 9.5 + grow
    for y in range(1, 14):
        cut = -1.4 if y in (1, 13) else -0.5 if y in (2, 12) else 0
        for x in range(SX - 12, SX + 13):
            for z in range(SZ - 11, SZ + 12):
                if nut(x, z, cut):
                    skin = not nut(x, z, cut - 1.2)
                    k.set(x, y, z, 'air') if not skin and 1 <= y <= 12 else k.set(x, y, z, BRASS if skin or y == 13 else DARK)
    for x in range(SX - 12, SX + 13):
        for z in range(SZ - 11, SZ + 12):
            if nut(x, z, -1.2):
                k.set(x, 0, z, DEAL).set(x, 7, z, DEAL if x % 4 else 'stripped_dark_oak_log[axis=z]').set(x, 13, z, DARK if x % 4 else 'smooth_stone')
    for side in (-1, 1):
        for x in range(SX - 11, SX + 12):
            for z in range(SZ - 10, SZ + 11):
                if nut(x, z) and not nut(x, z, -1.2) and (x - SX) * side > 4 and abs(z - SZ) in (3, 4, 5):
                    k.fill(x, 3, z, x, 5, z, 'light_blue_stained_glass').fill(x, 9, z, x, 11, z, 'light_blue_stained_glass')
    for x in (SX - 4, SX + 4):
        k.fill(x, 9, SZ + 9, x + 1, 11, SZ + 9, 'light_blue_stained_glass').fill(x, 9, SZ - 9, x + 1, 11, SZ - 9, 'light_blue_stained_glass')
    k.air(SX - 1, 1, SZ + 8, SX + 1, 4, SZ + 11).fill(SX - 2, 1, SZ + 10, SX - 2, 5, SZ + 10, DARK).fill(SX + 2, 1, SZ + 10, SX + 2, 5, SZ + 10, DARK).fill(SX - 2, 5, SZ + 10, SX + 2, 5, SZ + 10, DARK)
    k.set(SX, 5, SZ + 10, RED).fill(SX - 2, 0, SZ + 10, SX + 2, 0, SZ + 14, PALE)

    # The neck. It was straight.
    for y in range(13, 24):
        cx = SX - (y - 13) * 0.45
        k.disc(cx, y, SZ, 6.6 if y % 2 else 5.9, BRASS if y % 2 else 'waxed_exposed_copper')
    # The case: a drum on its side, two plates and everything between them.
    for x in range(CX - 24, CX + 25):
        for y in range(CY - 24, CY + 25):
            rr, th = polar(x, y)
            if rr <= 20.6:
                k.fill(x, y, 14, x, y, 23, CORE if y < 24 else 'air').set(x, y, 13, LINING).set(x, y, 24, LINING)
                k.set(x, y, 12, DARK if rr > 19 or 9.4 < rr < 10.8 else 'waxed_exposed_copper' if 14 < rr < 15.6 and spoke(rr, th, 12, 0.8) else PLATE)
                k.set(x, y, 25, 'white_concrete')
            elif rr <= 22.5:
                for z in range(12, 26):
                    k.set(x, y, z, 'polished_deepslate' if z in (12, 18, 19, 25) else DARK)
            if 19.8 < rr <= 23.4:
                k.fill(x, y, 26, x, y, 27, BRASS)
                if rr > 21:
                    k.set(x, y, 28, COPPER)

    # The face: a scale from nought to ten, red from eight on.
    for x in range(CX - 20, CX + 21):
        for y in range(CY - 20, CY + 21):
            rr, th = polar(x, y)
            if rr > 19.8:
                continue
            value = ((225 + TILT - th) % 360) / 27
            if value > 10.4:
                if 17.6 < rr <= 19.8:
                    k.set(x, y, 25, 'light_gray_concrete')
                continue
            near = abs(value - round(value)) * 27 * math.pi / 180 * rr
            small_ = abs(value * 5 - round(value * 5)) / 5 * 27 * math.pi / 180 * rr
            if rr > 15.6 and near < 0.85:
                k.set(x, y, 25, BLACK)
            elif value >= 8 and rr > 16.8:
                k.set(x, y, 25, 'red_concrete')
            elif rr > 18.0 and small_ < 0.5:
                k.set(x, y, 25, 'gray_concrete')
    for n in range(0, 11, 2):
        dots, wide = pixels(str(n))
        px, py = at(n, 12.6)
        for i, j in dots:
            k.set(round(px - wide / 2 + 0.5) + i, round(py) + 2 - j, 25, 'red_concrete' if n >= 8 else BLACK)
    dots, wide = pixels('X10')
    for i, j in dots:
        k.set(CX - wide // 2 + i + 2, CY - 12 - j, 25, 'gray_concrete')
    for n in range(11):
        px, py = at(n, 20.8)
        k.set(px, py, 27, BULB)

    # The needle. It lies level in the red and people walk on it.
    for x in range(CX - 6, CX + 18):
        up, down = (41, 39) if x < CX + 10 else (41, 40) if x < CX + 15 else (41, 41)
        k.fill(x, down, 27, x, up, 29, BLACK)
        k.set(x, up + 1, 29, 'iron_bars')
    k.fill(CX + 18, 41, 28, CX + 19, 41, 28, BLACK).set(CX + 17, 42, 29, RED)
    for x in range(CX - 4, CX + 5):
        for y in range(CY - 4, CY + 5):
            rr = polar(x, y)[0]
            if rr <= 3.6:
                k.set(x, y, 26, COPPER)
    k.disc(CX, 38, 28, 1.2, DARK)

    # Inside. The floors, the gallery in front and the stairs.
    for y, block in ((24, DEAL), (32, DEAL), (50, DEAL)):
        for x in range(CX - half(y), CX + half(y) + 1):
            k.fill(x, y, 14, x, y, 23, block)
            if y > 24:
                k.fill(x, y - 1, 14, x, y - 1, 23, 'stripped_dark_oak_log[axis=z]') if x % 6 == 2 else None
    g = CX + half(41) - 1
    k.fill(43, 41, 20, g, 41, 23, DEAL).fill(66, 41, 14, g, 41, 23, DEAL).fill(62, 41, 14, g, 41, 16, DEAL)
    for x in range(43, 66):
        k.set(x, 42, 20, 'dark_oak_fence')
    k.fill(65, 42, 17, 65, 42, 20, 'dark_oak_fence').fill(62, 42, 17, 65, 42, 17, 'dark_oak_fence')
    k.spiral(SX, SZ, 1, 24, 'dark_oak_slab', 'dark_oak_log[axis=y]', 2, 0.5)
    k.flight(41, 25, 14, 'east', 8, 2, 'dark_oak_stairs', under=None)
    k.flight(34, 33, 22, 'east', 9, 2, 'dark_oak_stairs', under=None)
    k.flight(61, 42, 15, 'west', 9, 2, 'dark_oak_stairs', under=None)
    k.fill(43, 42, 20, 43, 42, 21, 'dark_oak_fence')
    k.air(53, 42, 23, 54, 44, 26)
    k.fill(52, 42, 23, 52, 45, 23, 'dark_oak_log[axis=y]').fill(55, 42, 23, 55, 45, 23, 'dark_oak_log[axis=y]').fill(52, 45, 23, 55, 45, 23, 'dark_oak_log[axis=x]')
    for x in range(40, 50):
        k.soft(x, 33, 16, 'dark_oak_fence')
    for x in range(52, 62):
        k.soft(x, 51, 16, 'dark_oak_fence')
    k.set(62, 51, 16, 'dark_oak_fence').set(62, 51, 15, 'dark_oak_fence').set(62, 51, 14, 'dark_oak_fence').set(50, 33, 16, 'dark_oak_fence')
    k.set(SX - 3, 25, SZ - 1, 'dark_oak_fence').set(SX - 3, 25, SZ - 2, 'dark_oak_fence')

    # The works: a tube that would like to be straight, a rod, a fan of teeth and the axle.
    for deg in range(-76, 205, 2):
        a = math.radians(deg)
        x, y = CX + 13.6 * math.cos(a), CY + 13.6 * math.sin(a)
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                p, q = round(x) + dx, round(y) + dy
                off = math.hypot(p - CX, q - CY) - 13.6
                for z in range(15, 20):
                    d = math.hypot(off, z - 17)
                    if abs(math.hypot(p - x, q - y)) < 2.4 and d <= 1.9 and k.get(p, q, z) not in ('dark_oak_stairs',):
                        k.set(p, q, z, 'waxed_exposed_copper' if deg % 24 < 3 else 'waxed_copper_block')
    ex, ey = CX + 13.6 * math.cos(math.radians(204)), CY + 13.6 * math.sin(math.radians(204))
    k.ball(ex, ey, 17, 2.2, DARK)
    k.line((ex + 1, ey, 17), (45, 35, 18), 'smooth_stone')
    for x in range(CX - 12, CX + 1):
        for y in range(CY - 10, CY + 4):
            u, v = x - (CX - 8), y - (CY - 6)
            d, th = math.hypot(u, v), math.degrees(math.atan2(v, u))
            if d < 1.6 or -8 <= th <= 82 and d <= 8.4 and (d > 6.4 or abs(th - 37) < 7 or abs(th - 2) < 8 or abs(th - 72) < 8):
                k.set(x, y, 19, BRASS if d > 1.6 else DARK)
            if -8 <= th <= 82 and 8.4 < d <= 9.4 and int(th // 7) % 2:
                k.set(x, y, 19, 'waxed_copper_block')
    for z in range(13, 27):
        k.set(CX, CY, z, 'smooth_stone')
    for u, v in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        k.set(CX + u, CY + v, 19, 'waxed_copper_block' if u * v == 0 else 'waxed_exposed_copper')
    k.fill(CX - 1, 33, 14, CX - 1, 39, 14, DARK).fill(CX - 8, 33, 19, CX - 8, 33, 19, DARK)

    # The red line. It left the paper on the ground floor of the case and has gone on up the wall of every floor since.
    trail = [(38, 27), (41, 28), (43, 27), (46, 28), (48, 27), (50, 28), (52, 29), (54, 31), (56, 33), (59, 35), (57, 38), (60, 41), (56, 43), (57, 46), (51, 48), (52, 51), (48, 53), (49, 56), (47, 58), (49, 61)]
    for x in range(CX - 12, CX + 13):
        if half(29) >= abs(x - CX) and x < 55:
            k.fill(x, 26, 13, x, 29, 13, 'white_concrete')
    for (x0, y0), (x1, y1) in zip(trail, trail[1:]):
        k.line((x0, y0, 13), (x1, y1, 13), 'red_concrete')
        if x0 != x1:
            for i in range(1, abs(x1 - x0)):
                t = i / abs(x1 - x0)
                k.set(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 13, 'red_concrete')

    # What is on the floors. The recorder with its roll, the works, the bunks.
    for y in range(24, 31):
        for z in range(16, 23):
            d = math.hypot(y - 27, z - 19)
            if d <= 2.4:
                k.fill(40, y, z, 45, y, z, 'white_wool' if d > 1.4 else 'stripped_birch_log[axis=x]')
            if d <= 2.9 and y > 24:
                k.set(39, y, z, DARK).set(46, y, z, DARK)
    k.fill(39, 25, 18, 39, 25, 20, DARK).fill(46, 25, 18, 46, 25, 20, DARK).fill(42, 30, 19, 42, 31, 19, 'iron_bars').set(42, 29, 19, 'red_concrete')
    k.fill(40, 25, 22, 44, 25, 22, 'white_carpet').set(47, 25, 23, 'barrel[facing=up]').set(48, 25, 23, 'barrel[facing=north]').set(47, 26, 23, 'lantern')
    k.fill(49, 25, 23, 52, 25, 23, 'dark_oak_slab[type=top]').set(50, 26, 23, 'red_candle[candles=2,lit=true]').set(52, 26, 23, 'potted_dead_bush')
    k.loot(59, 25, 22, 'west', 'lastreading_gauge_house', 'barrel')
    k.note(51, 25, 20, 'Chart',
           'The pen went off the paper on the fourth. We moved the paper. It went off the table on the ninth and has been going up the wall since.',
           'We follow it with a pencil so that the record is complete. It is on the top floor now.', facing='south')
    for x, z in ((60, 21), (60, 22), (61, 22)):
        k.set(x, 33, z, 'barrel[facing=up]')
    k.fill(56, 33, 23, 62, 33, 23, 'smooth_stone').set(57, 34, 23, 'lantern').set(61, 34, 23, 'anvil[facing=east]').set(59, 34, 23, 'waxed_copper_bulb[lit=true]')
    k.note(47, 33, 21, 'Instrument Sheet',
           'Needle at the red. Needle has been at the red since the first week. We reported it. We were told to report it again.',
           'We cleaned the glass and the needle did not move. We cleaned the glass again. We have begun to think it is not the glass.',
           'We took the glass out. It is behind the house. It was not the glass.', facing='south')
    k.stand(56, 33, 21, 0, 'sealsuit')
    for i, x in enumerate((35, 37, 39)):
        k.bed(x, 51, 22, 'south', ('gray', 'orange', 'light_gray')[i])
        k.set(x + 1, 51, 23, 'barrel[facing=up]') if i < 2 else None
    k.set(36, 52, 23, 'lantern').fill(61, 51, 22, 65, 51, 22, 'bookshelf').fill(61, 52, 22, 64, 52, 22, 'chiseled_bookshelf[facing=north,slot_1_occupied=true,slot_4_occupied=true]')
    k.table(53, 51, 20, 3, 2, 'dark_oak', ('lantern', 'flower_pot'))
    k.loot(35, 51, 15, 'east', 'lastreading_gauge_house')
    for x, y, z in ((38, 31, 21), (44, 31, 16), (50, 31, 22), (56, 31, 16), (62, 31, 21), (38, 49, 17), (44, 49, 15), (44, 49, 22), (50, 49, 17), (56, 49, 22), (62, 49, 15), (62, 49, 21), (66, 49, 18)):
        k.set(x, y, z, BULB)
    for x in range(46, 68, 5):
        k.set(x, 41, 22, BULB)
    for x, z in ((38, 20), (44, 21), (57, 21), (63, 19)):
        hung(k, x, 55, z, 'lantern[hanging=true]')

    # The nut. Below, twenty new dials that went to the red before the screws were in. Above, the eight who pushed.
    for x in range(SX - 5, SX + 6):
        k.fill(x, 1, SZ - 8, x, 5, SZ - 8, DARK)
    for i in range(5):
        for y in (2, 4):
            k.set(SX - 4 + 2 * i, y, SZ - 8, 'target' if (i, y) != (3, 4) else 'air')
    for x, z in ((SX - 5, SZ - 5), (SX + 5, SZ - 5), (SX - 5, SZ + 5), (SX + 5, SZ + 5)):
        k.set(x, 7, z, BULB).set(x, 13, z, BULB)
    k.table(SX - 8, 1, SZ - 1, 2, 3, 'dark_oak', ('target', 'lantern'))
    k.set(SX - 7, 1, SZ + 3, 'grindstone[face=floor,facing=east]').set(SX - 7, 1, SZ - 3, 'smithing_table')
    for x, y, z, b in ((8, 1, 1, 'barrel[facing=up]'), (8, 2, 1, 'barrel[facing=west]'), (8, 1, 0, 'barrel[facing=west]'), (7, 1, 2, 'barrel[facing=up]'), (8, 1, -2, 'spruce_planks'), (7, 1, -1, 'spruce_slab[type=bottom]')):
        k.set(SX + x, y, SZ + z, b)
    k.note(SX + 2, 1, SZ - 6, 'Stores, Dials',
           'Twenty new dials hung on the rack to rest. All twenty went to the red before the screws were in.', 'One is on loan to Bunker 4. They say it is worse company than the cook.', facing='south')
    for i in range(4):
        k.set(SX - 7, 8, SZ - 2 + i, 'spruce_stairs[facing=west]').set(SX + 7, 8, SZ - 2 + i, 'spruce_stairs[facing=east]')
    for z in (SZ - 1, SZ + 1):
        k.set(SX - 5, 8, z, 'spruce_slab[type=top]').set(SX + 5, 8, z, 'spruce_slab[type=top]')
        k.set(SX - 5, 9, z, 'candle[candles=%d,lit=true]' % (2 + (z > SZ))).set(SX + 5, 9, z, 'flower_pot')
    for x in range(SX - 3, SX + 4):
        k.set(x, 8, SZ - 8, 'dark_oak_planks').set(x, 9, SZ - 8, 'decorated_pot' if x % 3 == 0 else 'air')
    k.stove(SX + 4, 8, SZ - 7, 'south', 0).set(SX - 4, 8, SZ - 7, 'water_cauldron[level=3]')
    k.rug(SX - 3, SZ + 4, SX + 3, SZ + 6, 8, 'orange', 'gray')
    k.note(SX - 3, 8, SZ + 7, 'Hauling Song',
           'Pull for the tea and pull for the pay. Pull for the needle to go our way.', 'Eight of us sing it. The ninth voice comes out of the pipe and it knew the words before we did.', facing='north')

    # The top of the case. The line has come out here and somebody holds the pen.
    k.fill(CX - 5, 62, 13, CX + 5, 62, 27, DARK).fill(CX - 4, 62, 14, CX + 4, 62, 26, 'smooth_stone')
    for x in range(CX - 5, CX + 6):
        k.set(x, 63, 13, 'iron_bars')
        if abs(x - CX) > 1:
            k.set(x, 63, 27, 'iron_bars')
    for z in range(13, 28):
        k.set(CX - 5, 63, z, 'iron_bars').set(CX + 5, 63, z, 'iron_bars')
    k.ladder(CX + 2, 14, 51, 62, 'south', back='dark_oak_planks')
    k.fill(CX - 1, 62, 13, CX - 1, 66, 13, 'red_concrete').set(CX, 67, 13, 'red_concrete').set(CX, 68, 13, 'red_concrete')
    k.loot(CX - 3, 63, 24, 'north', 'lastreading_gauge_house').set(CX + 3, 63, 24, 'lantern')
    k.note(CX + 1, 63, 16, 'Last Point',
           'Ten past four. The line has left the building. We have put up a pole for it.', 'Somebody has to hold the pen. We are taking turns.', facing='south')

    # The chain. It goes from the tip of the needle over the top and down to eight people who pushed.
    def link(p, i):
        x, y, z = p
        if i % 4 < 2:
            k.set(x, y, z, 'polished_deepslate')
        else:
            k.set(x, y, z, 'polished_deepslate').set(x, y, z + (1 if z < 30 else 0), 'polished_deepslate')
    path = [(CX + 18, 42, 29), (CX + 18.6, 47, 29)] + [(CX + 24.3 * math.cos(math.radians(d)), CY + 24.3 * math.sin(math.radians(d)), 29 - (35 - d) * -0.012) for d in range(35, 160, 6)]
    path += [(27.6, 48.4, 28), (13, 4, 20)]
    count = 0
    for p, q in zip(path, path[1:]):
        n = max(1, int(math.dist(p, q) * 1.2))
        for i in range(n):
            link(tuple(p[j] + (q[j] - p[j]) * i / n for j in range(3)), count)
            count += 1
    HX, HZ = 10, 19
    k.disc(HX, 0, HZ, 8.2, {'gravel': 3, 'cc:ash_drift': 2, 'coarse_dirt': 1}).disc(HX, 0, HZ, 3.4, DARK)
    k.drum(HX, 1, 5, HZ, 2.2, 'stripped_dark_oak_log[axis=y]', 'stripped_dark_oak_log[axis=y]').disc(HX, 6, HZ, 2.8, DARK).disc(HX, 1, HZ, 2.8, DARK).disc(HX, 4, HZ, 2.9, 'polished_deepslate', 2.0)
    for q in range(8):
        a = math.radians(q * 45)
        k.line((HX + 2.4 * math.cos(a), 2, HZ + 2.4 * math.sin(a)), (HX + 7.4 * math.cos(a), 2, HZ + 7.4 * math.sin(a)), 'stripped_spruce_log[axis=%s]' % ('x' if q % 4 == 0 else 'z' if q % 4 == 2 else 'y'))
    k.set(HX, 7, HZ, 'lantern')
    k.note(HX + 9, 1, HZ + 3, 'Capstan',
           'Eight of us on the bars, two hours, with a song. We pulled the needle back toward nought.', 'The needle did not move. The house did.', facing='south')
    k.set(HX + 9, 1, HZ + 5, 'barrel[facing=up]')

    # The cradle they cleaned it from, at the short end of the needle.
    k.fill(CX - 15, 41, 27, CX - 7, 41, 29, 'spruce_planks').fill(CX - 15, 42, 29, CX - 7, 42, 29, 'spruce_fence').fill(CX - 15, 42, 27, CX - 15, 42, 28, 'spruce_fence')
    for x in (CX - 14, CX - 8):
        top = next(y for y in range(43, 66) if not k.empty(x, y, 28))
        k.fill(x, 42, 28, x, top - 1, 28, CHAIN)
    k.set(CX - 12, 42, 27, 'water_cauldron[level=2]').set(CX - 11, 42, 27, 'sponge').set(CX - 10, 42, 28, 'white_carpet')
    # The glass, behind the house. It was not the glass.
    for x in range(CX - 18, CX + 23):
        for y in range(0, 39):
            d = math.hypot(x - CX - 2, y - 19)
            if d <= 18.8:
                shine = abs((x - CX - 2) - (y - 19) * 0.8 + 5) < 1.3 and d < 15
                k.set(x, y, round(1 + y * 0.24), DARK if d > 17.8 else 'white_stained_glass' if shine else 'light_blue_stained_glass')
    for x in (CX - 9, CX + 13):
        k.fill(x, 1, 1, x, 2, 4, DARK).line((x, 30, 9), (x, 32, 12), DARK)
    for x, z, r, h in ((34, 5, 4.4, 3), (69, 6, 4.0, 2), (68, 30, 4.2, 2), (42, 31, 3.4, 2), (24, 24, 3.6, 2), (3, 12, 3.2, 2)):
        drift(k, x, z, r, h, 'cc:ash_drift', x)
    # Where the pipe was pulled out of the ground it steams.
    for x, z in ((66, 24), (68, 17), (65, 13)):
        k.set(x, 0, z, 'campfire[lit=true,signal_fire=true]').soft(x + 1, 0, z, SLAG).soft(x, 0, z + 1, SLAG)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k.set(x + a, 0, z + b, SLAG)
    finish(k)


# 4. Bunker 4

def sunk_bunker(c):
    """A bunker in which nothing may lie still: the beds go round all night because somebody walks in the great wheel outside."""
    k = Potter(c.build('lastreading_sunk_bunker', (76, 50, 66), 'a bunker that works against the needle: whoever stays in one place is read, so the nine beds stand on a turntable, supper is one lap of the '
                       'round corridor and a treadwheel beside the dome drives it all. The dog does Sundays'), grain=(3.2, 2.0))
    CX, CZ, G = 35, 30, 7

    def way(x, z):
        return math.hypot(x - CX, z - CZ), math.degrees(math.atan2(z - CZ, x - CX)) % 360

    def spot(r, deg):
        return round(CX + r * math.cos(math.radians(deg))), round(CZ + r * math.sin(math.radians(deg)))

    def outer(r, y):
        return (r / 22) ** 2 + ((y - 4) / 21) ** 2 <= 1

    def inner(r, y):
        return (r / 19.4) ** 2 + ((y - 4) / 18.4) ** 2 <= 1

    # The ash that has blown against it.
    for x in range(76):
        for z in range(66):
            r, th = way(x, z)
            t = math.radians(th)
            wide = 5.4 + 1.5 * math.sin(3 * t + 1) + 1.0 * math.sin(7 * t)
            if 20 < r < 22 + wide and not 60 < th < 118 and not (x < 14 and 14 < z < 52):
                h = G + round(4.2 * max(0.0, 1 - max(0, r - 21.5) / wide) ** 1.5)
                if h > G or r > 21:
                    k.fill(x, G - 1, z, x, h, z, ASH)

    # The dome, the wall it stands on and the slab between the two floors.
    for x in range(CX - 23, CX + 24):
        for z in range(CZ - 23, CZ + 24):
            r, th = way(x, z)
            if r > 22.2:
                continue
            k.set(x, 0, z, DARK if r > 12.6 else 'black_concrete' if r > 10.4 else POUR)
            if r > 18.5:
                k.fill(x, 1, z, x, G, z, CORE)
                if r < 19.6:
                    k.fill(x, 1, z, x, 2, z, 'cyan_terracotta').set(x, 3, z, 'orange_terracotta').fill(x, 4, z, x, 6, z, PALE)
            elif r > 11.2:
                k.set(x, G, z, {'light_gray_concrete': 5, 'cc:poured_grey': 2} if r < 17.6 else POUR)
            top = 0
            for y in range(G + 1, 27):
                if outer(r, y):
                    top = y
                    if inner(r, y):
                        k.air(x, y, z, x, y, z)
                    else:
                        band = y in (12, 18)
                        k.set(x, y, z, PALE if inner(r - 1.0, y - (1 if r < 12 else 0)) or band else {'cc:poured_grey': 6, 'light_gray_concrete': 2, 'polished_andesite': 1})
            if top > 16 and r > 6 and math.sin(x * 0.55 + 1) + math.sin(z * 0.5 + x * 0.2) > 0.1:
                k.set(x, top, z, 'cc:ash_drift')
    for y in range(G + 1, 23):
        for x in range(CX - 20, CX + 21):
            for z in range(CZ - 20, CZ + 21):
                r, th = way(x, z)
                if inner(r, y) and not inner(r + 0.9, y) and spoke(r, th, 12, 0.7):
                    k.set(x, y, z, DARK)

    # A number that can be read from the last trench.
    for u in range(-4, 6):
        for v in range(0, 10):
            if u in (2, 3) or v in (3, 4) or u in (-4, -3) and v >= 3:
                x, y = CX + u, 9 + v
                z = next((q for q in range(CZ + 23, CZ, -1) if not k.empty(x, y, q)), None)
                if z and (u * 7 + v * 5) % 17:
                    k.set(x, y, z, 'white_concrete')
    # Slits in the dome, level with the ground outside.
    for q in range(8):
        deg = q * 45 + 22.5
        for x in range(CX - 23, CX + 24):
            for z in range(CZ - 23, CZ + 24):
                r, th = way(x, z)
                off = abs((th - deg + 180) % 360 - 180) * math.pi / 180 * r
                if off < 2.4 and outer(r, 11) and not inner(r, 11):
                    k.set(x, 11, z, DARK)
                    if off < 1.5:
                        k.set(x, 10, z, 'air' if r < 20 else 'iron_bars')
                    if r > 19.5:
                        k.set(x, 9, z, DARK)
                if off < 2.7 and not outer(r, 12) and r < 22.6 and q not in (1, 2):
                    k.set(x, 12, z, POUR)
                    if off > 1.7:
                        k.fill(x, 9, z, x, 11, z, POUR)

    # The wheel pit in the west: a slot in the ground with a lip.
    k.fill(0, 0, 13, 11, 0, 53, DARK)
    for z in range(13, 54):
        for x in (0, 11):
            k.fill(x, 1, z, x, G, z, CORE).set(x, G + 1, z, stripe(z, 2))
    for x in range(0, 12):
        for z in (13, 53):
            k.fill(x, 1, z, x, G, z, CORE).set(x, G + 1, z, stripe(x, 2))
    k.air(1, 1, 14, 10, G + 1, 52)
    AY, AZ = 10, CZ
    for y in range(1, 21):
        for z in range(AZ - 11, AZ + 12):
            d, th = math.hypot(z - AZ, y - AY), math.degrees(math.atan2(y - AY, z - AZ)) % 360
            if 8.0 < d <= 9.3:
                k.fill(2, y, z, 6, y, z, 'stripped_spruce_log[axis=x]' if int(th / 7.5) % 2 else 'spruce_planks')
            if 7.3 < d <= 9.7 and not (y < 3 and d < 8):
                k.set(2, y, z, 'dark_oak_planks').set(6, y, z, 'dark_oak_planks')
            if d <= 2.2:
                k.set(2, y, z, DARK).set(6, y, z, DARK)
    for q in range(8):
        a = math.radians(q * 45 + 22.5)
        for x in (2, 6):
            k.line((x, AY + 1.5 * math.sin(a), AZ + 1.5 * math.cos(a)), (x, AY + 7.6 * math.sin(a), AZ + 7.6 * math.cos(a)), 'dark_oak_planks')
            for i in (5.0,):
                k.line((x, AY + i * math.sin(a), AZ + i * math.cos(a)), (x, AY + i * math.sin(a + 0.785), AZ + i * math.cos(a + 0.785)), 'stripped_dark_oak_log[axis=y]')
    for x in range(1, 16):
        for y in range(AY - 1, AY + 2):
            for z in range(AZ - 1, AZ + 2):
                if math.hypot(y - AY, z - AZ) < 1.2:
                    k.set(x, y, z, DARK if x in (1, 8, 12) else 'stripped_dark_oak_log[axis=x]')
    for x in (0, 11):
        k.fill(x, G + 1, AZ - 1, x, AY, AZ + 1, CORE).set(x, AY + 1, AZ, 'polished_deepslate').fill(x, G + 1, AZ - 2, x, G + 1, AZ + 2, CORE)
    k.fill(12, 1, AZ - 3, 16, 5, AZ + 3, CORE).fill(12, 6, AZ - 3, 13, G + 1, AZ + 3, ASH).fill(11, 0, AZ - 1, 17, 0, AZ + 1, DARK).air(11, 1, AZ - 1, 17, 3, AZ + 1)
    k.set(14, 4, AZ, BULB)
    # The dog's own wheel, on the same chain, and where she lives.
    for y in range(1, 9):
        for z in range(41, 49):
            d = math.hypot(z - 45, y - 4)
            if 2.2 < d <= 3.4:
                k.fill(3, y, z, 5, y, z, 'dark_oak_planks' if d > 3 else 'spruce_planks')
            elif d < 0.8:
                k.fill(2, y, z, 6, y, z, 'polished_deepslate')
    k.fill(1, 1, 45, 1, 4, 45, 'dark_oak_log[axis=y]').set(2, 4, 45, 'stripped_dark_oak_log[axis=x]').fill(7, 1, 45, 7, 4, 45, 'dark_oak_log[axis=y]')
    k.fill(1, 1, 49, 3, 2, 51, 'spruce_planks').air(2, 1, 49, 2, 1, 50).fill(1, 3, 49, 3, 3, 51, 'orange_wool').set(2, 2, 49, 'dark_oak_planks')
    k.set(5, 1, 51, 'cauldron').set(6, 1, 51, 'bone_block[axis=x]').set(9, 1, 51, 'barrel[facing=up]').set(9, 2, 51, 'lantern')
    k.note(9, 1, 40, 'Wheel Rota',
           'Eight sleep and one walks. An hour each and the beds go round twice in it. Nobody lies in one place long enough to be read.',
           'The dog does Sundays. She is the only one of us who has never been late.', facing='west')
    # The drain, north of the pit.
    k.fill(2, 0, 0, 8, 5, 12, CORE).fill(2, 6, 0, 8, 7, 12, ASH).air(4, 1, 0, 6, 3, 13).fill(4, 0, 0, 6, 0, 13, DARK).set(5, 4, 7, BULB)
    for z in (3, 9):
        k.fill(3, 1, z, 3, 3, z, 'waxed_exposed_copper').fill(7, 1, z, 7, 3, z, 'waxed_exposed_copper')

    # The turntable: nine beds with their heads out, and the shaft that turns them.
    for x in range(CX - 10, CX + 11):
        for z in range(CZ - 10, CZ + 11):
            r, th = way(x, z)
            if r <= 9.8:
                k.set(x, 1, z, stripe(th, 10) if r > 8.8 else 'spruce_planks' if spoke(r, th - 20, 9, 0.6) else 'stripped_spruce_wood[axis=y]')
    for y in range(2, 16):
        for x in range(CX - 1, CX + 2):
            for z in range(CZ - 1, CZ + 2):
                k.set(x, y, z, DARK if y in (2, 7, 12, 15) else 'stripped_spruce_log[axis=y]')
    for i in range(9):
        deg = i * 40 + 90
        x, z = spot(5.4, deg)
        to = 'east' if abs((deg + 180) % 360 - 180) <= 45 else 'south' if 45 < deg % 360 < 135 else 'west' if 135 <= deg % 360 <= 225 else 'north'
        if i != 4:
            k.bed(x, 2, z, to, ('gray', 'light_gray', 'orange', 'gray', 'brown', 'light_gray', 'gray', 'orange', 'light_gray')[i])
        else:
            k.bed(x, 2, z, to, 'white')
        a, b = spot(7.2, deg + 20)
        k.soft(a, 2, b, 'barrel[facing=up]')
        if i % 2:
            k.soft(a, 3, b, 'lantern')
    k.set(*(spot(3.4, 70)[0], 2, spot(3.4, 70)[1]), 'brown_carpet')
    # Eight piers between the beds and the track.
    for q in range(8):
        for x in range(CX - 13, CX + 14):
            for z in range(CZ - 13, CZ + 14):
                r, th = way(x, z)
                off = abs((th - q * 45 - 22.5 + 180) % 360 - 180) * math.pi / 180 * r
                if 11.0 <= r <= 12.8 and off < 1.6:
                    k.fill(x, 1, z, x, G - 1, z, 'cyan_terracotta').set(x, 3, z, 'orange_terracotta').fill(x, 4, z, x, G - 1, z, PALE)
                    if off < 0.9:
                        k.set(x, 5, z, BULB)
                elif 11.0 <= r <= 12.8 and off < 2.6:
                    k.set(x, G - 1, z, CORE)

    # The track: two lanes, a line to start from and arrows. Supper stands along the outer wall.
    for x in range(CX - 19, CX + 20):
        for z in range(CZ - 19, CZ + 20):
            r, th = way(x, z)
            if 12.8 < r <= 18.5:
                lane = abs(r - 15.2)
                if lane < 0.5 and int(th / 6) % 3:
                    k.set(x, 0, z, 'white_concrete')
                if abs(z - CZ) > 10 and x in (CX - 5, CX - 6) and z > CZ:
                    k.set(x, 0, z, 'white_concrete' if (x + z) % 2 else BLACK)
                for a in (20, 140, 260, 320):
                    if 13.4 < r < 14.9 and 0 <= (th - a) % 360 < 9:
                        k.set(x, 0, z, YELLOW)
    for q in range(12):
        x, z = spot(15.2, q * 30 + 15)
        k.set(x, G, z, BULB)

    def counter(a0, a1, things, top='smooth_stone_slab[type=top]'):
        n = int(math.radians(a1 - a0) * 17.8 / 1.0)
        last = None
        for i in range(n + 1):
            p = spot(17.8, a0 + (a1 - a0) * i / n)
            if p == last:
                continue
            last = p
            k.set(p[0], 1, p[1], 'polished_deepslate' if i % 4 == 0 else top)
            if i % 4:
                k.set(p[0], 1, p[1], top)
            thing = things[i % len(things)]
            if thing:
                k.set(p[0], 2, p[1], thing)
    counter(38, 66, ('smoker[facing=north,lit=true]', None, 'white_candle[candles=1,lit=true]', None, 'decorated_pot', None))
    counter(118, 160, ('white_candle[candles=3,lit=true]', None, 'flower_pot', None, 'cake', None, None, 'red_candle[candles=2,lit=true]', None))
    counter(286, 338, ('flower_pot', None, None, 'potted_dead_bush', None, 'white_candle[candles=2,lit=true]', None))
    # The fan in the north east. Bread hangs there because it is the only dry place.
    fx, fz = spot(19.5, 310)
    turned(k, fx, fz, 310, 3.6, range(1, 7), lambda u, y, w: None if math.hypot(u, y - 3.6) > 3.1 else BLACK if w > 0.6 else DARK if math.hypot(u, y - 3.6) > 2.4 else 'polished_deepslate' if math.hypot(u, y - 3.6) < 0.8
           else 'smooth_stone' if int((math.degrees(math.atan2(y - 3.6, u)) % 360) / 45) % 2 else 'air', 1.4)
    # Up to the gallery along the north wall.
    k.flight(CX - 3, 1, CZ - 17, 'east', 7, 2, 'stone_brick_stairs', under=CORE, rail=None)
    k.rail([(CX - 4, CZ - 18), (CX - 4, CZ - 15), (CX + 3, CZ - 15)], G + 1, 'iron_bars')
    for i, x in enumerate(range(CX - 9, CX - 4)):
        k.set(x, 1, CZ - 16 + (i < 2), ('barrel[facing=up]', 'barrel[facing=south]')[i % 2])
        if i in (1, 3, 4):
            k.set(x, 2, CZ - 16 + (i < 2), 'barrel[facing=south]')
    k.loot(CX - 10, 1, CZ - 14, 'south', 'lastreading_sunk_bunker', 'barrel')
    k.note(CX - 8, 1, CZ + 12, 'Supper',
           'Supper is one lap. Soup at the door, bread at the fan, peaches at the stairs. If you are still hungry go round again.', 'If you meet somebody you want to talk to, both of you walk.', facing='north')

    # The gallery: what kept them busy.
    for x in range(CX - 12, CX + 13):
        for z in range(CZ - 12, CZ + 13):
            r, th = way(x, z)
            if 11.2 < r <= 12.1:
                k.set(x, G + 1, z, 'iron_bars')
            if 11.2 < r <= 12.3:
                k.set(x, G, z, stripe(th, 6))
    k.console(*(spot(16.4, 205)[0], G + 1, spot(16.4, 205)[1] - 2), 'east', 4)
    x, z = spot(16.2, 40)
    k.fill(x - 1, G + 1, z, x + 1, G + 1, z, 'dark_oak_slab[type=top]').set(x - 2, G + 1, z, 'dark_oak_planks').set(x + 2, G + 1, z, 'dark_oak_planks').set(x - 1, G + 2, z, 'lantern').set(x + 1, G + 2, z, 'brown_carpet')
    k.set(x - 3, G + 1, z, 'grindstone[face=floor,facing=north]').set(x + 2, G + 1, z - 2, 'brown_wool').set(x + 3, G + 1, z - 2, 'brown_wool').set(x + 3, G + 2, z - 2, 'brown_carpet')
    k.note(x, G + 1, z - 3, 'Soles',
           'Three pairs of boots a month for each of us and four small ones for the dog. We asked the depot for leather.', 'The depot sent slippers.', facing='north')
    for deg in (322, 334):
        x, z = spot(16, deg)
        k.fill(x, G + 1, z, x, G + 3, z, COPPER).set(x, G + 4, z, 'waxed_exposed_copper').set(x + 1, G + 1, z, COPPER)
    for deg in (0, 60, 120, 150, 215, 300):
        x, z = spot(17, deg)
        top = next((y for y in range(G + 3, 24) if not k.empty(x, y, z)), None)
        if top:
            k.set(x, top, z, BULB)

    # The great cog under the dome, the small one that drives it and the bearing over both.
    for x in range(CX - 10, CX + 11):
        for z in range(CZ - 10, CZ + 11):
            r, th = way(x, z)
            if 6.2 < r <= 8.0 or 1.4 < r <= 6.4 and spoke(r, th - 22.5, 8, 0.8) or 8.0 < r <= 9.0 and int(th / 10) % 2:
                k.set(x, 13, z, 'spruce_planks' if r > 8 else 'stripped_spruce_wood[axis=y]' if r > 6.2 else 'spruce_planks')
            if 6.6 < r <= 7.6:
                k.set(x, 14, z, DARK)
            if r <= 4.3:
                k.set(x, 16, z, 'smooth_stone' if r < 3.4 else DARK)
                if r > 3.4 and not (abs(x - CX) <= 1 and z > CZ):
                    k.set(x, 17, z, 'iron_bars')
    for x in range(12, CX - 7):
        k.set(x, AY, AZ, 'stripped_dark_oak_log[axis=x]')
    for y in range(6, 15):
        for z in range(AZ - 4, AZ + 5):
            d, th = math.hypot(z - AZ, y - AY), math.degrees(math.atan2(y - AY, z - AZ)) % 360
            if d <= 2.5 or d <= 3.5 and int(th / 22.5) % 2:
                k.set(CX - 8, y, z, 'spruce_planks' if d > 1 else DARK)
    k.fill(CX - 9, AY, AZ, CX - 9, AY, AZ, 'polished_deepslate')
    for dx, dz in ((3, 3), (-3, 3), (3, -3), (-3, -3)):
        for y in range(17, 24):
            k.soft(CX + dx, y, CZ + dz, DARK)
    k.flight(CX, G + 1, CZ + 17, 'north', 9, 2, 'stone_brick_stairs', under=None)
    for i in range(9):
        k.soft(CX - 1, G + 2 + i, CZ + 17 - i, 'iron_bars').soft(CX + 2, G + 2 + i, CZ + 17 - i, 'iron_bars')
    for z in range(CZ + 4, CZ + 9):
        k.fill(CX, 16, z, CX + 1, 16, z, 'smooth_stone').soft(CX - 1, 16, z, DARK).soft(CX + 2, 16, z, DARK).soft(CX - 1, 17, z, 'iron_bars').soft(CX + 2, 17, z, 'iron_bars')
    for x, z in ((CX - 3, CZ), (CX + 3, CZ)):
        k.set(x, 17, z, 'lantern')

    k.fill(CX - 1, G - 1, 0, CX + 1, G, 1, PALE)
    for i in range(16):
        for x in range(CX - 2, CX + 3):
            for y in range(G - 1, G + 2 + i if abs(x - CX) == 2 else G + 1 + i):
                if not inner(way(x, 2 + i)[0], y) or way(x, 2 + i)[0] > 19:
                    k.set(x, y, 2 + i, DARK if abs(x - CX) == 2 else CORE)
            if abs(x - CX) < 2:
                k.set(x, G + 1 + i, 2 + i, 'stone_brick_stairs[facing=south]').air(x, G + 2 + i, 2 + i, x, G + 5 + i, 2 + i)
        for x in (CX - 2, CX + 2):
            if i % 4 == 0:
                k.set(x, G + 2 + i, 2 + i, 'polished_deepslate').set(x, G + 3 + i, 2 + i, 'lantern')
    k.air(CX - 1, 24, 18, CX + 1, 27, 23)
    k.fill(CX - 1, 23, 18, CX + 1, 23, 23, PALE)

    # The turret, with a tube that was bent.
    for y in range(20, 30):
        k.disc(CX, y, CZ, 6.2, DARK if y < 23 else STEEL if y in (26, 27, 28) else POUR, 4.8)
    k.disc(CX, 23, CZ, 4.8, 'smooth_stone')
    for x in range(CX - 5, CX + 6):
        for z in range(CZ - 5, CZ + 6):
            if way(x, z)[0] <= 4.8:
                k.air(x, 24, z, x, 28, z)
    for x in range(CX - 7, CX + 8):
        for z in range(CZ - 7, CZ + 8):
            r, th = way(x, z)
            if 4.8 < r <= 6.2 and (th % 45) > 9:
                k.set(x, 25, z, 'light_blue_stained_glass' if r < 5.6 else 'air')
            if r <= 7.0:
                k.set(x, 29, z, stripe(th, 9) if r > 6 else DARK)
            if r <= 5.4:
                k.set(x, 30, z, 'smooth_stone')
            if r <= 3.4:
                k.set(x, 31, z, DARK)
    k.ladder(CX, CZ - 1, 17, 23, 'north', back='polished_deepslate')
    k.air(CX, 24, CZ - 1, CX, 25, CZ - 1)
    HX, HZ = CX + 24, CZ - 21
    neck = smooth([(CX, 29, CZ), (CX, 38, CZ), (CX + 4, 45, CZ - 4), (CX + 13, 46, CZ - 12), (CX + 21, 41, CZ - 19), (HX, 33, HZ), (HX, 19, HZ)], 6)
    pipe(k, neck, 1.5, DARK, COPPER, 6)
    for y, r in ((19, 2.4), (18, 2.9), (17, 3.3), (16, 3.3)):
        k.disc(HX, y, HZ, r, COPPER if y > 16 else 'polished_deepslate')
    k.disc(HX, 16, HZ, 2.2, 'light_blue_stained_glass').disc(HX, 17, HZ, 1.4, 'sea_lantern')
    k.line((CX + 11, 18, CZ - 11), (CX + 12, 45, CZ - 12), DARK, 0).line((CX + 13, 17, CZ - 8), (CX + 12, 34, CZ - 12), DARK).line((CX + 8, 17, CZ - 13), (CX + 12, 34, CZ - 12), DARK)
    k.fill(CX, 24, CZ, CX, 28, CZ, 'polished_deepslate').set(CX, 25, CZ, 'tinted_glass').set(CX + 1, 25, CZ, 'lever[face=wall,facing=east]').set(CX - 1, 25, CZ, 'lever[face=wall,facing=west]')
    # What it looks at: a hole in the ash, and at the bottom of it a chair.
    for x in range(HX - 7, HX + 8):
        for z in range(HZ - 7, HZ + 8):
            d, th = math.hypot(x - HX, z - HZ), math.degrees(math.atan2(z - HZ, x - HX)) % 360
            if d <= 4.2:
                k.set(x, 0, z, 'black_concrete' if d > 1.6 else SLAG).air(x, 1, z, x, 12, z)
            elif d <= 5.7:
                k.fill(x, 0, z, x, G, z, DARK).set(x, G + 1, z, stripe(th, 15)).air(x, G + 2, z, x, G + 5, z)
    k.chair(HX, 1, HZ, 'north', 'dark_oak_stairs').set(HX - 2, 1, HZ + 2, 'black_candle[candles=1,lit=false]')
    k.fill(HX - 1, 0, HZ + 5, HX + 1, 4, CZ - 8, CORE).fill(HX - 1, 5, HZ + 5, HX + 1, G, CZ - 8, ASH).air(HX, 1, HZ + 3, HX, 2, CZ - 6).fill(HX, 0, HZ + 4, HX, 0, CZ - 6, 'coarse_dirt')
    for dx, dz in ((3, 3), (-3, -3)):
        k.set(CX + dx, 28, CZ + dz, BULB)
    k.loot(CX - 3, 24, CZ + 2, 'east', 'lastreading_sunk_bunker')
    k.note(CX + 3, 24, CZ - 1, 'The Tube',
           'It came with a tube that looks over the edge. We had it bent so that it looks under the edge. We take turns not to look.',
           'There is a chair at the bottom of the hole. We own one chair and it is in the end room. We have counted twice.', facing='west')

    # The end room. There is one chair in Bunker 4 and it is here.
    EX = CX + 22
    for x in range(CX + 19, EX + 17):
        for y in range(0, 14):
            for z in range(CZ - 9, CZ + 10):
                d = abs(z - CZ) if y <= 4 else math.hypot(z - CZ, y - 4)
                if d <= 7.8 and not (x < CX + 22 and way(x, z)[0] < 22 and y > G):
                    if x > CX + 21 or y <= G:
                        room = d <= 6.2 and EX + 1 <= x <= EX + 13
                        k.set(x, y, z, 'air' if room and y > 0 else DARK if y == 0 else CORE if d > 7.2 else 'cyan_terracotta' if y < 3 else 'orange_terracotta' if y == 3 else DARK if x % 4 == 2 else PALE)
    for x in range(CX + 22, EX + 17):
        for z in range(CZ - 11, CZ + 12):
            if k.empty(x, G, z) and k.empty(x, G - 1, z) and k.empty(x, 0, z):
                k.fill(x, G - 1, z, x, G + max(0, 11 - abs(z - CZ) - 0), z, ASH)
    for x in range(EX + 1, EX + 16, 4):
        for y in range(G + 1, 14):
            for z in range(CZ - 9, CZ + 10):
                if 7.0 < math.hypot(z - CZ, y - 4) <= 8.6 and x > CX + 22:
                    k.set(x, y, z, DARK)
    for y in range(1, 13):
        for z in range(CZ - 7, CZ + 8):
            d = math.hypot(z - CZ, y - 5.6)
            if d <= 6.4:
                k.set(EX + 16, y, z, COPPER if d > 5 else DARK).set(EX + 17, y, z, COPPER) if d <= 5 or y > G else None
            if y > G and d <= 3.2:
                k.set(EX + 18, y, z, 'waxed_exposed_copper')
    k.air(CX + 18, 1, CZ - 1, EX + 1, 4, CZ + 1).fill(CX + 18, 0, CZ - 1, EX + 1, 0, CZ + 1, DARK)
    k.set(CX + 21, 5, CZ, RED)
    WX = EX + 13
    for y in range(1, 11):
        for z in range(CZ - 5, CZ + 6):
            d, th = math.hypot(z - CZ, y - 5.6), math.degrees(math.atan2(y - 5.6, z - CZ)) % 360
            if d <= 4.9:
                k.set(WX, y, z, BLACK if d > 4.0 else 'red_concrete' if d > 2.6 and (th < 38 or th > 330) else 'white_concrete')
    k.line((WX, 5.6, CZ), (WX, 6.6, CZ + 3), BLACK).set(WX, 6, CZ, BLACK)
    for x in range(EX + 3, EX + 12):
        for z in range(CZ - 5, CZ + 6):
            d = math.hypot(x - EX - 7, z - CZ)
            if 2.6 < d <= 3.8:
                k.set(x, 0, z, 'smooth_stone')
    k.chair(EX + 7, 1, CZ, 'east', 'dark_oak_stairs').stand(EX + 8, 1, CZ, 270, 'sealsuit')
    k.fill(EX + 2, 1, CZ + 5, EX + 5, 1, CZ + 5, 'dark_oak_slab[type=top]').set(EX + 1, 1, CZ + 5, 'dark_oak_planks').set(EX + 6, 1, CZ + 5, 'dark_oak_planks').set(EX + 2, 2, CZ + 5, 'red_candle[candles=4,lit=true]').set(EX + 5, 2, CZ + 5, 'lantern')
    k.note(EX + 7, 1, CZ + 4, 'Night Log, Bunker 4',
           'Night 1. Doors shut. Lights on. Nine of us and the dog.\nNight 20. Still nine. We say it at supper so it stays true.',
           'Night 51. The dial in the end room climbs if you sit. So we do not sit. The cook has not sat since spring and has never been better company.\nNight 52. Somebody has to sit sometime.', facing='north')
    k.loot(EX + 4, 1, CZ - 5, 'south', 'lastreading_sunk_bunker').air(HX, 1, CZ - 9, HX, 2, CZ - 5).set(HX + 1, 1, CZ - 5, 'barrel[facing=up]').set(HX, 0, CZ - 7, 'coarse_dirt')
    for x in (EX + 3, EX + 7, EX + 11):
        k.set(x, 10, CZ, BULB)
    k.fill(EX + 6, 12, CZ, EX + 6, 15, CZ, 'waxed_exposed_copper').set(EX + 6, 16, CZ, DARK)

    # The trench down to the door, and the door on its rail.
    TX = CX + 32
    k.fill(CX - 8, 0, CZ + 16, CX + 12, G, CZ + 21, CORE)
    for x in range(CX - 18, CX + 19):
        for z in range(CZ + 15, CZ + 21):
            if way(x, z)[0] <= 18.5 and x >= CX - 8 and x <= CX + 12 and way(x, z)[0] > 12.8:
                k.air(x, 1, z, x, G - 1, z)
                k.set(x, 0, z, DARK) if k.get(x, 0, z) == CORE else None
    for x in range(CX - 8, TX + 1):
        k.fill(x, 0, CZ + 21, x, 0, CZ + 27, 'coarse_dirt')
        for z in (CZ + 21, CZ + 27):
            post = x % 4 == 1
            k.fill(x, 1, z, x, G, z, 'dark_oak_log[axis=y]' if post else 'spruce_planks')
            if z > CZ + 25 or x > CX + 13:
                k.set(x, G + 1, z, 'light_gray_terracotta' if x % 7 else 'light_gray_concrete_powder')
                if math.sin(x * 0.9) > -0.3:
                    k.fill(x, G, z + (1 if z > CZ + 25 else -1), x, G + 1, z + (1 if z > CZ + 25 else -1), 'light_gray_terracotta')
        k.air(x, 1, CZ + 22, x, G + 3, CZ + 26)
        for z in (CZ + 23, CZ + 24, CZ + 25):
            if x < TX - 7 and x % 5:
                k.set(x, 0, z, 'spruce_planks')
    k.fill(CX + 17, G + 1, CZ + 20, CX + 18, G + 1, CZ + 28, 'spruce_planks').fill(CX + 17, G + 2, CZ + 20, CX + 18, G + 3, CZ + 28, 'air')
    k.fill(CX - 9, 0, CZ + 21, CX - 9, G + 1, CZ + 27, CORE)
    k.flight(TX - 7, 1, CZ + 22, 'east', 7, 5, 'spruce_stairs', under='coarse_dirt')
    k.fill(TX, G, CZ + 22, TX + 3, G, CZ + 26, 'spruce_planks')
    k.air(CX - 2, 1, CZ + 17, CX + 2, 5, CZ + 21).fill(CX - 2, 0, CZ + 17, CX + 2, 0, CZ + 21, DARK)
    for x in range(CX - 3, CX + 11):
        k.set(x, 7, CZ + 22, 'polished_deepslate')
    for x in range(CX + 3, CX + 10):
        for y in range(1, 7):
            edge = y in (1, 6) or x in (CX + 3, CX + 9)
            k.set(x, y, CZ + 22, stripe(x + y, 2) if edge else STEEL)
    k.set(CX + 5, 3, CZ + 22, 'polished_deepslate').set(CX + 6, 3, CZ + 22, 'iron_block').set(CX, 6, CZ + 21, RED)
    for x in (CX - 6, CX + 14, CX + 22):
        k.set(x, 3, CZ + 26, 'spruce_planks').set(x, 4, CZ + 26, 'lantern')
    k.fill(CX - 7, 1, CZ + 25, CX - 5, 1, CZ + 26, 'barrel[facing=up]').set(CX - 7, 2, CZ + 26, 'barrel[facing=north]')
    for x in (CX + 16, CX + 23, CX - 4):
        leaning(k, x, G + 1, CZ + 29, 0, -1, 4, 3, 2)
        k.fill(x, G - 1, CZ + 29, x, G, CZ + 29, 'gray_concrete')
    finish(k)


# 5. The Spare Suit

def egg(p, c, r):
    """How far a point is from an egg with three half widths. Under 0 is inside."""
    q = [(p[i] - c[i]) / r[i] for i in range(3)]
    near = math.sqrt(sum(v * v for v in q))
    if near < 1e-6:
        return -min(r)
    return near * (near - 1) / math.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3)))


def spare_suit(c):
    """A sealed suit in the height somebody wrote on the form. It sits in the ash with one knee up and the post lives in it."""
    k = Potter(c.build('lastreading_spare_suit', (66, 60, 76), 'a spare sealed suit as high as a church. The form asked for a height and was given the height of the post. Nobody could send it back so they '
                       'moved in through the boot'), grain=(3.4, 2.4))
    CX = 30
    PELVIS, BELLY, CHEST, HEAD = ((CX, 7, 27), (13.5, 9.4, 11.2)), ((CX, 18, 27), (13, 12, 11.4)), ((CX, 29.5, 26), (14.4, 10.6, 10.6)), ((CX, 47.5, 31), (10.8, 9.6, 10.8))
    legs = [('a', (36, 6.2, 32), (37, 6.4, 48), 7.0, 6.6), ('b', (37, 6.4, 48), (37, 5.4, 61), 6.6, 5.6),
            ('c', (23, 7.5, 31), (18, 24, 45), 7.2, 6.4), ('d', (18, 24, 45), (15.5, 7, 56), 6.4, 5.4)]
    arms = [('e', (43, 32, 26), (53, 21.5, 29), 5.6, 5.3), ('f', (53, 21.5, 29), (53, 4.4, 46), 5.3, 4.5),
            ('g', (17, 32, 26), (8.5, 28, 38), 5.6, 5.2), ('h', (8.5, 28, 38), (15, 33.5, 47), 5.2, 4.3)]
    boots = [((37, 4.6, 63), (37.4, 15, 66), 5.6, 5.0), ((15.5, 4.4, 56), (14, 4.0, 67), 5.2, 4.4)]
    hands = [((53, 3.4, 49), (53, 3.0, 53), 4.4, 3.8), ((15.6, 33.4, 50), (17, 31, 54), 4.0, 3.6)]
    fingers = [((49.8 + i * 2.5, 2.2, 54), (48.8 + i * 3.0, 1.3, 61 - (i in (0, 3)) * 1.4), 1.5, 1.3) for i in range(4)] + [((50, 2.6, 50), (45.6, 1.6, 53.6), 1.5, 1.2)]
    fingers += [((13.4 + i * 2.5, 30.4, 56), (12.8 + i * 2.6, 24.4 + (i in (0, 3)), 57.4), 1.5, 1.2) for i in range(4)] + [((19, 32.4, 50), (22.4, 28, 53), 1.5, 1.2)]

    def torso(p):
        return melt(melt(egg(p, *PELVIS), egg(p, *BELLY), 2.5), egg(p, *CHEST), 2.5)

    def neck(p):
        return capsule(p, (CX, 36, 27), (CX, 41, 29.5), 6.4, 6.4)

    # Lay the body down. Orange outside, a pale lining and air where somebody lives.
    skin, tops = {}, {}
    for x in range(0, 66):
        for z in range(8, 76):
            for y in range(0, 59):
                p = (x, y, z)
                t = torso(p)
                parts = [('torso', t)] if t < 3 else []
                n, h = neck(p), egg(p, *HEAD)
                if n < 2:
                    parts.append(('neck', n))
                if h < 2:
                    parts.append(('head', h))
                for name, a, b, ra, rb in legs + arms:
                    v = capsule(p, a, b, ra, rb)
                    if v < 3:
                        parts.append((name, v))
                for i, (a, b, ra, rb) in enumerate(boots):
                    v = capsule(p, a, b, ra, rb)
                    if i == 0 and z > 68:
                        v = max(v, z - 68.4)
                    if v < 1:
                        parts.append(('boot%d' % i, v))
                for i, (a, b, ra, rb) in enumerate(hands + fingers):
                    v = capsule(p, a, b, ra, rb)
                    if v < 1:
                        parts.append(('hand', v))
                if not parts:
                    continue
                d = parts[0][1]
                for _, v in parts[1:]:
                    d = melt(d, v, 1.8)
                if d > 0:
                    continue
                who = min(parts, key=lambda q: q[1])
                hollow = min([v for name, v in parts if name in ('torso', 'neck', 'head', 'a', 'b', 'e', 'f', 'boot0')], default=9)
                skin[p] = (d, who[0], hollow)
                tops[x, z] = max(y, tops.get((x, z), 0))
    folds = {'a': (37, 6.4, 48), 'b': (37, 6.4, 48), 'c': (18, 24, 45), 'd': (18, 24, 45), 'e': (53, 21.5, 29), 'f': (53, 21.5, 29), 'g': (8.5, 28, 38), 'h': (8.5, 28, 38)}
    ends = {'b': (37, 5.4, 61), 'd': (15.5, 7, 56), 'f': (53, 4.4, 46), 'h': (15, 33.5, 47)}
    ORANGES = {'orange_concrete': 12, 'orange_wool': 2}
    for p, (d, who, hollow) in skin.items():
        x, y, z = p
        if d > -1.05:
            if who.startswith('boot'):
                block = 'black_concrete' if y < 2 or who == 'boot0' and z > 67 else {'black_concrete': 3, 'gray_concrete': 2}
            elif who == 'hand':
                block = {'black_concrete': 4, 'gray_concrete': 1}
            else:
                block = ORANGES
                if who in ends:
                    far = math.dist(p, ends[who])
                    a, b = next((a, b) for name, a, b, _, _ in legs + arms if name == who)
                    along = sum((p[i] - b[i]) * (b[i] - a[i]) for i in range(3)) / math.dist(a, b)
                    if along > -3.4:
                        block = 'light_gray_wool' if int(along + 9) % 3 else 'gray_wool'
                if who in folds and block is ORANGES:
                    a, b = next((a, b) for name, a, b, _, _ in legs + arms if name == who)
                    j = folds[who]
                    along = abs(sum((p[i] - j[i]) * (b[i] - a[i]) for i in range(3)) / math.dist(a, b))
                    if along < 6.5 and int(along) in (1, 3, 5):
                        block = 'orange_terracotta'
                if who == 'neck' or who == 'head' and y < 40:
                    block = 'light_gray_wool' if y % 3 else 'gray_wool'
                if who == 'torso' and 9 < y < 25 and abs((y + 1.6 * math.sin(math.atan2(z - 27, x - CX) * 3)) % 4) < 0.9:
                    block = 'orange_terracotta'
            k.set(x, y, z, block)
        elif hollow < -2.1:
            k.air(x, y, z, x, y, z)
        elif d > -3.4 and hollow < 0:
            k.set(x, y, z, 'light_gray_wool' if y % 5 == 1 or (x + z) % 6 == 0 else 'white_wool')
        else:
            k.set(x, y, z, 'orange_terracotta')

    # The visor looks down at whoever comes to the door. The print of a hand is on the inside of it.
    hand = {(-1, -2), (0, -2), (1, -2), (-1, -1), (0, -1), (1, -1), (2, -1), (-2, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-2, 1), (0, 1), (2, 1), (-2, 2), (0, 2), (2, 2), (0, 3), (-4, 0), (-3, -1), (4, 1), (3, 0), (4, 2)}
    for (x, y, z), (d, who, hollow) in skin.items():
        u, v = x - CX, y - 46
        if z > 32 and who in ('head', 'neck'):
            wide = max(abs(u) / 8.2, abs(v) / 4.9, (abs(u) / 8.2 + abs(v) / 4.9) * 0.62)
            if wide <= 1:
                if d > -1.05:
                    k.set(x, y, z, 'white_stained_glass' if (u, v) in hand else 'light_blue_stained_glass')
                else:
                    k.air(x, y, z, x, y, z)
            elif wide <= 1.24 and d > -1.05:
                k.set(x, y, z, 'black_concrete')

    # The floors, and the stair that goes up where the spine would be.
    def level(y, block, edge=None):
        for (x, j, z), (d, who, hollow) in skin.items():
            if j == y and hollow < -1.6 and torso((x, y, z)) < -1.6:
                k.set(x, y, z, block)
    for (x, y, z), (d, who, hollow) in skin.items():
        if y <= 2 and hollow < -1.0 and not (x > 46):
            k.set(x, y, z, DARK if y < 2 else DEAL if torso((x, y, z)) < 0 else 'smooth_stone' if (z % 6) else DARK)
    for y, block in ((12, DEAL), (20, DEAL), (27, PLATE)):
        level(y, block)
    for (x, y, z), (d, who, hollow) in skin.items():
        if y == 42 and egg((x, y, z), *HEAD) < -1.6:
            k.set(x, y, z, PLATE)
    k.spiral(CX, 21, 3, 27, 'spruce_slab', 'stripped_dark_oak_log[axis=y]', 2, 0.0)
    k.spiral(CX, 28, 28, 42, 'smooth_stone_slab', 'polished_deepslate', 2, 0.25)
    for y in (12, 20, 27):
        for x in range(CX - 3, CX + 4):
            for z in (18, 24):
                if k.get(x, y, z) not in (None, 'air') and k.empty(x, y + 1, z) and abs(x - CX) != 0 and (z == 24) and x < CX + 2:
                    k.soft(x, y + 1, z, 'spruce_fence')

    # The boot. Its sole has come away and lies there as a step.
    k.air(35, 3, 58, 39, 6, 70)
    for x in range(34, 41):
        for z in range(58, 70):
            if 35 <= x <= 39:
                k.set(x, 2, z, 'smooth_stone' if z % 6 else DARK)
            if not k.empty(x, 3, z) or 35 <= x <= 39:
                k.set(x, 1, z, DARK).set(x, 0, z, DARK)
    for y in range(3, 7):
        k.set(34, y, 68, BLACK).set(40, y, 68, BLACK)
    k.fill(34, 7, 68, 40, 7, 68, BLACK)
    for x in range(33, 42):
        for z in range(70, 75):
            k.set(x, 0, z, 'polished_blackstone').set(x, 1, z, 'polished_blackstone_slab' if (x + z) % 2 else 'black_carpet') if z < 73 or 34 < x < 40 else None
    k.fill(35, 1, 69, 39, 1, 69, 'polished_blackstone').fill(35, 2, 69, 39, 2, 69, 'polished_blackstone_slab[type=bottom]')

    # The label in its hand.
    k.fill(7, 11, 59, 24, 23, 59, 'white_concrete')
    for x in range(7, 25):
        for y in range(11, 24):
            if x in (7, 24) or y in (11, 23):
                k.set(x, y, 59, 'light_gray_concrete')
    for x, y in ((7, 23), (24, 23), (7, 11), (24, 11)):
        k.unset(x, y, 59, x, y, 59)
    letters(k, 8, 17, 59, 'SIZE', BLACK, 'south')
    letters(k, 10, 12, 59, '144', 'red_concrete', 'south')
    k.line((15, 23, 59), (15, 25, 58), 'gray_wool').line((17, 23, 59), (17, 25, 58), 'gray_wool')

    # What is stencilled on its chest, the zip under it and the straps.
    def front(x, y):
        return next((z for z in range(45, 24, -1) if (x, y, z) in skin and skin[x, y, z][0] > -1.05), None)
    dots, wide = pixels('SPARE')
    for i, j in dots:
        x, y = CX - wide // 2 + i, 33 - j
        z = front(x, y)
        if z:
            k.set(x, y, z, BLACK)
    for y in range(6, 27):
        z = front(CX, y)
        if z:
            if 13 <= y <= 17:
                for q in range(z, z - 4, -1):
                    k.air(CX, y, q, CX, y, q)
                for x in (CX - 1, CX + 1):
                    k.set(x, y, front(x, y) or z, 'smooth_stone' if y % 2 else DARK)
            else:
                k.set(CX, y, z, 'smooth_stone' if y % 2 else DARK)
    z = front(CX, 19) or 38
    k.fill(CX - 1, 15, z + 1, CX + 1, 19, z + 1, 'smooth_stone').air(CX, 16, z + 1, CX, 17, z + 1).set(CX, 20, z + 1, DARK)
    for x in (CX - 11, CX - 10, CX + 10, CX + 11):
        for y in range(17, 41):
            seen = [z for z in range(12, 46) if (x, y, z) in skin and skin[x, y, z][1] == 'torso']
            for z in seen:
                if (x, y + 1, z) not in skin or z in (seen[0], seen[-1]):
                    k.set(x, y, z, DARK if y % 6 else 'smooth_stone')

    # The tanks on its back: one full of air, one full of the cook's peaches.
    for s, tx in ((0, CX - 7), (1, CX + 7)):
        for y in range(9, 43):
            for x in range(tx - 6, tx + 7):
                for z in range(4, 17):
                    d = capsule((x, y, z), (tx, 15, 10), (tx, 36, 10), 5.4, 5.4)
                    if d <= 0 and (x, y, z) not in skin:
                        band = y in (18, 19, 32, 33)
                        if d > -1.2 or s == 0:
                            k.set(x, y, z, DARK if band else 'yellow_concrete' if y in (25, 26) and s else 'light_blue_concrete' if y in (25, 26) else {'smooth_stone': 5, 'light_gray_concrete': 3})
                        else:
                            k.air(x, y, z, x, y, z)
        k.fill(tx, 41, 10, tx, 44, 10, 'polished_deepslate').fill(tx - 1, 43, 10, tx + 1, 43, 10, 'red_concrete').fill(tx, 43, 9, tx, 43, 11, 'red_concrete')
        side = -1 if s == 0 else 1
        pipe(k, smooth([(tx, 42, 10), (tx + side * 6, 47, 13), (tx + side * 9, 47, 24), (CX + side * 9, 43, 34), (CX + side * 4, 40, 40)], 5), 1.2, {'black_concrete': 3, 'gray_concrete': 1}, 'gray_concrete', 3, soft=True)
    k.fill(CX - 9, 20, 15, CX + 9, 21, 16, DARK).fill(CX - 9, 31, 15, CX + 9, 32, 16, DARK)
    tx = CX + 7
    for y in range(9, 14):
        for x in range(tx - 4, tx + 5):
            for z in range(6, 15):
                if math.hypot(x - tx, z - 10) <= 4.0:
                    k.set(x, y, z, 'smooth_stone') if y < 13 else k.set(x, y, z, DEAL)
    k.air(tx - 1, 28, 13, tx, 29, 19).fill(tx - 1, 27, 13, tx, 27, 18, PLATE)
    k.ladder(tx - 1, 13, 14, 27, 'north', back='polished_deepslate')
    k.air(tx - 1, 28, 13, tx - 1, 29, 13)

    # The arm that props it up is a stair: down from the chest to the elbow and out at the cuff.
    k.flight(51, 19, 28, 'west', 9, 2, 'spruce_stairs', under=None)
    k.air(40, 28, 26, 43, 30, 27).fill(40, 27, 26, 42, 27, 27, PLATE)
    for x in range(50, 57):
        for z in range(25, 30):
            if (x, 18, z) in skin and skin[x, 18, z][2] < -0.8:
                k.set(x, 18, z, DEAL)
    k.air(52, 19, 26, 54, 21, 29)
    k.flight(52, 1, 47, 'north', 18, 3, 'spruce_stairs', under=None)
    k.fill(46, 0, 46, 54, 0, 50, 'spruce_planks').air(52, 1, 48, 54, 3, 49).air(46, 1, 47, 51, 3, 49)
    for y in (4, 9, 14, 20):
        z = 46 - y + 5
        k.soft(51, y + 2, z, 'wall_torch[facing=east]')

    # Who lives in it. The seat holds the stove and the table, the belly holds nothing but chairs.
    k.rug(CX - 4, 26, CX + 4, 32, 3, 'gray', 'orange', 'light_gray')
    k.table(CX - 2, 3, 28, 5, 2, 'spruce', ('lantern', 'cake', 'flower_pot'), 'spruce_stairs')
    k.stove(CX - 9, 3, 26, 'east', 0).fill(CX - 9, 4, 26, CX - 9, 11, 26, 'waxed_copper_block').set(CX - 9, 3, 28, 'barrel[facing=east]').set(CX - 9, 3, 24, 'water_cauldron[level=3]').set(CX - 8, 3, 30, 'barrel[facing=up]')
    k.set(CX + 9, 3, 24, 'barrel[facing=up]').set(CX + 9, 3, 25, 'barrel[facing=west]').set(CX + 9, 4, 24, 'barrel[facing=west]').set(CX + 8, 3, 23, 'spruce_planks').set(CX + 8, 4, 23, 'lantern')
    for z in (40, 46, 52):
        for x, way_ in ((33, 'east'), (41, 'west')):
            k.soft(x, 3, z, 'spruce_stairs[facing=%s]' % BACK[way_]).soft(x, 3, z + 1, 'spruce_stairs[facing=%s]' % BACK[way_])
        k.set(37, 11, z, BULB)
    k.stand(34, 3, 56, 90, 'sealsuit').stand(40, 3, 56, 270, 'sealsuit')
    k.loot(41, 3, 43, 'west', 'lastreading_spare_suit', 'barrel')
    k.note(39, 3, 36, 'Delivery Note',
           'One suit, sealed, spare. It came down on nine lines in nine days and was signed for at the top by somebody who has left.',
           'The form asked for the height of the wearer. We gave the height of the post. The depot says that this was our mistake.', facing='south')
    for x, z, to in ((CX - 5, 31, 'east'), (CX - 5, 33, 'east'), (CX + 5, 31, 'west'), (CX + 5, 33, 'west'), (CX - 2, 28, 'south'), (CX, 28, 'south'), (CX + 2, 28, 'south'), (CX - 8, 27, 'east'), (CX + 8, 27, 'west'), (CX - 8, 25, 'east'), (CX + 8, 25, 'west')):
        k.chair(x, 13, z, to, 'spruce_stairs' if (x + z) % 3 else 'dark_oak_stairs')
    k.fill(CX - 1, 13, 32, CX + 1, 13, 33, 'dark_oak_slab[type=top]').set(CX, 14, 32, 'lantern').set(CX - 1, 14, 33, 'flower_pot').set(CX + 1, 14, 32, 'white_candle[candles=2,lit=true]')
    k.note(CX + 5, 13, 22, 'Sitting Room',
           'It fits. We have tried it on. All of us at once.', 'We hoped the needle would stay down in here. It climbs just as it does outside. The chairs are better.', facing='west')
    k.shelves(CX - 9, 13, 22, 'east', 3, 3)
    for i, (x, z) in enumerate(((CX - 9, 27), (CX - 9, 30), (CX - 6, 33), (CX + 7, 27), (CX + 7, 30), (CX + 4, 33))):
        k.bed(x, 21, z, 'west' if x < CX else 'east', ('orange', 'gray', 'light_gray', 'gray', 'orange', 'brown')[i])
        k.soft(x, 21, z - 1, 'barrel[facing=up]')
        if i % 2 == 0:
            k.soft(x, 22, z - 1, 'lantern')
    k.rug(CX - 4, 26, CX + 3, 31, 21, 'brown', 'orange')
    k.table(CX - 1, 21, 28, 2, 2, 'spruce', ('lantern', 'white_candle[candles=3,lit=true]'), 'spruce_stairs')
    for x in (CX - 9, CX + 9):
        k.soft(x, 21, 24, 'barrel[facing=up]').soft(x, 22, 24, 'barrel[facing=%s]' % ('east' if x < CX else 'west'))
    # It came without a heart, so that is where they put the boiler.
    hx, hy, hz = CX + 6, 32, 30
    k.ball(hx, hy, hz, 2.7, COPPER).set(hx - 3, hy, hz, RED).set(hx, hy, hz + 3, RED).set(hx, hy, hz - 3, RED).set(hx - 2, hy + 1, hz - 2, RED)
    k.fill(hx, 28, hz, hx, hy - 3, hz, 'waxed_exposed_copper').fill(hx, hy + 3, hz, hx, hy + 4, hz, 'waxed_exposed_copper')
    pipe(k, [(hx, hy, hz), (hx - 1, 36, hz - 3), (CX + 3, 37, 26)], 0.7, 'waxed_exposed_copper', soft=True)
    pipe(k, [(hx, hy, hz), (CX + 10, 34, 27)], 0.7, 'waxed_exposed_copper', soft=True)
    k.console(CX - 9, 28, 24, 'east', 4).set(CX - 6, 28, 32, 'barrel[facing=up]').set(CX - 5, 28, 33, 'barrel[facing=up]')
    k.note(CX - 4, 28, 33, 'Boiler',
           'It came without a heart and we had a boiler with nowhere to stand.', 'We fire it at six. By seven the whole suit is warm down to the boots and it has never once got up.', facing='north')
    k.loot(tx + 2, 14, 10, 'west', 'lastreading_spare_suit').set(tx - 3, 14, 10, 'barrel[facing=up]').set(tx - 3, 15, 10, 'barrel[facing=east]').set(tx, 14, 7, 'barrel[facing=south]').set(tx + 1, 14, 7, 'lantern')
    # The head.
    k.loot(CX - 5, 43, 31, 'east', 'lastreading_spare_suit').set(CX + 5, 43, 31, 'lantern').set(CX + 5, 43, 32, 'barrel[facing=up]')
    k.chair(CX - 2, 43, 34, 'south', 'spruce_stairs').chair(CX + 2, 43, 34, 'south', 'spruce_stairs')
    k.note(CX, 43, 33, 'Visor',
           'We clean the glass on the outside every week. The print is on the inside.', 'It was there when the crate was opened. It is the right size for the suit.', facing='south')
    for x, y, z in ((CX - 6, 11, 28), (CX + 6, 11, 28), (CX, 11, 31), (CX - 6, 19, 30), (CX + 6, 19, 30), (CX - 6, 26, 28), (CX + 6, 26, 28), (CX - 7, 36, 27), (CX, 36, 32)):
        k.set(x, y, z, BULB) if not k.empty(x, y + 1, z) else hung(k, x, y, z, 'lantern[hanging=true]')
    for x, z in ((CX - 4, 30), (CX + 4, 30)):
        hung(k, x, 52, z, 'lantern[hanging=true]')

    # Ash on whatever is flat, and the ground it sits in.
    for (x, z), y in tops.items():
        near = [tops.get((x + a, z + b), -9) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        flat = sum(1 for v in near if abs(v - y) <= 1)
        if y > 8 and flat >= 3 and math.sin(x * 0.7 + z * 0.2) + math.sin(z * 0.6 - x * 0.3 + 1) > (-0.5 if y > 30 else 0.1) and k.get(x, y, z) not in ('light_blue_stained_glass', 'white_stained_glass'):
            k.set(x, y, z, 'cc:ash_drift')
            if min(near) >= y and flat == 4:
                k.soft(x, y + 1, z, 'cc:ash_drift')
    k.ground({'cc:ash_drift': 8, 'light_gray_concrete_powder': 2, 'cc:poured_grey': 1}, oval(31, 42, 31, 34, 2.4), 6)
    for i, (x, z, r, h) in enumerate(((13, 18, 9, 4), (47, 17, 9, 4), (30, 12, 13, 5), (28, 43, 6, 3), (27, 54, 5, 2), (59, 36, 6, 3), (5, 48, 5, 2), (47, 66, 5, 2), (25, 69, 4, 1), (60, 60, 5, 2))):
        drift(k, x, z, r, h, 'cc:ash_drift', i)
    finish(k)


# 6. The Core Store

CUT = 5.25


def home(u, v, h, lying=False):
    """The same small house every time. u and v are its plan with the drill in the middle, h counts up from the kitchen floor. lying gives blocks that can stand on their side."""
    if h < 0:
        return 'cc:poured_grey'
    if h == 0:
        return ('white_concrete' if (u + v) % 2 else 'red_terracotta') if v < 3 else 'spruce_planks'
    if u in (-4, -3) and v in (1, 2):
        return 'bricks'
    if h == 12:
        return 'deepslate_tiles'
    if h == 11:
        return 'dark_oak_planks'
    if h == 6:
        return 'spruce_planks'
    if v == 3:
        if h < 6:
            return 'spruce_planks' if h == 1 else 'dark_oak_planks' if (u in (0, 1) and h in (3, 4)) else 'yellow_terracotta'
        return 'light_blue_terracotta' if h > 7 else 'white_terracotta'
    if v > 3:
        return None
    if h < 6:
        if abs(u) <= 1 and -2 <= v <= 0 and h == 5:
            return 'green_concrete'
        if (u, v, h) == (0, -1, 4):
            return 'ochre_froglight[axis=x]' if lying else 'ochre_froglight[axis=y]'
        if lying:
            if -2 <= v <= 0 and h == 2 and abs(u) <= 6:
                return 'white_wool' if v == -1 else 'spruce_planks'
            if h == 1 and abs(u) in (2, 6) and v in (-2, 0):
                return 'stripped_spruce_log[axis=x]'
            if h == 1 and v in (-3, 1) and u in (-1, 1, 4):
                return 'dark_oak_planks'
            if (u, v, h) in ((2, -1, 3), (-2, -1, 3)):
                return 'cut_sandstone' if u > 0 else 'waxed_copper_block'
            return None
        if -2 <= v <= 0 and h == 1 and abs(u) <= 6:
            return 'spruce_planks' if abs(u) in (2, 6) and v != -1 else 'spruce_slab[type=top]'
        if h == 1 and v in (-3, 1) and u in (-1, 1, 4, -6, 6):
            return 'dark_oak_stairs[facing=%s]' % ('north' if v < 0 else 'south')
        if h == 2 and v == -1:
            return {-1: 'white_candle[candles=2,lit=true]', 1: 'cake', 3: 'flower_pot', -3: 'white_carpet', 6: 'red_candle[candles=2,lit=true]', -6: 'red_candle[candles=3,lit=true]'}.get(u)
        return None
    if lying:
        if h == 7 and 0 <= u <= 2 and -3 <= v <= 0:
            return 'white_wool' if v == -3 else 'red_wool'
        if h in (7, 8, 9) and u in (-1, 0) and v == 2:
            return 'dark_oak_planks'
        return None
    if h in (7, 8, 9) and u in (-1, 0) and v == 2:
        return 'dark_oak_planks'
    if h == 7 and -2 <= u <= 0 and -2 <= v <= 1:
        return 'light_blue_carpet'
    return None


def core_store(c):
    """What came up the bore, laid out in order: ash, poured grey, slag and then a slice of a kitchen with the lamp still on. Then the same kitchen again."""
    k = Potter(c.build('lastreading_core_store', (110, 54, 44), 'where the post kept the core of its deepest hole. The drill went through a house. Then it went through the same house again. '
                       'The crew of the drill live next door and somebody has drilled through their kitchen'), grain=(3.0, 2.0))
    G, Z = 8, 21
    DX, HX, HZ = 15, 92, 21

    # The ground, and the two holes in it.
    k.ground({'cc:ash_drift': 7, 'light_gray_concrete_powder': 1, 'cc:poured_grey': 2}, lambda x, z: min(math.hypot((x - DX) / 16, (z - Z) / 17), max(abs(x - 54) / 28, abs(z - Z) / 17), math.hypot((x - HX) / 17, (z - Z) / 16)), 5, G)

    def strata(y):
        return ASH if y > 6 else 'cc:poured_grey' if y > 4 else SLAG if y == 4 else {'deepslate': 3, 'cobbled_deepslate': 2}
    for x in range(DX - 8, DX + 9):
        for z in range(Z - 8, Z + 9):
            d, th = math.hypot(x - DX, z - Z), math.degrees(math.atan2(z - Z, x - DX)) % 360
            if d <= 5.6:
                k.set(x, 0, z, 'black_concrete' if d > 2 else SLAG).air(x, 1, z, x, 15, z)
            elif d <= 7.0:
                for y in range(0, G + 1):
                    k.set(x, y, z, strata(y))
                k.set(x, G + 1, z, stripe(th, 11))
    k.ladder(DX - 5, Z, 1, G + 1, 'east', back='cc:poured_grey')

    # A slice, hung up as it was or laid on its side.
    def slice_up(cx, y0, cz):
        for u in range(-6, 7):
            for v in range(-6, 7):
                if math.hypot(u, v) <= CUT:
                    for h in range(-2, 13):
                        block = home(u, v, h)
                        if block:
                            k.set(cx + u, y0 + h, cz + v, block)
                        else:
                            k.air(cx + u, y0 + h, cz + v, cx + u, y0 + h, cz + v)

    def slice_down(x0, cy, cz):
        for u in range(-6, 7):
            for v in range(-6, 7):
                if math.hypot(u, v) <= CUT:
                    k.set(x0, cy - v, cz + u, {'deepslate': 3, 'cobbled_deepslate': 1})
                    for h in range(-1, 13):
                        block = home(u, v, h, True)
                        x = x0 + 13 - h
                        if block:
                            k.set(x, cy - v, cz + u, block)
                        else:
                            k.air(x, cy - v, cz + u, x, cy - v, cz + u)

    def cradle(x, cy, cz):
        for z in range(cz - 6, cz + 7):
            for y in range(G + 1, G + 5):
                if math.hypot(y - cy, z - cz) > CUT and (y < G + 3 or abs(z - cz) > 3):
                    k.soft(x, y, z, 'dark_oak_planks' if y > G + 1 else DARK)
        for s in (-1, 1):
            k.set(x, G + 5, cz + s * 6, 'polished_deepslate')

    CY = 14
    # The first piece is only ground.
    for x in range(32, 41):
        i = x - 32
        block = ASH if i < 3 else 'cc:poured_grey' if i < 5 else SLAG if i == 5 else {'deepslate': 3, 'cobbled_deepslate': 2}
        for y in range(CY - 6, CY + 7):
            for z in range(Z - 6, Z + 7):
                if math.hypot(y - CY, z - Z) <= CUT:
                    k.set(x, y, z, block)
    slice_down(43, CY, Z)
    slice_down(60, CY, Z)
    for x in (33, 39, 44, 50, 56, 61, 67, 73):
        cradle(x, CY, Z)
    # Three steps up on to the wall of each kitchen.
    for x in (53, 70):
        k.flight(x, G + 1, Z + 7, 'north', 3, 3, 'spruce_stairs', under=DARK)
        k.air(x, G + 4, Z + 3, x + 2, G + 6, Z + 4)

    # The shed: a roof on posts and a walk hung under it.
    POSTS, T = range(31, 77, 9), 26
    for x in POSTS:
        for z in (Z - 13, Z + 13):
            k.fill(x, G - 1, z, x, G, z, CORE).fill(x, G + 1, z, x, T, z, 'dark_oak_log[axis=y]').set(x, G + 1, z, DARK)
            s = 1 if z < Z else -1
            k.line((x, T - 2, z), (x, T, z + 2 * s), 'dark_oak_planks')
        k.fill(x, T, Z - 13, x, T, Z + 13, 'stripped_dark_oak_log[axis=z]')
        k.fill(x, T + 1, Z, x, T + 5, Z, 'dark_oak_log[axis=y]').line((x, T + 1, Z - 7), (x, T + 4, Z), 'dark_oak_planks').line((x, T + 1, Z + 7), (x, T + 4, Z), 'dark_oak_planks')
        for z in (Z - 7, Z + 7):
            k.set(x, T - 1, z, BULB)
    for x in range(28, 80):
        for z in range(Z - 15, Z + 16):
            off = abs(z - Z)
            half = 31 * 2 - off
            y, top = half // 2 + T - 25, half % 2
            gone = math.hypot((x - 57) / 6.5, (z - Z - 6) / 6.0) + 0.16 * math.sin(x * 2.1 + z) < 1 or math.hypot((x - 77) / 4, (z - Z + 11) / 5) + 0.2 * math.sin(x * 1.7 + z * 2) < 1
            if not gone:
                k.set(x, y, z, ('waxed_exposed_cut_copper_slab[type=%s]' if (x // 4 * 7 + z // 7 * 3) % 5 == 0 else 'smooth_stone_slab[type=%s]' if x % 4 else 'andesite_slab[type=%s]') % ('top' if top else 'bottom'))
        if x % 9 != 4:
            k.soft(x, T, Z - 13, 'dark_oak_planks').soft(x, T, Z + 13, 'dark_oak_planks')
    k.fill(29, T + 5, Z, 78, T + 5, Z, 'yellow_concrete')
    for x, n in ((41, 5), (58, 3)):
        k.fill(x - 1, T + 4, Z - 1, x + 1, T + 4, Z + 1, DARK).fill(x, T + 4 - n, Z, x, T + 3, Z, CHAIN)
    # Tarpaulins on the weather side.
    for x0, x1, low in ((32, 39, 13), (50, 57, 17)):
        for x in range(x0, x1 + 1):
            for y in range(low + (x * 5) % 3, T):
                k.set(x, y, Z - 13, 'light_gray_wool' if (x + y // 3) % 4 else 'gray_wool')
    WALK = 22
    for x in range(26, 78):
        k.fill(x, WALK, Z - 11, x, WALK, Z - 9, 'smooth_stone' if x % 5 else DARK).set(x, WALK + 1, Z - 8, 'iron_bars').set(x, WALK + 1, Z - 12, 'iron_bars').set(x, WALK, Z - 8, DARK).set(x, WALK, Z - 12, DARK)
    k.flight(91, G + 1, Z - 9, 'west', 14, 3, 'stone_brick_stairs', under=None)
    for i in range(14):
        for z in (Z - 12, Z - 8):
            k.set(91 - i, G + 1 + i, z, DARK).set(91 - i, G + 2 + i, z, 'iron_bars')
    for x, y in ((86, 13), (80, 19)):
        for z in (Z - 12, Z - 8):
            k.fill(x, G + 1, z, x, y, z, DARK)
    # Number boards on the posts of the south side: which piece it is, counted from the top.
    for x, text in ((31, '1'), (40, '2'), (58, '3')):
        k.fill(x - 2, G + 3, Z + 14, x + 2, G + 9, Z + 14, 'white_concrete')
        for a in (-2, 2):
            k.fill(x + a, G + 3, Z + 14, x + a, G + 9, Z + 14, DARK)
        for y in (G + 3, G + 9):
            k.fill(x - 2, y, Z + 14, x + 2, y, Z + 14, DARK)
        dots, wide = pixels(text)
        for i, j in dots:
            k.set(x - wide // 2 + i, G + 8 - j, Z + 14, BLACK)

    # The derrick, and the last piece as it came up.
    def half(y):
        return 12 - 7.5 * (y - G) / 38
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.fill(DX + sx * 12 - 1, G - 1, Z + sz * 12 - 1, DX + sx * 12 + 1, G + 1, Z + sz * 12 + 1, CORE)
            for y in range(G + 1, 47):
                x, z = round(DX + sx * half(y)), round(Z + sz * half(y))
                k.set(x, y, z, DARK).set(x - sx, y, z, DARK).set(x, y, z - sz, DARK)
                if y in (20, 32, 44):
                    k.set(x, y, z, RED)
    for y in (17, 27, 37, 46):
        o = round(half(y))
        for s in (-1, 1):
            k.fill(DX - o, y, Z + s * o, DX + o, y, Z + s * o, DARK).fill(DX + s * o, y, Z - o, DX + s * o, y, Z + o, DARK)
    for y0, y1 in ((27, 37), (37, 46)):
        a, b = half(y0) - 1, half(y1) - 1
        for s in (-1, 1):
            for t in (-1, 1):
                k.line((DX - t * a, y0 + 1, Z + s * half(y0)), (DX + t * b, y1 - 1, Z + s * half(y1)), 'iron_bars' if t > 0 else DARK)
                k.line((DX + s * half(y0), y0 + 1, Z - t * a), (DX + s * half(y1), y1 - 1, Z + t * b), 'iron_bars' if t > 0 else DARK)
    slice_up(DX, WALK, Z)
    k.disc(DX, WALK + 13, Z, 5.6, DARK, 3.2).disc(DX, WALK + 14, Z, 2.2, DARK)
    for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        k.line((DX + a, WALK + 14, Z + b), (DX, 42, Z), CHAIN)
    k.disc(DX, WALK - 3, Z, 6.0, 'smooth_stone', 3.6).disc(DX, WALK - 4, Z, 6.0, DARK, 4.2)
    for q in range(12):
        a = math.radians(q * 30)
        k.set(DX + 5.4 * math.cos(a), WALK - 5, Z + 5.4 * math.sin(a), 'polished_deepslate')
    k.fill(DX, 42, Z, DX, 45, Z, CHAIN).fill(DX - 4, 46, Z - 4, DX + 4, 46, Z + 4, PLATE)
    for s in (-1, 1):
        for y in range(46, 53):
            for x in range(DX - 3, DX + 4):
                d = math.hypot(x - DX, y - 49)
                if d <= 3.2 and (d > 2.1 or d < 0.8 or spoke(d, math.degrees(math.atan2(y - 49, x - DX)) + 45, 4, 0.7)):
                    k.set(x, y, Z + s * 2, 'yellow_concrete' if d > 2.1 else DARK)
        k.fill(DX, 47, Z + s * 3, DX, 49, Z + s * 3, DARK)
    k.fill(DX, 49, Z - 3, DX, 49, Z + 3, 'polished_deepslate').set(DX, 52, Z, RED).fill(DX, 50, Z, DX, 51, Z, DARK)
    # Two rings to walk round it, a plank across to each floor and the ladder between them.
    for y, r, a0, a1 in ((WALK, 9.4, 225, 405), (WALK + 6, 8.4, 300, 400)):
        for x in range(DX - 11, DX + 12):
            for z in range(Z - 11, Z + 12):
                d, th = math.hypot(x - DX, z - Z), math.degrees(math.atan2(z - Z, x - DX)) % 360
                if 6.4 < d <= r and a0 <= (th if th >= a0 else th + 360) <= a1:
                    k.set(x, y, z, stripe(th, 8) if d < 7.2 else PLATE)
                    if d > r - 1 and k.empty(x, y + 1, z) and not (y == WALK and x > DX and Z - 12 < z < Z - 7):
                        k.set(x, y + 1, z, 'iron_bars')
        k.fill(DX + 5, y, Z - 2, DX + 7, y, Z, 'spruce_planks')
    k.fill(DX + 4, WALK, Z - 11, 26, WALK, Z - 9, 'smooth_stone').air(DX + 4, WALK + 1, Z - 11, 26, WALK + 3, Z - 9)
    for x in range(DX + 8, 26):
        k.set(x, WALK, Z - 8, DARK).set(x, WALK, Z - 12, DARK).set(x, WALK + 1, Z - 12, 'iron_bars')
        if math.hypot(x - DX, 8) > 9.4:
            k.set(x, WALK + 1, Z - 8, 'iron_bars')
    k.ladder(DX + 7, Z + 3, WALK + 1, WALK + 6, 'west', back=DARK)
    k.air(DX + 5, WALK + 1, Z - 2, DX + 7, WALK + 3, Z).air(DX + 5, WALK + 7, Z - 2, DX + 7, WALK + 9, Z)
    k.bed(DX + 1, WALK + 7, Z - 2, 'north', 'red')
    k.loot(DX - 2, WALK + 7, Z + 1, 'east', 'lastreading_core_store')
    k.note(DX + 2, WALK + 1, Z + 2, 'Stop Order',
           'At the fourth roof we stopped. Somebody underneath was knocking with a broom.', 'We have brought up the third one as it was. The kettle was still warm. Please keep your hands off the cake.', facing='north')

    # The crew's own house. The drill came through while they were at breakfast.
    def house(y0, top):
        for u in range(-9, 10):
            for v in range(-7, 9):
                hole = math.hypot(u, v) <= CUT
                for h in range(0, top + 1):
                    x, y, z = HX + u, y0 + h, HZ + v
                    wall_ = abs(u) == 9 or v in (-7, 8)
                    if hole:
                        k.air(x, y, z, x, y, z)
                    elif wall_:
                        post = abs(u) in (9, 3) and v in (-7, 8) or abs(u) == 9 and v in (-2, 3)
                        glass = h in (2, 3, 8, 9) and (v in (-7, 8) and abs(u) in (5, 6, 7) or abs(u) == 9 and v in (-5, -4, 5, 6))
                        k.set(x, y, z, 'dark_oak_log[axis=y]' if post else 'dark_oak_planks' if h in (0, 6, 11) else 'glass' if glass and y0 > 5 else 'calcite')
                    else:
                        block = home(u, v, h)
                        if block:
                            k.set(x, y, z, block)
                        else:
                            k.air(x, y, z, x, y, z)
    for u in range(-10, 11):
        for v in range(-8, 10):
            x, z = HX + u, HZ + v
            d = math.hypot(u, v)
            if abs(u) == 10 or v in (-8, 9):
                k.fill(x, 0, z, x, G, z, CORE)
            elif d > CUT:
                for y in (7, 8):
                    k.set(x, y, z, strata(y + 1))
            else:
                k.air(x, 6, z, x, G + 1, z)
    house(0, 6)
    house(G + 1, 11)
    for u in range(-9, 10):
        for v in range(-7, 9):
            if math.hypot(u, v) <= CUT:
                k.set(HX + u, 0, HZ + v, 'black_concrete' if (u + 2 * v) % 7 == 0 else 'spruce_planks' if (v // 2) % 2 else 'stripped_spruce_log[axis=x]')
            else:
                for y in (7, 8):
                    k.set(HX + u, y, HZ + v, strata(y + 1))
    # Its roof, with the same round hole in it.
    for j in range(10):
        for u in range(-10, 11):
            for v in (-8 + j, 9 - j):
                if math.hypot(u, v) > CUT:
                    k.set(HX + u, G + 12 + j, HZ + v, 'deepslate_tile_stairs[facing=%s]' % ('south' if v == -8 + j else 'north') if j < 8 else 'deepslate_tiles')
                    if j and abs(u) < 10:
                        k.set(HX + u, G + 11 + j, HZ + v, 'deepslate_tiles')
        for u in (-9, 9):
            for v in range(-7 + j, 9 - j):
                k.set(HX + u, G + 12 + j, HZ + v, 'calcite' if v % 4 else 'dark_oak_planks')
    # Doors, the stair and what is left on the walls.
    k.air(HX - 10, G + 2, HZ - 1, HX - 9, G + 4, HZ + 1).fill(HX - 12, G + 1, HZ - 2, HX - 10, G + 1, HZ + 2, 'spruce_planks')
    k.fill(HX - 11, G + 5, HZ - 2, HX - 10, G + 5, HZ + 2, 'deepslate_tile_slab[type=bottom]').fill(HX - 12, G + 2, HZ - 2, HX - 12, G + 4, HZ - 2, 'dark_oak_fence').fill(HX - 12, G + 2, HZ + 2, HX - 12, G + 4, HZ + 2, 'dark_oak_fence').fill(HX - 12, G + 5, HZ - 2, HX - 12, G + 5, HZ + 2, 'deepslate_tile_slab[type=bottom]')
    k.flight(HX - 7, G + 2, HZ + 5, 'east', 6, 2, 'spruce_stairs', under='spruce_planks')
    k.fill(HX - 1, G + 7, HZ + 4, HX + 8, G + 7, HZ + 7, 'spruce_planks').air(HX + 6, G + 8, HZ + 3, HX + 7, G + 10, HZ + 3)
    # They have to get to bed, so there are two boards over the hole.
    k.fill(HX - 5, G + 7, HZ - 1, HX + 5, G + 7, HZ, 'spruce_slab[type=top]')
    for y0 in (0, G + 1):
        k.air(HX + 6, y0 + 1, HZ + 3, HX + 7, y0 + 3, HZ + 3).air(HX - 7, y0 + 1, HZ + 3, HX - 6, y0 + 3, HZ + 3)
        k.fill(HX - 6, y0 + 1, HZ - 6, HX + 5, y0 + 1, HZ - 6, 'smooth_stone').set(HX - 5, y0 + 1, HZ - 6, 'smoker[facing=south,lit=true]').set(HX - 2, y0 + 1, HZ - 6, 'water_cauldron[level=3]').set(HX + 2, y0 + 1, HZ - 6, 'barrel[facing=south]').set(HX + 3, y0 + 1, HZ - 6, 'barrel[facing=south]')
        for u in (-4, 0, 4):
            k.set(HX + u, y0 + 2, HZ - 6, ('decorated_pot', 'flower_pot', 'white_candle[candles=3,lit=true]')[(u + 4) // 4])
        k.shelves(HX + 8, y0 + 1, HZ - 2, 'west', 4, 3)
    k.set(HX + 7, G + 6, HZ - 5, BULB).set(HX - 7, G + 6, HZ + 1, BULB).set(HX + 7, 5, HZ - 5, 'lantern[hanging=true]').set(HX - 7, 5, HZ - 5, 'lantern[hanging=true]').set(HX + 3, 5, HZ + 6, 'lantern[hanging=true]')
    k.bed(HX - 7, G + 8, HZ - 4, 'north', 'red').bed(HX + 7, G + 8, HZ - 4, 'north', 'red').bed(HX + 7, G + 8, HZ + 1, 'south', 'red').soft(HX - 6, G + 8, HZ - 5, 'barrel[facing=up]').soft(HX + 6, G + 8, HZ - 5, 'barrel[facing=up]').soft(HX + 6, G + 9, HZ - 5, 'lantern')
    k.set(HX + 5, G + 2, HZ + 7, 'barrel[facing=up]').set(HX + 6, G + 2, HZ + 7, 'barrel[facing=north]').set(HX + 6, G + 3, HZ + 7, 'barrel[facing=up]')
    k.note(HX - 7, G + 2, HZ - 3, 'At Breakfast',
           'The drill came through the ceiling at ten past seven. It was a very clean hole. It took the table, the stove and the lamp and went on down.',
           'We know that drill. We sharpen it on Mondays.', facing='west')
    # Down through the hole. The kitchen under theirs is the same kitchen.
    k.ladder(HX + 4, HZ + 2, 1, G + 1, 'west', back='dark_oak_planks')
    k.loot(HX + 6, 1, HZ + 6, 'west', 'lastreading_core_store')
    k.stand(HX - 7, 1, HZ + 1, 90, 'sealsuit')
    k.fill(HX - 7, 1, HZ - 5, HX - 7, 2, HZ - 5, 'spruce_fence').set(HX - 7, 3, HZ - 5, 'hay_block[axis=y]')
    for u, v in ((-6, -3), (-6, 1), (-7, -1), (6, 2), (5, -4), (-5, 4), (0, -6)):
        k.set(HX + u, 6, HZ + v, 'spruce_slab[type=top]')
    k.note(HX + 7, 1, HZ - 3, 'Downstairs',
           'It is our kitchen. The burn on the table is there and so is the chair that squeaks.', 'There is a broom by the wall. The ceiling is full of small round dents.', facing='west')
    # The way out for whoever lives there.
    k.fill(HX + 9, 0, HZ + 4, 109, 5, HZ + 8, CORE).fill(HX + 11, 6, HZ + 4, 109, G, HZ + 8, ASH).air(HX + 9, 1, HZ + 5, 109, 3, HZ + 7).fill(HX + 9, 0, HZ + 5, 109, 0, HZ + 7, DARK).set(HX + 13, 4, HZ + 6, BULB)

    # The yard.
    k.note(30, G + 1, Z + 9, 'Core Log',
           'Down to 12, ash. Down to 20, poured grey. Down to 31, slag and stone. At 31, roof tiles. Down to 43, a house.',
           'We stopped for a day. Then the order came that the depth was our job and the house was somebody else\'s.', facing='west')
    k.note(58, G + 1, Z + 9, 'Second House',
           'Same tiles. Same table. Same burn on the table from the same pot.', 'The lamp was on in both. We looked for the switch and there was none.', facing='south')
    k.loot(76, G + 1, Z + 6, 'west', 'lastreading_core_store', 'barrel').set(76, G + 1, Z + 7, 'barrel[facing=up]').set(76, G + 2, Z + 7, 'lantern')
    for x, z in ((79, Z + 9), (79, Z - 4), (29, Z - 7), (28, Z + 11)):
        k.lamp(x, G + 1, z, 5, 'dark_oak_fence', None, 'lantern', 'polished_deepslate')
    k.fill(24, G + 1, Z + 10, 28, G + 1, Z + 14, 'spruce_planks')
    for i in range(3):
        k.fill(24 + i, G + 2 + (i % 2), Z + 11 + i, 28, G + 2 + (i % 2), Z + 11 + i, 'polished_deepslate')
    for i, (x, z, r, h) in enumerate(((5, 5, 5, 3), (28, 5, 5, 3), (28, 38, 6, 3), (4, 38, 5, 3), (45, 39, 6, 2), (70, 39, 6, 2), (82, 37, 5, 2), (104, 10, 5, 3), (60, 4, 5, 2))):
        drift(k, x, z, r, h, 'cc:ash_drift', i, y=G + 1)
    finish(k)


def draw(c):
    final_desk(c)
    siren_post(c)
    gauge_house(c)
    sunk_bunker(c)
    spare_suit(c)
    core_store(c)
