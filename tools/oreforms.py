"""The raw and refined icons of the copies' ores (Copy.ore in copykit.py). A kind such as 'gem' or 'rod' says what the thing is; its name
settles the rest: how many sides the cut has, how the crystals lean, how many bars lie in the stack and what is struck into them. So no two
ores share a drawing and one name always gives the same one. Everything is lit from the top left in five flat tones, 1 light to 5 dark."""
import hashlib
import math
import random

LIGHT = (-0.6, -0.8)
# A name whose drawing came out too close to another's, and the number that moves it along.
AGAIN = {
    'ambergris': 59, 'ashice': 59, 'backglass': 59, 'bakelite': 59, 'bandwidth': 2, 'bellmetal': 11, 'bellowstone': 8, 'bevelite': 12, 'biro_ink': 29,
    'biscuit': 8, 'blacksand_iron': 59, 'blossomgold': 1, 'boltcore': 13, 'brassorgan': 7, 'brick_bloom': 2, 'bulbglass': 1, 'bunkerlead': 59,
    'buttonite': 59, 'buttonstone': 59, 'candystone': 59, 'carbon_blue': 7, 'cartilage_opal': 4, 'chalkheart': 2, 'clicker_carry_stone': 37,
    'clicker_ninesilver': 59, 'clicker_zeroth': 59, 'clinker': 4, 'closedown_burnstone': 16, 'closedown_tubeglass': 21, 'cloudless': 13, 'crazing': 2,
    'cubic_tin': 1, 'darkslide': 59, 'dewsilver': 59, 'dewstone': 59, 'dial_tone': 43, 'doorbrass': 1, 'drip_fallwater': 59, 'drip_skinstone': 4,
    'drownstone': 1, 'emberlack': 4, 'eraser_gum': 59, 'erasure': 59, 'fallenoff_cottertin': 5, 'fallenoff_stripgold': 59, 'fallenoff_washerite': 59,
    'fare_brass': 59, 'feedstone': 2, 'final_copper': 59, 'finalorder_sandbag_clay': 11, 'finalorder_stampite': 7, 'finalorder_wrapglass': 3,
    'fireclay': 31, 'firstmetal': 2, 'fixer': 59, 'flake': 59, 'flashbulb_glaresilver': 59, 'flashbulb_popglass': 59, 'flashbulb_redeye_garnet': 59,
    'flashbulb_shadowslate': 59, 'frayed_gold': 59, 'frostcoal': 1, 'fulgur': 4, 'fulgurite': 10, 'geigerite': 59, 'ghosting': 46, 'gleam': 59,
    'goldwork': 1, 'graphene_shale': 2, 'graphite': 59, 'gravitite': 2, 'green_man': 4, 'greenglaze': 5, 'halfgold': 2, 'hearthclay': 1, 'hingeiron':
    59, 'hollowgold': 2, 'idle_brass': 2, 'idle_bucket': 13, 'idle_grease': 2, 'idle_steel': 59, 'insidebone_haemgold': 59, 'insidebone_knitglass':
    11, 'insidebone_trabecite': 59, 'kelpglass': 2, 'kettle_tin': 59, 'knobbrass': 17, 'lamp_amber': 3, 'lamplit_mantleglass': 5, 'lamplit_mothdust':
    59, 'lamplit_wickstone': 4, 'lastlight': 30, 'leaf_copper': 1, 'ledgestone': 25, 'level_salt': 49, 'lilacite': 1, 'limescale': 59,
    'lookingin_iriscopper': 59, 'lookingin_lashcoal': 5, 'lookingin_pupilblack': 59, 'lookingin_tearsalt': 59, 'lowerite': 59, 'marmalade_amber': 59,
    'meniscus': 59, 'mirrorlead': 1, 'moonsilt': 59, 'morninglass': 49, 'nightlight_hookbrass': 1, 'nightlight_plugsilver': 59,
    'nightlight_shapestone': 2, 'noisestone': 59, 'numbered_notchiron': 59, 'numbered_ordinal_tin': 59, 'numbered_surplite': 19, 'obverse': 2,
    'orbitine': 10, 'origin': 2, 'ossite': 1, 'oxblood': 6, 'patchstone': 2, 'pausestone': 59, 'perigee': 1, 'pilot_blue': 6, 'pleurite': 1,
    'polarite': 3, 'potsherd': 13, 'pressure_jade': 20, 'pulpstone': 1, 'redact': 12, 'reflectite': 59, 'remnant': 3, 'repotted_saucer_tin': 59,
    'repotted_sherdstone': 6, 'roadstud': 23, 'rootiron': 4, 'ropecoal': 2, 'rosemarrow': 2, 'sapstone': 1, 'seafront_dripiron': 59,
    'seafront_pierbrass': 1, 'seafront_rippleglass': 59, 'seafront_soakstone': 8, 'sealwax': 59, 'seamstone': 1, 'shellite': 59, 'sigmite': 59,
    'silverhalide': 59, 'sinistrite': 1, 'skybrine': 59, 'slaked_lime': 59, 'smileplease_posegold': 59, 'smileplease_shutterbrass': 59,
    'smileplease_smilestone': 33, 'smileplease_squintite': 59, 'snowglass': 59, 'spyhole_chainbrass': 2, 'spyhole_rimsilver': 59, 'staple_iron': 1,
    'staple_steel': 4, 'stepstone': 4, 'stillsilver': 57, 'stillwater': 59, 'stormglass': 4, 'sunbleach': 59, 'sunspot': 59, 'tain': 4,
    'testcard_greyscale_iron': 3, 'testcard_gridsilver': 59, 'testcard_magentine': 59, 'testcard_toneglass': 14, 'thaw': 59, 'thimble_tin': 59,
    'thresholdstone': 14, 'thunderhead': 1, 'ticket_tin': 28, 'tin_soldier': 59, 'twinsilver': 1, 'underbed_bedspring': 4, 'underbed_dustlode': 59,
    'underbed_lostling': 7, 'underbed_slatiron': 59, 'underlight': 9, 'undersigned_endmark': 59, 'undersigned_fibrestone': 21, 'undersigned_inkrun':
    6, 'undersigned_loopgold': 2, 'unlit_hearsilver': 9, 'unlit_hushgold': 59, 'unlit_murmurite': 59, 'upfall': 2, 'walkersteel': 59, 'waxstone': 1,
    'whitelye': 59, 'windlass_iron': 59,
}


class Art:
    """Sixteen by sixteen pixels, each a tone and what it is made of: '' for the ore or 'r' for the rock it came in."""

    def __init__(self):
        self.px = {}

    def lay(self, shape, of=''):
        """Puts a shape {(x, y): tone} on top of what is there and darkens the pixels it covers the edge of, so parts stay apart."""
        shape = {at: tone for at, tone in shape.items() if 1 <= at[0] <= 14 and 1 <= at[1] <= 14}
        for x, y in shape:
            for at in ((x + 1, y), (x, y + 1)):
                if at in self.px and at not in shape:
                    self.px[at] = (min(5, self.px[at][0] + 2), self.px[at][1])
        for at, tone in shape.items():
            self.px[at] = (max(1, min(5, tone)), of)
        return self

    def rows(self):
        return [''.join('.' if (x, y) not in self.px else ('12345' if not self.px[x, y][1] else 'abcde')[self.px[x, y][0] - 1] for x in range(16)) for y in range(16)]


def _tone(nx, ny):
    """The tone of a face that looks this way."""
    length = math.hypot(nx, ny) or 1
    return round(3 - 2 * (nx * LIGHT[0] + ny * LIGHT[1]) / length)


def _inside(points, x, y):
    hit = False
    for i, (ax, ay) in enumerate(points):
        bx, by = points[i - 1]
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            hit = not hit
    return hit


def _fill(points, tone):
    return {(x, y): tone for y in range(16) for x in range(16) if _inside(points, x + 0.5, y + 0.5)}


def _ngon(cx, cy, rx, ry, n, turn=0.0, dent=None):
    out = []
    for i in range(n * (2 if dent else 1)):
        a = turn + math.tau * i / (n * (2 if dent else 1))
        k = dent if dent and i % 2 else 1
        out.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    return out


def cut(points, table, flat=2, lift=(0.0, 0.0)):
    """A cut stone or a plate: a flat top and one facet for each side, each lit by where it faces."""
    cx, cy = (sum(p[i] for p in points) / len(points) for i in (0, 1))
    top = [(cx + lift[0] + (x - cx) * table, cy + lift[1] + (y - cy) * table) for x, y in points]
    out = _fill(points, 3)
    for i in range(len(points)):
        a, b = points[i - 1], points[i]
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        nx, ny = b[1] - a[1], a[0] - b[0]
        if nx * mx + ny * my < 0:
            nx, ny = -nx, -ny
        for at in _fill([a, b, top[i], top[i - 1]], 0):
            if at in out:
                out[at] = _tone(nx, ny)
    out.update({at: flat for at in _fill(top, flat) if at in out})
    return out


def crystal(bx, by, angle, length, half, cap=2.5, flat=False):
    """A prism standing on (bx, by) and leaning: three long faces and a point."""
    dx, dy = math.sin(angle), -math.cos(angle)
    out = {}
    for y in range(16):
        for x in range(16):
            px, py = x + 0.5 - bx, y + 0.5 - by
            u, v = px * dx + py * dy, px * -dy + py * dx
            wide = half if u < length - cap else half * (length - u) / cap
            if 0 <= u <= length and abs(v) <= (half if flat else wide):
                side = -1 if v < -half * 0.3 else 1 if v > half * 0.4 else 0
                tone = _tone(-dy * side, dx * side) if side else 2
                out[x, y] = max(1, tone - 1) if u > length - cap else tone
    return out


def ball(cx, cy, rx, ry):
    out = {}
    for y in range(16):
        for x in range(16):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if u * u + v * v <= 1:
                k = u * LIGHT[0] + v * LIGHT[1]
                out[x, y] = 1 if k > 0.55 else 2 if k > 0.15 else 3 if k > -0.3 else 4 if k > -0.7 else 5
    return out


def box(x, y, wide, deep, high):
    """A block seen from a corner. (x, y) is the near bottom corner."""
    a, b, c, d = (x, y - high), (x - wide, y - high - wide / 2), (x + deep, y - high - deep / 2), (x + deep - wide, y - high - (wide + deep) / 2)
    out = _fill([a, b, (x - wide, y - wide / 2), (x, y)], 3)
    out.update(_fill([a, c, (x + deep, y - deep / 2), (x, y)], 4))
    out.update(_fill([a, b, d, c], 2))
    rim = [at for at in out if out[at] == 2 and (out.get((at[0], at[1] + 1)) in (3, 4))]
    out.update({at: 1 for at in rim})
    return out


def ring(cx, cy, r, hole, teeth=0, squash=1.0):
    out = {}
    for y in range(16):
        for x in range(16):
            u, v = x + 0.5 - cx, (y + 0.5 - cy) / squash
            far, a = math.hypot(u, v), math.atan2(v, u)
            edge = r - (1.3 if teeth and math.sin(a * teeth) < 0 else 0)
            if hole <= far <= edge:
                middle = (hole + edge) / 2
                out[x, y] = _tone(u, v) if far > middle else _tone(-u, -v)
    return out


MARKS = {
    'none': [], 'dot': [(0, 0), (1, 0), (0, 1), (1, 1)], 'bar': [(-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0)], 'cross': [(0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-1, 0), (1, 0)],
    'two': [(-2, -1), (-1, -1), (0, -1), (1, -1), (-1, 1), (0, 1), (1, 1), (2, 1)], 'vee': [(-2, -1), (-1, 0), (0, 1), (1, 0), (2, -1)],
    'eye': [(-1, -1), (0, -1), (1, -1), (-2, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 0)], 'nick': [(-2, 1), (-1, 0), (0, -1), (1, -2)], 'pips': [(-2, -1), (0, 0), (2, 1)],
    'square': [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)],
}


def strike(shape, mark, cx, cy, steps=2):
    """Strikes a mark into a flat face."""
    for x, y in MARKS[mark]:
        at = int(cx) + x, int(cy) + y
        if at in shape:
            shape[at] = min(5, shape[at] + steps)
    return shape


def _pick(r, *what):
    return what[r.randrange(len(what))]


def _ingot(art, r):
    bars, mark = _pick(r, 1, 1, 2, 3), _pick(r, *MARKS)
    wide, deep, high = r.uniform(3.5, 7), r.uniform(4, 7), r.uniform(2, 4.4)
    if bars == 1:
        art.lay(strike(box(8 + (wide - deep) / 2, 13.5, wide, deep, high + 1), mark, 8, 13.5 - high - 1 - (wide + deep) / 4, 1))
    else:
        spots = [(5.2, 13.2), (10.6, 14.2), (8.2, 9.2)] if r.random() < 0.6 else [(8, 14.4), (8.4, 10.4), (7.6, 6.6)]
        for x, y in spots[:bars] if bars == 3 else (spots[0], spots[2]):
            art.lay(box(x, y, min(wide, 4.2), min(deep, 4.6), min(high, 2.6)))


def _gem(art, r):
    n, look = _pick(r, 4, 5, 6, 6, 7, 8), _pick(r, 'even', 'tall', 'wide', 'drop', 'pair', 'pear')
    turn = r.uniform(0, math.tau)
    rx, ry = {'even': (6.6, 6.6), 'tall': (4.4, 7), 'wide': (7, 4.8)}.get(look, (6, 6.6))
    if look == 'pair':
        art.lay(cut(_ngon(10.4, 5.2, 3.9, 4.2, n, turn), r.uniform(0.3, 0.55)))
        art.lay(cut(_ngon(6, 10, 4.9, 4.7, _pick(r, 4, 5, 6), turn + 1), r.uniform(0.4, 0.6)))
        return
    points = _ngon(8, 8, rx, ry, n, turn)
    if look in ('drop', 'pear'):
        low = r.uniform(2.5, 5)
        points = [(8 - low, 2), (8 + low, 2), (14.3, 5 + r.random() * 2), (8 + r.uniform(-1, 1), 14.8), (1.7, 5 + r.random() * 2)]
        if look == 'pear':
            points = [(x, 16.4 - y) for x, y in points]
    art.lay(cut(points, r.uniform(0.35, 0.65), 2, (0, r.uniform(-1.4, 0.4))))


def _bead(art, r):
    look = _pick(r, 1, 2, 3, 4, 5)
    spots = {1: [(8, 8, 6.2)], 2: [(10.6, 5.4, 3.7), (5.6, 10, 4.6)], 3: [(8.2, 4.6, 3.2), (4.8, 10.6, 3.6), (11.2, 10.8, 3.4)], 4: [(5, 5, 3), (11, 5.4, 2.6), (4.8, 11.2, 2.6), (11, 11, 3.4)],
             5: [(3.8, 11.6, 2.2), (7, 8.4, 2.8), (11, 5, 3.4)]}[look]
    for x, y, size in spots:
        size *= r.uniform(0.88, 1.06)
        art.lay(ball(x + r.uniform(-0.7, 0.7), y + r.uniform(-0.7, 0.7), size, size * r.uniform(0.82, 1.05)))
    if look == 1:
        bands, slope = _pick(r, (), (7, 8), (5, 9), (6,), (4, 7, 10)), r.uniform(-0.8, 0.8)
        for (x, y), (tone, of) in list(art.px.items()):
            if round(y + (x - 8) * slope) in bands:
                art.px[x, y] = (min(5, tone + 1), of)


def _plate(art, r):
    n, mark = _pick(r, 3, 4, 4, 5, 6, 8), _pick(r, *MARKS)
    shape = cut(_ngon(8, 8, 7.2, r.uniform(5, 7.2), n, r.uniform(0, math.tau), _pick(r, None, None, 0.8)), r.uniform(0.68, 0.84))
    strike(shape, mark, 8, 8)
    if r.random() < 0.4:
        for x, y in ((5, 5), (10, 5), (5, 10), (10, 10)):
            if (x, y) in shape:
                shape[x, y] = 5
    art.lay(shape)


def _coil(art, r):
    turns, wide, squash = _pick(r, 3, 4, 5), r.uniform(3.8, 6.4), r.uniform(0.35, 0.6)
    lean = r.uniform(-0.7, 0.7)
    for i in range(turns):
        t = i / (turns - 1) - 0.5
        art.lay(ring(8 + lean * t * 6, 8 - t * 8.4, wide * (1 - r.random() * 0.12), wide * 0.55, 0, squash))


def _drop(art, r):
    drops = _pick(r, 1, 1, 2, 3)
    for i in range(drops):
        size = {1: 5, 2: 3.6, 3: 2.9}[drops] * r.uniform(0.86, 1.08)
        x, y = {1: [(8, 9.2)], 2: [(10.6, 6.2), (5.4, 10.4)], 3: [(8.2, 4.8), (4.4, 10.8), (11.6, 10.6)]}[drops][i]
        tip = r.uniform(-2.5, 2.5) / drops
        shape = _fill([(x - size * 0.93, y - size * 0.3), (x + tip, y - size * r.uniform(1.6, 2.1)), (x + size * 0.93, y - size * 0.3)], 2)
        shape = {at: (2 if at[0] < x else 3) for at in shape}
        shape.update(ball(x, y, size, size))
        art.lay(shape)


def _cube(art, r):
    look = _pick(r, 1, 1, 2, 3)
    if look == 1:
        side = r.uniform(4.6, 6.6)
        shape = box(8 + r.uniform(-0.8, 0.8), 14.6, side, r.uniform(4.6, 6.6), r.uniform(3.6, 7))
        art.lay(shape)
        return
    for x, y in [(10.4, 9.6), (5.4, 12), (10, 14.6)][:look]:
        size = r.uniform(2.8, 4.4)
        art.lay(box(x + r.uniform(-0.6, 0.6), y, size, r.uniform(2.8, 4.2), r.uniform(2.6, 4.6)))


def _shard(art, r):
    many = _pick(r, 1, 2, 3, 4)
    lean = r.uniform(-0.35, 0.35) if many > 1 else _pick(r, -1, 1) * r.uniform(0.35, 0.8)
    for i in sorted(range(many), key=lambda i: -abs(i - (many - 1) / 2)):
        side = i - (many - 1) / 2
        art.lay(crystal(8 + side * 2.3 - lean * 7, 14.6, lean + side * r.uniform(0.18, 0.42), r.uniform(8, 13.5) - abs(side) * 2.4, r.uniform(1.5, 2.7) + (many == 1) * 0.9, r.uniform(2, 4.5)))


def _disc(art, r):
    look = _pick(r, 'ring', 'gear', 'coin', 'pair', 'stack')
    if look == 'coin':
        shape = ring(8, 8, 6.6, 4.8, _pick(r, 0, 12))
        shape.update({at: 2 for at in ball(8, 8, 4.8, 4.8)})
        art.lay(strike(shape, _pick(r, *[m for m in MARKS if m != 'none']), 7.5, 7.5))
    elif look == 'pair':
        art.lay(ring(10.2, 5.8, 4.4, r.uniform(1.4, 2.6))).lay(ring(5.8, 10, 4.6, r.uniform(1.4, 2.8)))
    elif look == 'stack':
        for i in range(_pick(r, 3, 4)):
            shape = ball(8 + r.uniform(-1, 1), 12.4 - i * 2.6, 5.8, 2.8)
            art.lay({at: 2 for at in shape} | {at: 4 for at in shape if (at[0], at[1] + 1) not in shape} | {at: 1 for at in shape if (at[0], at[1] - 1) not in shape})
    else:
        art.lay(ring(8, 8, 6.7, r.uniform(1.6, 4.2), _pick(r, 6, 7, 8, 9) if look == 'gear' else 0, r.uniform(0.75, 1)))


def _star(art, r):
    n = _pick(r, 3, 4, 5, 6, 8)
    art.lay(cut(_ngon(8, 8, 7.4, 7.4, n, r.uniform(0, math.tau), r.uniform(0.34, 0.6)), r.uniform(0.25, 0.5), 1))


def _rod(art, r):
    many, lean = _pick(r, 1, 1, 2, 3), _pick(r, -1, 1) * r.uniform(0.2, 1.1)
    for i in range(many):
        side = (i - (many - 1) / 2) * r.uniform(3, 4)
        turn = lean if r.random() < 0.7 else -lean
        art.lay(crystal(8 - math.sin(turn) * 7 + side, 8 + math.cos(turn) * 7, turn, 14, r.uniform(1.1, 1.7) + (many == 1) * 0.8, 1.6, True))


def _leaf(art, r):
    lean, wide = _pick(r, -1, 1) * r.uniform(0.1, 0.9), r.uniform(2.6, 4.6)
    many = _pick(r, 1, 1, 2)
    for i in range(many):
        turn = lean + i * _pick(r, -1, 1) * 1.1
        dx, dy = math.sin(turn), -math.cos(turn)
        out, vein = {}, r.randrange(2, 4)
        for y in range(16):
            for x in range(16):
                px, py = x + 0.5 - 8 + dx * 7, y + 0.5 - 8 + dy * 7
                u, v = px * dx + py * dy, px * -dy + py * dx
                if 0 <= u <= 14 and abs(v) <= wide / (1 + i * 0.4) * math.sin(math.pi * min(1, u / 14)) ** 0.8:
                    out[x, y] = 4 if abs(v) < 0.5 else (2 if v * -dy * LIGHT[0] + v * dx * LIGHT[1] > 0 else 3) + (int(u + abs(v)) % vein == 0) * (1 if vein == 3 else 0)
        art.lay(out)


PURE = {'ingot': _ingot, 'gem': _gem, 'bead': _bead, 'plate': _plate, 'coil': _coil, 'drop': _drop, 'cube': _cube, 'shard': _shard, 'disc': _disc, 'star': _star, 'rod': _rod, 'leaf': _leaf}


def _rock(art, r, size=1.0):
    """A broken piece of the rock the ore sat in."""
    n = r.randrange(5, 8)
    points = [(8 + math.cos(math.tau * i / n + 0.4) * 6.8 * size * r.uniform(0.78, 1.05), 9 + math.sin(math.tau * i / n + 0.4) * 5.8 * size * r.uniform(0.78, 1.05)) for i in range(n)]
    art.lay(cut(points, r.uniform(0.4, 0.6), 2, (0, -1)), 'r')


def _raw(kind, art, r):
    if kind in ('lump', 'crust', 'twins'):
        _rock(art, r)
        many = {'lump': 1, 'twins': 2, 'crust': 4}[kind] + r.randrange(2)
        for _ in range(many):
            size = {'lump': 3.6, 'twins': 2.7, 'crust': 1.9}[kind] * r.uniform(0.8, 1.1)
            art.lay(cut(_ngon(r.uniform(4.6, 11.4), r.uniform(4.8, 10.6), size, size * 0.9, r.randrange(4, 7), r.uniform(0, 6)), 0.5, _pick(r, 1, 2)))
    elif kind == 'shards':
        _rock(art, r, 0.85)
        many = r.randrange(2, 5)
        for i in range(many):
            art.lay(crystal(8 + (i - (many - 1) / 2) * 2.4, 11.5 + r.uniform(-1, 1), (i - (many - 1) / 2) * 0.36 + r.uniform(-0.2, 0.2), r.uniform(6, 10.5), r.uniform(1.1, 1.8), 2.4))
    elif kind == 'beads':
        _rock(art, r, 0.9)
        for _ in range(r.randrange(3, 6)):
            size = r.uniform(1.4, 2.7)
            art.lay(ball(r.uniform(3.8, 12), r.uniform(3.8, 11.6), size, size))
    elif kind == 'flakes':
        for _ in range(r.randrange(4, 7)):
            art.lay(cut(_ngon(r.uniform(3.6, 12.2), r.uniform(3.6, 12.2), r.uniform(2, 3.6), r.uniform(1.4, 2.4), r.randrange(3, 6), r.uniform(0, 6)), 0.5, _pick(r, 1, 2, 3)))
        art.lay(cut(_ngon(r.uniform(6, 10), r.uniform(9, 12), 2.6, 2.1, 5, r.random()), 0.5), 'r')
    elif kind == 'block':
        art.lay(cut(_ngon(9, 10.6, 5.6, 4, r.randrange(5, 8), r.random()), 0.5), 'r')
        art.lay(box(r.uniform(6.6, 8.6), r.uniform(10.6, 12.4), r.uniform(3.4, 5), r.uniform(3.4, 5), r.uniform(3, 5)))
    else:
        _rock(art, r, 0.8)
        for i in range(r.randrange(1, 3)):
            size = r.uniform(3.4, 4.8) - i
            art.lay(ring(r.uniform(5.5, 10) + i, r.uniform(5.4, 8.6) + i, size, size - r.uniform(1.6, 2.2), 0, r.uniform(0.7, 1)))


def rows(name, kind, raw=False):
    """The drawing for one ore: sixteen rows, 1 to 5 the ore and a to e the rock."""
    r = random.Random(int(hashlib.md5(('%s|%s|%s' % (name, raw, AGAIN.get(name, 0))).encode()).hexdigest()[:12], 16))
    art = Art()
    if raw:
        _raw(kind, art, r)
    else:
        PURE[kind](art, r)
    return art.rows()
