"""Angling (AnglingGear.java): the fish that have an item of their own, then tackle and traps. Every fish has a drawing of
its own, facing left. The odd ones of the deep copies are the bodies of real ones done wrong."""

from flat import icon, ramp, rgb

_BLACK = (10, 16, 32)


def _mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _hex(c):
    return '%02X%02X%02X' % c


def tones(name, base):
    """A five tone ramp from one colour: light, lit, mid, shade and an outline."""
    c = rgb(base)
    ramp(name, _hex(_mix(c, (255, 255, 255), 0.6)), _hex(_mix(c, (255, 255, 255), 0.28)), _hex(c), _hex(_mix(c, _BLACK, 0.4)), _hex(_mix(c, _BLACK, 0.78)))


# One drawing a fish, facing left: the row it starts on and the rows. WLMD is the body from light to dark, x, f, F and g the
# accent (lit, mid, shade, light) and k the eye. Short rows are clear to the right.
BODIES = {
    'herring': (4, '''
.......ff
...DDDDDDD....f
.DDDDDDDDDDD.ff
DkMMMMMMMMMMff
.LLWLWLWLWLLff
..WWWWWWWWW..ff
......f.f.....f
'''),
    'mackerel': (4, '''
.....f....f
...DxDxDxDx.f..f
.DDxDxDxDxDxD.ff
DkMMMMMMMMMMMff
.LLLLLLLLLLLL.ff
...WWWWWWW.f...f
......f
'''),
    'tuna': (2, '''
......ff
.......f......f
....DDDDDD...ff
..DDDDDDDDDD.f
.DDDMMMMMMMMff
DkMMMMMMMMMMMf
.LLLffMMMLLLff
..LLLfWWWWW..f
....WWWWW....ff
.......f......f
......ff
'''),
    'swordfish': (3, '''
.......f
......ff.......f
.....fff......f
.....DDDDDDD.ff
....DDDDDDDDDf
xxxxxkMMMMMMMf
....LLLLLLLL.ff
.....WWWW.....f
......f........f
'''),
    'sturgeon': (4, '''
..............f
....x.x.x.x..ff
...DDDDDDDDDDff
.DDkMMMMMMMMMf
DDLLxLxLxLxLLf
..LWWWWWWWWW.ff
..f.f...f...f
'''),
    'sea_bass': (3, '''
....f.f.f
....fffff.ff
...DDDDDDDDff.f
..DDDDDDDDDD.ff
.DkMMMMMMMMMMff
WWLLMMMMMMMMMf
.MMLxLxLxLxLLff
..WWLLLLLLL..ff
....WWWWW.....f
.....f..ff
'''),
    'tench': (3, '''
......ffff
....DDDDDDD
..DDDDDDDDDD.ff
.DDMMMMMMMMMfff
.kMMMMMMMMMMfff
DLMMMMMMMMMMfff
.fLLLLLLLLLLfff
...LLWWWWLL.ff
....ff....ff
....f.....f
'''),
    'grouper': (2, '''
.....ffffff
....DDDDDDDff
...DDxDDDxDDf
..DDDMMMMMMDD.f
.DkMMxMMxMMMMff
DMMMMMMMMMMMMff
W..LMMxMMxMMMff
LLWLLffMMMMM.ff
.LLWLLfLLLL...f
...WWWWWWff
......f..f
'''),
    'perch': (2, '''
......f.f
.....fffff
....DDxDDxD
...DDDxDDxDD..f
..DkMMxMMxMMxff
.DMMMMxMMxMMxf
..LLLMxMMxMLxff
...LLLxLLxL...f
....WWWWWW
.....f..ff
'''),
    'carp': (3, '''
......fffff
....DDDDDDDf
..DDDMDMDMDD.ff
.DkMMDMDMDMDMff
DMMMMMDMDMDMMf
.LLLMDMDMDMMMff
.f.LLLLLLLLL.ff
....WWWWWWW
.....ff...f
'''),
    'koi': (1, '''
......LLLL
.....kLLLLk
.....LxxLLM
..ff.LxxLLM.ff
.fff.LLLxxM.fff
..f..LLxxxM..f
.....LLLxMM
......LxxM
......LLLM
.......LM
......gfff
.....gf.fff
....gf...ff
'''),
    'brown_trout': (4, '''
.....fff...f
...DDDDDDDDDD
..DDxDDxDDxDDff
.DkMMxMMxMMxMff
.MLLMMMxMMxMMff
..WLLLLLLLLL.ff
....ffWWW.ff
'''),
    'rainbow_trout': (3, '''
......fff
.....DDDDDD
...DDDDDDDDDD
..DkMMMMMMMDDD
.DMxxxxxxxMMDDf
.LLLLLLLxxxxMff
..WW.WWWLLxxfff
....ff..WWLff.f
..........f
'''),
    'arctic_char': (3, '''
......ff
....DDDDDD..f
..DDDDDDDDDDD.f
.DkDMMMMMMMMMff
DDMMMWMWMWMMMf
.f.xxxxxxxxxxff
DDxxxxxxxxx...f
....ffg..ffg
'''),
    'catfish': (4, '''
......f
.....ff.....f
..DDDDDDDDD.ff
.DDDMMMMMMMMMff
DkDMMMMMMMMMMff
DDLLLLLLLLLL.ff
ffWWWWWW.ff...f
f.f.ff
.f..f
'''),
    'silt_eel': (3, '''
.DDD
DkMMD
LLLMMD.....DDD
..LLMMD...DMMMf
...LLMMD.DMMLMMf
....LLMMDMMLLLMf
.....LLMMMLL.Lff
......LLLLW...f
'''),
    'squall_eel': (2, '''
DDDD
kMMMD......x
LLLxMDDD..x
..WLLxxMD
.x...LLxMD
x....DDMxMDDD
....DMMLLMxxMD
....LxML..LLxMD
.....LxMD...LMMf
......LLL....xxf
'''),
    'oarfish': (2, '''
f.f
.fff
DDDff
kMMDff.....ff
LLMMDff..ffDDf
.WLLMMDffDDMMDf
...WLLMMDMMLLMD
....WLLLLLLW.LMf
.......WWW....Lf
...............f
'''),
    'cave_loach': (5, '''
......ff
..DDDDDDDDD..ff
.kMMxxMMxxMMMff
DMMMxxMMxxMMMff
ffLLLLLLLLL..ff
f.f.ff...ff
'''),
    'olm': (3, '''
..f
.ff
..ffDDDD
.LMfMMMMDD
LMMMfMMMMMDD
LLLf.LLMMMMMD
....LLLLLLMMMDD
....L.....LLMMM
...LL......L..MM
...........LL..M
'''),
    'piranha': (2, '''
.....fff
....DDDDDD
..DDDDDDDDD...f
.DDDMMMMMMMD.ff
.DkMMMMMMMMMfff
.MMMMMMMMMMMff
MWgWxxMMMMMMfff
xMWgxxxMMMMM.ff
xxxxxxxxxxx...f
..xxxxxxxx
.....fff
'''),
    'pike': (5, '''
..........fff
...DDDDDDDDDDf.f
DDDkMMxMMxMMDDff
MMMMMxMMxMMxMMf
DLLLLLLLLLLLLLff
...WWWWWWW.ff..f
....f.....ff
'''),
    'arapaima': (4, '''
........fffff
DDDDDDDDDDDDfff
kMMMDMDMDxMxMfff
MMMDMDMDMxMxxfff
.LLLLLLLLxLxxfff
..WWWWWWWWWLfff
...ff...fffff
'''),
    'flounder': (3, '''
....ffffff
..ffDDDDDDff
.fDDMMxMMMDDf
.DkMMMMMxMMDDf
DMMMkMMMMMMMMDff
LMMMMxMMxMMMMDff
.LLMMMMMMMMMLf
.fLLMxMMMxLLf
..ffLLLLLLff
....ffffff
'''),
    'halibut': (3, '''
.......ff
.....ffDDff
...ffDDDDDDff
.DkDDMMxMMMDDf.f
DMkMMMMMMxMMMDff
W.LLMxMMMMMMLf.f
...ffLLLMLLff
.....ffLLff
.......ff
'''),
    'ray': (1, '''
.......DD
......DMMD
.....DkMMkD
...DDMMMMMMDD
.DDMMMMMMMMMMDD
DMMLLMMMMMMLLMMD
.LL.LLMMMMLL.LL
.....LLMMLL
......LMML
......fMMf
.......f
.......f
........f
........f
'''),
    'manta': (3, '''
.....f....f
.....DM..MD
....DMMDDMMD
..DDMkggggkMDD
DDMMMggggggMMMDD
DMMLLgFggFgLLMMD
DL..LggggggL..LD
L....LLggLL....L
.......FF
.......F
......F
'''),
    'rock_crab': (2, '''
.ff..........ff
ffFf........fFff
ff.f........f.ff
.fff.k.DD.k.fff
..ff.DDDDDD.ff
...DDLMMMMLDD
..DLLMMxxMMMMD
..DMMMxMMxMMMD
.f.DMMMMMMMMD.f
f.f.DDDDDDDD.f.f
..f.f.f..f.f.f
.f..f......f..f
'''),
    'spider_crab': (2, '''
.f...........f
f.f...k.k...f.f
f..f..DLD..f..f
....fDLMDDf
.ff..DLMMD..ff
f..ffDMxMDff..f
f....DxMMD....f
...ffDMMMDff
..f..DDDDD..f
.f...........f
.f...........f
'''),
    'lobster': (0, '''
.ff..f....f..ff
fFff.f....f.ffFf
ff.f..f..f..f.ff
fff...kDDk..fff
.ff..DLMMD..ff
..ff.DLMMD.ff
...ffDLMMDff
....fDMMMDf
...f.DLMMD.f
..f.fDDDDDf.f
.....DLMMD
....f.DDDD.f
......DLMD
.....fffff
....ff.f.ff
'''),
    'gleamfin': (4, '''
......ff
....DDDDDDD...f
..DDDDDDDDDD.ff
.DgkDMMMMMMMMf
.DkkMMgMMgMMMff
..LLLLLLLLL...f
...gLgLgLg
.....ff.ff
'''),
    'anglerfish': (1, '''
..ggg
..gggf
...g..f
.......fDDD
.....DDDDDDD
....DDDMMMMDD.f
...DDkMMMMMMDff
..g.gMMMMMMMMff
..kkkgMMMMMMMff
..g.gkMMMMMMDff
..LLLLLMMMMD..f
...LLLLLLLD
.....DDDD
'''),
    'parrotfish': (3, '''
......fffff
....DDDDDDDf
..DDDxDDxDDD.ff
.DkMMMxMMxMMxff
ggMMMxMMxMMxMf
gFMMMMxMMxMMxff
.gLLLxLLxLLx.ff
...LLLLLLLL
.....ffffff
'''),
    'lionfish': (1, '''
....f.f.f.f
....f.f.f.f.f
..f.fgfgfgf.f
...fDxDxDxDf
f.DDDxDxDxDDfff
.fDkMxMxMxMMf.f
..MMMxMxMxMMfff
.f.LLxLxLxLLf.f
f.f.WWWWWW.fff
..f.f.f.f.f
.f..f.f..f
....f..f
'''),
    'glass_icefish': (5, '''
......ff.fffff
...WWWWWWWWWW.f
LLkWfWfWfWfWWff
WWWWffffffffffff
LLWWfWfWfWfWWff
...LLLLLLLLL..f
....ff..ffff
'''),
    'blind_cavefish': (4, '''
.....fff
...DDDDDDD
..DDMMMMMMD..ff
.DFFMMMMMMMMfff
.MMMMMMMMMMMff
..LLLLLLLLL.fff
...WWWWWW....ff
.....f.ff
'''),
    'cod': (3, '''
....ff.ff.ff
...DDDDDDDDDD
..DDDMMMMMMMMff
.DkMMMMMMMMMMff
MMMMxxxxxxxxMff
.LLLLLLLLLLL.ff
.f.WWWWWWW
......ff.ff
'''),
    'the_fish': (3, '''
....DDDDDD....f
..DDMMMMMMDD.ff
.DMMMMMxMMMMfff
.MkkMMMxMMMMxff
DMkkMMMMxMMMxff
.MMMMMMMxMMMxff
.LFMMMMxMMMMfff
..LFFLLLLLL..ff
....WWWWWW....f
'''),
    'minnow': (2, '''
..DDDD.f
.kMxxMff
..WWW..f
.
.......DDDD.f
......kMxxMff
.......WWW..f
.
...DDDD.f
..kMxxMff
...WWW..f
'''),
}


def _rows(body):
    top, text = BODIES[body]
    rows = ['.' * 16] * top + [line.ljust(16, '.') for line in text.split()]
    return rows + ['.' * 16] * (16 - len(rows))


BODY = 'WLMD'
SPOTS = [(5, 5), (8, 6), (10, 5), (6, 7), (9, 8), (11, 7), (4, 8), (7, 9)]


def _put(rows, points, char, only=BODY):
    grid = [list(r) for r in rows]
    for x, y in points:
        if 0 <= y < 16 and 0 <= x < 16 and grid[y][x] in only:
            grid[y][x] = char
    return [''.join(r) for r in grid]


def _style(rows, style):
    if style == 'spots':
        return _put(rows, SPOTS, 'x')
    return rows


def _shift(rows, dx, dy, char='x'):
    out = [['.'] * 16 for _ in range(16)]
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.' and 0 <= x + dx < 16 and 0 <= y + dy < 16:
                out[y + dy][x + dx] = char
    return out


def _odd(rows, style):
    if style == 'double':
        ghost = _shift(rows, 2, 2)
        return [''.join(rows[y][x] if rows[y][x] != '.' else ghost[y][x] for x in range(16)) for y in range(16)]
    if style == 'echo':
        ghost = _shift(rows, -2, 0)
        return [''.join(rows[y][x] if rows[y][x] != '.' else ghost[y][x] for x in range(16)) for y in range(16)]
    if style == 'hollow':
        return _put(rows, [(x, y) for x in range(5, 11) for y in range(6, 9)], '.', 'WLMDfk')
    if style == 'split':
        return _put(rows, [(x, y) for x in range(9, 16) for y in range(16)], 'x', 'WLMDf')
    if style == 'block':
        return _put(rows, [(x, y) for x in range(5, 11) for y in (7, 8)], 'x', 'WLMDk')
    if style == 'flip':
        return [r[::-1] for r in rows]
    return rows


def fish(name, base, accent, body=None, style=None):
    body = body or name
    tones('fz_' + name, base)
    tones('fz_' + name + '_a', accent)
    rows = _odd(_style(_rows(body), style), style)
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), name
    spec = 'WLMD=fz_%s x=fz_%s_a:1 fF=fz_%s_a:2 g=fz_%s_a:0 k=101828' % (name, name, name, name)
    icon(name, spec, rows, outline=True)


fish('river_minnow', '9FB4BE', '4E6270', 'minnow')
fish('perch', '9AB04A', '3A4A1E')
fish('carp', 'C89A4A', '8A5A24')
fish('tench', '5E8A52', '2E4A2E')
fish('brown_trout', 'A47A4A', '3A2A1A')
fish('rainbow_trout', '9AB8C8', 'E85A7A')
fish('catfish', '6A6A72', '2A2A30')
fish('silt_eel', '5A5A3A', '3A3A24')
fish('piranha', '6A7A8A', 'D84A32')
fish('pike', '6E8A4A', 'D6D07A')
fish('arapaima', '7A5A4A', 'C8382E')
fish('sturgeon', '7A8290', '4A5058')
fish('herring', 'B8C8D4', '5A6E86')
fish('mackerel', '4A7AA0', '1A2E48')
fish('flounder', 'B49A6A', '6A5A38')
fish('rock_crab', 'C8683A', '8A3A22')
fish('sea_bass', '8C98A2', '3E4A58')
fish('ray', '8A8EA0', '3E4252')
fish('lobster', '3A4E8A', 'D8603A')
fish('tuna', '3E5A8A', 'C8CCD8')
fish('gleamfin', '3A4A6A', '7AF0E8')
fish('spider_crab', 'D8884A', '8A4A2A')
fish('anglerfish', '3A3040', 'F0E070')
fish('swordfish', '5A7AA8', 'B8C0CC')
fish('oarfish', 'B8C4D0', 'D83A3A')
fish('parrotfish', '3AB8A8', 'E85A9A')
fish('lionfish', 'B84A32', 'F0E8D0')
fish('grouper', '7A6A52', '3A3228')
fish('manta', '3A4258', 'E8ECF0')
fish('arctic_char', '6A8AA8', 'E8683A')
fish('glass_icefish', 'C8E8F0', '7AB8D0')
fish('halibut', '8A8060', '4A4430')
fish('cave_loach', 'D8C8B8', '9A8A7A')
fish('blind_cavefish', 'F0D8D0', 'C89A9A')
fish('olm', 'EBCFC4', 'C85A5A')
fish('squall_eel', '3A4A6A', 'F0E85A')
fish('twinned_perch', '9AB04A', '3A4A1E', 'perch', 'double')
fish('static_trout', '9AB8C8', '8AF0FF', 'brown_trout', 'spots')
fish('hollow_herring', 'B8C8D4', '5A6E86', 'herring', 'hollow')
fish('reversed_carp', 'C89A4A', '5A3A9A', 'carp', 'flip')
fish('unfinished_bass', '8C98A2', 'C8D0D8', 'sea_bass', 'split')
fish('overexposed_cod', 'F4F2E8', 'FFFFFF', 'cod')
fish('placeholder_pike', '8A8A8A', 'D8D8D8', 'pike', 'block')
fish('echo_eel', '5A4A8A', 'B8A8F0', 'silt_eel', 'echo')
fish('the_fish', '8AB8E0', 'E8C84A')
fish('mint_koi', 'A8F0C8', 'F8F0A8', 'koi')


class Canvas:
    """A 16 by 16 grid of characters with a few drawing helpers, so tackle is drawn from shapes and not typed out."""

    def __init__(self):
        self.g = [['.'] * 16 for _ in range(16)]

    def px(self, x, y, c):
        if 0 <= x < 16 and 0 <= y < 16:
            self.g[y][x] = c
        return self

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy
        return self

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)
        return self

    def disc(self, cx, cy, rx, ry, tones='WLMD'):
        """A lit ellipse: light at the upper left, dark at the lower right."""
        for y in range(16):
            for x in range(16):
                u, v = (x - cx) / rx, (y - cy) / ry
                if u * u + v * v <= 1.0:
                    k = (u + v) / 2
                    self.px(x, y, tones[0] if k < -0.45 else tones[1] if k < 0.0 else tones[2] if k < 0.5 else tones[3])
        return self

    def rows(self):
        return [''.join(r) for r in self.g]


def part(name, canvas, spec):
    icon(name, spec, canvas.rows(), outline=True)


def hook_icon(name, base, accent, kind):
    tones('fz_' + name, base)
    tones('fz_' + name + '_a', accent)
    c = Canvas()
    big = kind == 'gaff'
    top = 2 if big else 1
    if big:
        c.line(9, 1, 9, 5, 'x')
    else:
        c.px(8, 1, 'W').px(9, 1, 'W').px(10, 2, 'L').px(8, 3, 'L').px(9, 3, 'L')
        c.px(8, 2, 'L')
    c.line(9, top + 2, 9, 9 + (2 if kind in ('long', 'gaff') else 0), 'L').line(10, top + 2, 10, 9 + (2 if kind in ('long', 'gaff') else 0), 'M')
    y = 11 if kind in ('long', 'gaff') else 9
    for dx, dy, ch in [(0, 0, 'M'), (-1, 1, 'M'), (-2, 2, 'M'), (-4, 2, 'D'), (-3, 2, 'M'), (-5, 1, 'M'), (-5, 0, 'M'), (-5, -1, 'L'), (-5, -2, 'L')]:
        c.px(9 + dx, y + dy, ch)
    if kind == 'barbed':
        c.px(5, y - 1, 'x').px(6, y - 2, 'x')
    if kind == 'treble':
        for dx, dy, ch in [(1, 1, 'M'), (2, 2, 'M'), (4, 2, 'D'), (3, 2, 'M'), (5, 1, 'M'), (5, 0, 'M'), (5, -1, 'L'), (5, -2, 'L')]:
            c.px(10 + dx, y + dy, ch)
        c.px(9, y + 1, 'D').px(9, y + 2, 'D').px(10, y + 2, 'D')
    part(name, c, 'WLMD=fz_%s x=fz_%s_a:1' % (name, name))


hook_icon('barbed_hook', '9AA4B4', 'FFE08A', 'barbed')
hook_icon('long_shank_hook', '9AA4B4', 'FFE08A', 'long')
hook_icon('treble_hook', 'B8C0CC', 'FFE08A', 'treble')
hook_icon('gaff_hook', '7A8494', '9A6A3A', 'gaff')


def line_icon(name, base, accent, weave):
    tones('fz_' + name, base)
    tones('fz_' + name + '_a', accent)
    c = Canvas()
    c.rect(3, 2, 12, 3, 'M').rect(3, 12, 12, 13, 'D').rect(7, 4, 8, 11, 'D')
    for y in range(4, 12):
        for x in (4, 5, 6, 9, 10, 11):
            c.px(x, y, 'W' if (x + y) % 2 == 0 else 'L')
            if weave and (x + y) % 4 == 1:
                c.px(x, y, 'x')
    c.px(12, 7, 'W').px(13, 8, 'W').px(14, 9, 'L')
    part(name, c, 'WLMD=fz_%s x=fz_%s_a:1' % (name, name))


line_icon('fine_line', 'D8E4EC', 'A8C0D0', False)
line_icon('braided_line', '5E9A4A', '2E5A28', True)
line_icon('cord_line', 'C8A468', '6A4A24', True)


def bob_icon(name, top, bottom, extra=None):
    tones('fz_' + name, top)
    tones('fz_' + name + '_b', bottom)
    tones('fz_' + name + '_g', extra or 'FFFFFF')
    c = Canvas()
    c.line(8, 1, 8, 3, 'k')
    for y, half in zip(range(3, 13), (1, 2, 3, 3, 3, 3, 3, 2, 2, 1)):
        for x in range(8 - half, 8 + half + 1):
            top_half = y < 8
            tone = 'W' if x < 8 - half + 1 else 'L' if x < 8 else 'M' if x < 8 + half else 'D'
            c.px(x, y, tone if top_half else {'W': 'x', 'L': 'x', 'M': 'y', 'D': 'y'}[tone])
    c.line(8, 13, 8, 14, 'k')
    spec = 'WLMD=fz_%s xy=fz_%s_b:1 g=fz_%s_g:1 k=3A3A44' % (name, name, name)
    return c, spec


c, spec = bob_icon('bright_float', 'E04A3A', 'F4F0E4')
part('bright_float', c, spec)
c, spec = bob_icon('glow_float', '4AD8A0', 'B8FFE8', 'E8FFF4')
for x, y in ((5, 6), (11, 7), (5, 10)):
    c.px(x, y, 'g')
part('glow_float', c, spec)
c, spec = bob_icon('quill_float', 'E8E4D0', '9A7A4A')
part('quill_float', c, spec)
c, spec = bob_icon('humming_float', '9A6AE0', 'D8C8F8', 'FFF08A')
for x, y in ((3, 6), (2, 8), (3, 10), (12, 6), (13, 8), (12, 10)):
    c.px(x, y, 'g')
part('humming_float', c, spec)


def sinker_icon(name, base, shape):
    tones('fz_' + name, base)
    c = Canvas()
    if shape == 'bead':
        c.disc(8, 9, 4, 4).px(8, 4, 'D').px(8, 3, 'M').px(7, 2, 'L').px(9, 2, 'L').px(8, 1, 'k')
        c.px(8, 2, '.')
    elif shape == 'flat':
        c.disc(8, 9, 6, 3).px(8, 6, 'k').px(7, 6, 'k')
    else:
        c.disc(8, 10, 3, 3)
        for y in range(3, 8):
            half = 1 if y > 5 else 0
            for x in range(8 - half, 8 + half + 1):
                c.px(x, y, 'M' if x < 8 else 'D')
        c.disc(8, 10, 4, 4).px(8, 2, 'L').px(7, 1, 'L').px(9, 1, 'L').px(8, 0, 'k')
        c.px(8, 1, '.')
        for y in range(3, 7):
            c.px(8, y, 'M')
    part(name, c, 'WLMD=fz_%s k=101828' % name)


sinker_icon('lead_sinker', '7C8494', 'bead')
sinker_icon('flat_sinker', '8A909C', 'flat')
sinker_icon('trench_weight', '5A6270', 'drop')


def bait_icon(name, kind):
    c = Canvas()
    if kind == 'worm':
        tones('fz_worm', 'E8908A')
        tones('fz_worm_a', 'F8C8B8')
        for i, (x, y) in enumerate([(3, 10), (4, 9), (5, 8), (6, 8), (7, 9), (8, 10), (9, 10), (10, 9), (11, 8), (12, 7)]):
            c.px(x, y, 'x' if i % 3 == 2 else 'L').px(x, y + 1, 'M')
        spec = 'WLMD=fz_worm x=fz_worm_a:1'
    elif kind == 'cut':
        tones('fz_cut', 'D86A6A')
        tones('fz_cut_a', 'C8D0D8')
        c.rect(3, 5, 12, 10, 'L').rect(3, 5, 12, 5, 'x').rect(3, 10, 12, 10, 'x').rect(4, 7, 11, 8, 'M').rect(5, 7, 10, 7, 'W')
        c.px(3, 5, '.').px(12, 10, '.').px(12, 5, '.').px(3, 10, '.')
        spec = 'WLMD=fz_cut x=fz_cut_a:1'
    elif kind == 'paste':
        tones('fz_paste', 'E8884A')
        tones('fz_paste_a', 'B8D8E8')
        c.rect(5, 3, 10, 4, 'x').rect(4, 5, 11, 13, 'x').rect(5, 7, 10, 12, 'L').rect(5, 7, 10, 7, 'W').rect(6, 9, 9, 11, 'M').rect(6, 12, 9, 12, 'D')
        spec = 'WLMD=fz_paste x=fz_paste_a:1'
    elif kind == 'grub':
        tones('fz_grub', '8AE84A')
        tones('fz_grub_a', 'F4FFB8')
        for i, x in enumerate(range(3, 13)):
            half = (1, 2, 2, 3, 3, 3, 3, 2, 2, 1)[i]
            for y in range(9 - half, 9 + half + 1):
                c.px(x, y, 'g' if i % 3 == 1 and abs(y - 9) < 1 else 'W' if y < 9 - half + 1 else 'L' if y < 9 else 'M' if y < 9 + half else 'D')
        c.px(3, 8, 'k').px(2, 6, 'D').px(4, 5, 'D')
        spec = 'WLMD=fz_grub g=fz_grub_a:0 k=101828'
    elif kind == 'lure':
        tones('fz_lure', '5AA8E8')
        tones('fz_lure_a', 'FFE85A')
        c.disc(7, 8, 5, 2).px(10, 6, 'k').px(13, 8, 'M').px(14, 9, 'M')
        for x, y in [(2, 6), (3, 5), (4, 6), (3, 7)]:
            c.px(x, y, 'x')
        c.px(5, 11, 'D').px(5, 12, 'D').px(6, 13, 'D').px(9, 11, 'D').px(9, 12, 'D').px(10, 13, 'D')
        for x, y in [(7, 3), (8, 4), (7, 5)]:
            c.px(x, y, 'x')
        spec = 'WLMD=fz_lure x=fz_lure_a:1 k=101828'
    else:
        tones('fz_chum', '7A8494')
        tones('fz_chum_a', 'A8683A')
        c.rect(3, 4, 12, 5, 'L').rect(4, 6, 11, 13, 'M').rect(4, 6, 5, 13, 'L').rect(10, 6, 11, 13, 'D').rect(3, 4, 12, 4, 'W')
        for x, y in [(5, 2), (8, 2), (10, 3), (7, 3)]:
            c.px(x, y, 'x')
        c.rect(6, 8, 9, 9, 'x')
        spec = 'WLMD=fz_chum x=fz_chum_a:1'
    part(name, c, spec)


for _name, _kind in (('worm_bait', 'worm'), ('cut_bait', 'cut'), ('crab_paste', 'paste'), ('glow_grub', 'grub'), ('static_lure', 'lure'), ('chum', 'chum')):
    bait_icon(_name, _kind)


def trap_icon(name, base, accent, wire):
    tones('fz_' + name, base)
    tones('fz_' + name + '_a', accent)
    c = Canvas()
    c.rect(4, 3, 11, 4, 'x')
    for y in range(5, 13):
        half = 4 if y < 9 else 5 if y < 12 else 4
        for x in range(8 - half, 8 + half):
            if wire:
                c.px(x, y, 'M' if (x + y) % 2 == 0 else 'W' if (x - y) % 4 == 0 else '.')
            else:
                c.px(x, y, 'L' if (x + y // 2) % 3 else 'D')
    c.rect(3, 12, 12, 13, 'x')
    c.px(6, 8, 'k').px(7, 8, 'k').px(7, 9, 'k').px(7, 7, 'k')
    c.line(8, 1, 8, 2, 'x').px(7, 0, 'x').px(9, 0, 'x')
    part(name, c, 'WLMD=fz_%s x=fz_%s_a:1 k=101828' % (name, name))


trap_icon('reed_trap', 'C8A860', '6A4A24', False)
trap_icon('wire_trap', 'A8B4C4', '4A5668', True)
