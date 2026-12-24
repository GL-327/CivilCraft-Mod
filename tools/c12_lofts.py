"""What the people of C12 keep under their roofs and in their flats: trusses with lanterns, jars, grain, straw beds, cloth hung up to dry, trunks nobody came back for and a ladder up to
all of it. A loft takes the same box as the roof over it, and its bays are filled one after the other so that no two roofs in a street hold the same."""

TURN = {'_n': '_w', '_w': '_n', '_s': '_e', '_e': '_s'}
FAR = {'_n': '_s', '_s': '_n'}

EXTRA = dict(
    amphora='decorated_pot[facing=north]', amphora_e='decorated_pot[facing=east]', sack='brown_wool', sack_b='light_gray_wool', rug_b='brown_carpet', rug_g='gray_carpet',
    rug_p='purple_carpet', rug_c='cyan_carpet', cloth_p='purple_wool', cloth_b='light_blue_wool', cloth_o='orange_wool', soft='light[level=11]', mark='light[level=1]',
    brace_n='dark_oak_stairs[facing=north,half=top]', brace_s='dark_oak_stairs[facing=south,half=top]', brace_e='dark_oak_stairs[facing=east,half=top]',
    brace_w='dark_oak_stairs[facing=west,half=top]', rack='spruce_slab[type=top]', compost='composter[level=7]', herbs='hanging_roots', egg='turtle_egg[eggs=3]',
    trunk_n='chest[facing=north]', trunk_s='chest[facing=south]', trunk_e='chest[facing=east]', trunk_w='chest[facing=west]', horse='birch_planks', horse_leg='birch_fence',
    horse_n='birch_stairs[facing=north]', horse_s='birch_stairs[facing=south]', horse_e='birch_stairs[facing=east]', horse_w='birch_stairs[facing=west]', posy='potted_poppy',
    posy_b='potted_azure_bluet', posy_f='potted_fern', board='spruce_planks', board_x='stripped_spruce_log[axis=x]', board_z='stripped_spruce_log[axis=z]', tile_pile='brick_slab[type=double]',
    dye_r='red_terracotta', dye_y='yellow_terracotta', dye_g='green_terracotta',
)

BLANKETS = ('carpet_r', 'carpet_y', 'carpet_b', 'rug_p', 'rug_c', 'carpet_white')
CLOTHS = ('wool_white', 'wool_r', 'wool_y', 'cloth_p', 'cloth_b', 'cloth_o')

# What somebody left lying up there: the title, the pages.
STORIES = {
    'days': ('What Day It Is', ['Ten days before September. Bread, oil, two figs. Warm.',
                                'Ten days before September. Bread, oil, two figs. Warm. I may have written this already.',
                                'Ten days before September. I asked next door. They have it too.']),
    'cart': ('For the Cart', ['The good lamp. The blue cups, in straw. His toga. The dog.', 'Everything is packed and by the ladder. We go tomorrow.']),
    'doves': ('The Doves', ['They all went up at once this morning, when nothing had happened, and flew out over the sea.', 'I have kept their corn. They will be back by tomorrow.']),
    'painter': ('For the Baker\'s Wall', ['The mountain, with vines to the top. He has paid half.', 'He asks me to leave out the smoke. I told him I only paint what is there.']),
    'horse': ('Rules for the Horse', ['He is not to go down the ladder again.', 'He is not to have figs. He has had enough figs.']),
    'jug': ('The Water', ['The well in our court has gone down the depth of two buckets since the feast.', 'The man who sees to it says wells do that. He filled a jar before he said it.']),
    'lodger': ('Rent', ['The lodger has paid for this month and the next. He writes down the hour whenever I pass. It is noon, he says, and thanks me.']),
}


def ladder(v, x, z, y0, y1, role='ladder_e'):
    """A ladder up a wall through whatever floors are in its way."""
    v.fill(x, y0, z, x, y1, z, role)


class Loft:
    """The inside of a roof. a runs along the ridge, k across it from one eave (or from the other with far), h up from the floor."""

    def __init__(self, v, x0, y, z0, x1, z1, axis):
        self.v, self.y, self.axis = v, y, axis
        self.a0, self.a1, self.k0, self.k1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1)
        self.deep = self.k1 - self.k0
        self.mid = self.deep // 2
        self.taken = set()

    def role(self, role):
        if self.axis == 'x':
            return role
        if role in ('beam_x', 'beam_z', 'board_x', 'board_z'):
            return role[:-1] + ('z' if role[-1] == 'x' else 'x')
        for tail, other in TURN.items():
            if role.endswith(tail):
                return role[:-2] + other
        return role

    def set(self, a, h, k, role, far=False):
        """Sets a block under the roof. Nothing goes where the roof is, in the hatch or on the walk."""
        if far:
            k = self.deep - k
            role = role[:-2] + FAR.get(role[-2:], role[-2:])
        if not 0 <= h <= min(k, self.deep - k) or (a, k) in self.taken or not self.a0 < a < self.a1:
            return
        x, z = (a, self.k0 + k) if self.axis == 'x' else (self.k0 + k, a)
        self.v.set(x, self.y + h, z, self.role(role))

    def row(self, a0, a1, h, k0, k1, role, far=False):
        for a in range(a0, a1 + 1):
            for k in range(k0, k1 + 1):
                self.set(a, h, k, role, far)

    def keep(self, a, k, wide=1):
        """Leaves the way out of the hatch clear."""
        for i in range(-wide, wide + 1):
            for j in range(-wide, wide + 1):
                self.taken.add((a + i, k + j))


# what a bay holds. n is how long it is and q where the posts stand


def bay_jars(f, a, n, q, r):
    for far in (False, True):
        f.row(a, a + n - 1, 0, q, q, 'rack', far)
        for i in range(n):
            f.set(a + i, 1, q, 'amphora' if r.random() < 0.85 else 'barrel', far)
            if q >= 4:
                f.set(a + i, 2, q, 'rack', far)
                f.set(a + i, 3, q, 'amphora' if i % 3 != 1 else 'posy_f', far)
            if q >= 3:
                f.set(a + i, 0, q - 1, 'amphora' if r.random() < 0.8 else 'barrel', far)


def bay_grain(f, a, n, q, r):
    for far in (False, True):
        for i in range(n):
            top = q - 1 if 0 < i < n - 1 else max(1, q - 2)
            for k in range(1, q + 2):
                high = min(k, top, q + 2 - k)
                for h in range(high):
                    f.set(a + i, h, k, 'hay' if (i + k + h) % 4 else 'hay_up', far)
    f.set(a + n // 2, 0, q + 2, 'compost')
    f.set(a + 1, 0, f.deep - q - 2, 'sack')
    f.set(a + 2, 0, f.deep - q - 2, 'sack_b')


def bay_sleep(f, a, n, q, r):
    for far in (False, True):
        for i in range(0, n - 1, 3):
            f.row(a + i, a + i, 0, q - 1, q + 1, 'rack', far)
            f.set(a + i, 1, q - 1, 'carpet_white', far)
            f.row(a + i, a + i, 1, q, q + 1, r.choice(BLANKETS), far)
            stand = r.choice(('barrel', 'plank', 'pot'))
            f.set(a + i + 1, 0, q - 1, stand, far)
            if r.random() < 0.5 and stand != 'pot':
                f.set(a + i + 1, 1, q - 1, 'candle' if r.random() < 0.6 else 'posy', far)
    f.row(a + 1, a + n - 2, 0, f.mid, f.mid, 'rug_b')


def bay_cloth(f, a, n, q, r):
    """Lines strung from truss to truss, with cloth on them, and the loom it came from."""
    for k in (q + 1, f.deep - q - 1):
        if abs(k - f.mid) < 2:
            continue
        f.row(a, a + n - 1, q, k, k, 'fence')
        i = 0
        while i < n:
            role, wide, long = r.choice(CLOTHS), r.choice((1, 2)), r.choice((1, 2, 2))
            for j in range(wide):
                if i + j < n:
                    for h in range(q - long, q):
                        f.set(a + i + j, h, k, role)
            i += wide + 1
    f.set(a + 1, 0, q, 'loom')
    f.set(a + 2, 0, q - 1, 'wool_white')
    f.set(a + 3, 0, q - 1, 'cloth_p')
    f.set(a + 1, 0, q, 'barrel', True)
    f.set(a + 3, 0, q, 'cauldron', True)


def bay_figs(f, a, n, q, r):
    """Low tables of fruit drying on both sides of the walk and herbs hung over them."""
    for far in (False, True):
        for i in range(n):
            for k in range(q - 1, q + 2):
                f.set(a + i, 0, k, 'rack', far)
                if r.random() < 0.8:
                    f.set(a + i, 1, k, 'carpet_r' if (i // 2) % 2 else 'rug_b', far)
    for i in range(1, n - 1, 2):
        f.set(a + i, 0, 1, 'sack', i % 4 == 1)


def bay_trunks(f, a, n, q, r):
    """Trunks with their straps done up, a roll of rugs and a bust in a sheet."""
    for i in range(0, n - 1, 2):
        f.set(a + i, 0, q, 'trunk_s')
        if i % 4 == 0:
            f.set(a + i, 1, q, 'plank')
            f.set(a + i, 2, q, 'rug_p')
        f.set(a + i + 1, 0, q - 1, 'barrel')
    f.row(a, a + n - 2, 0, q, q, 'wool_r', True)
    f.row(a, a + n - 3, 1, q, q, 'wool_y', True)
    f.set(a + n - 1, 0, q + 1, 'quartz')
    f.set(a + n - 1, 1, q + 1, 'wool_white')
    f.set(a + n - 1, 2, q + 1, 'carpet_white')


def bay_doves(f, a, n, q, r):
    """Boxes for doves, with straw, eggs and feathers, and nobody in them."""
    for far in (False, True):
        for i in range(n):
            f.set(a + i, 0, q, 'rack', far)
            if i % 2 == 0:
                f.set(a + i, 1, q, 'plank', far)
                f.set(a + i, 2, q, 'rack', far)
            else:
                f.set(a + i, 1, q, 'egg' if r.random() < 0.5 else 'carpet_white', far)
            if i % 3 == 0:
                f.set(a + i, 0, q + 1, 'hay', far)
    f.set(a + n // 2, 0, q + 2, 'carpet_white')
    f.set(a + n // 2 + 1, 0, f.deep - q - 2, 'carpet_white')


def bay_tiles(f, a, n, q, r):
    """Spare tiles for the roof, stacked the way the builder left them."""
    for i in range(n):
        for h in range(1 + (i * 7 + q) % min(3, q)):
            f.set(a + i, h, q, 'tile_pile')
        if i % 3 == 1:
            f.set(a + i, 0, q, 'tile_pile', True)
            f.set(a + i, 1, q, 'brick_slab', True)
    f.set(a, 0, q + 1, 'cauldron')
    f.set(a + n - 1, 0, q, 'wall_b', True)
    f.set(a + n - 2, 0, q - 1, 'packed', True)


def bay_child(f, a, n, q, r):
    """A horse on wheels as big as its owner, a cart, a ball and a bed under the slope."""
    f.set(a + 1, 0, q + 1, 'horse_leg')
    f.set(a + 3, 0, q + 1, 'horse_leg')
    f.row(a + 1, a + 3, 1, q + 1, q + 1, 'horse')
    f.set(a + 1, 2, q + 1, 'horse_w')
    f.set(a + 2, 2, q + 1, 'carpet_r')
    f.row(a + 1, a + 1, 0, q - 1, q + 1, 'rack', True)
    f.set(a + 1, 1, q - 1, 'carpet_white', True)
    f.row(a + 1, a + 1, 1, q, q + 1, 'carpet_y', True)
    f.set(a + 3, 0, q, 'cloth_b', True)
    f.set(a + n - 1, 0, q, 'pot')
    f.set(a + n - 1, 0, q, 'barrel', True)
    f.set(a + n - 1, 1, q, 'candle', True)


def bay_paint(f, a, n, q, r):
    """Somebody paints up here: pots of colour, a board half done and the wall it is for."""
    f.row(a, a + n - 1, 0, q, q, 'plank')
    for i, role in enumerate(('dye_r', 'white', 'dye_y', 'dye_g', 'black')[:n]):
        f.set(a + i, 1, q, role)
    f.row(a + 1, a + n - 2, 0, q, q, 'plank', True)
    for i in range(1, n - 1):
        for h in range(1, q):
            peak = 1 + min(i - 1, n - 2 - i)
            f.set(a + i, h, q, 'dye_g' if h <= peak else 'sea', True)
    f.set(a, 0, q + 1, 'cauldron', True)
    f.set(a + n - 1, 0, q + 1, 'wood_e', True)


BAYS = dict(jars=bay_jars, grain=bay_grain, sleep=bay_sleep, cloth=bay_cloth, figs=bay_figs, trunks=bay_trunks, doves=bay_doves, tiles=bay_tiles, child=bay_child, paint=bay_paint)
STORY_BAY = dict(days='sleep', cart='trunks', doves='doves', painter='paint', horse='child', jug='jars', lodger='sleep')


def loft(v, x0, y, z0, x1, z1, axis='x', hatch=None, kinds=None, story=None, chest=False):
    """Fills the inside of a roof laid by V.gable over the same box. y is the first free course over its floor, hatch the x and z of the ladder's head, kinds the bays to choose from,
    story one of STORIES, which lies on a stand by the bay it belongs to, and chest puts something worth climbing for at the far end."""
    r = v.rng
    f = Loft(v, x0, y, z0, x1, z1, axis)
    if hatch:
        f.keep(*((hatch[0], hatch[1] - z0) if axis == 'x' else (hatch[1], hatch[0] - x0)))
    q = max(2, min(4, f.deep // 4))
    small = f.deep < 10
    # trusses: two posts under the slopes, a beam over them and a post up to the ridge
    first = f.a0 + (5 if (f.a1 - f.a0) > 12 else 3)
    spots = []
    a = first
    while a < f.a1 - 2:
        spots.append(a)
        a += 7
    for a in spots:
        if small:
            f.row(a, a, 2, 2, f.deep - 2, 'beam_z')
        else:
            f.row(a, a, q, q, f.deep - q, 'beam_z')
            for k in (q, f.deep - q):
                for h in range(q):
                    if (a, k) not in f.taken:
                        f.set(a, h, k, 'post')
            f.set(a, q - 1, q + 1, 'brace_n')
            f.set(a, q - 1, q + 1, 'brace_n', True)
            for h in range(q + 1, f.mid + 1):
                f.set(a, h, f.mid, 'post')
            if q > 2:
                f.set(a, q - 1, f.mid, 'hang')
            else:
                f.set(a, q + 1, f.mid + 1, 'lantern')
            f.set(a, q + 1, f.mid - 1, 'soft')
            if q > 2:
                f.set(a, q + 1, f.mid + 1, 'soft')
            for k in (q + 2, f.deep - q - 2):
                if abs(k - f.mid) > 1:
                    f.set(a, q - 1, k, 'herbs')
            for k in range(1, q):
                f.set(a, 0, k, 'sack')
                f.set(a, 0, k, 'sack_b', True)
    if small:
        _low(f, r, spots, story, chest)
        return
    # bays between them
    edges = [f.a0] + spots + [f.a1]
    pool = list(kinds or ('jars', 'grain', 'sleep', 'cloth', 'figs', 'trunks', 'tiles'))
    r.shuffle(pool)
    told = False
    bays = [(edges[i] + 1, edges[i + 1] - edges[i] - 1) for i in range(len(edges) - 1)]
    for i, (a, n) in enumerate(bays):
        if n < 2:
            continue
        kind = pool[i % len(pool)]
        if story and not told and n >= 4 and i >= len(bays) // 2 - 1:
            kind = STORY_BAY[story]
        BAYS[kind](f, a, n, q, r)
        if story and not told and n >= 4 and i >= len(bays) // 2 - 1:
            told = True
            _tell(f, a + n // 2, f.mid - 1 if f.mid - 1 > q + 1 else f.mid, story)
    if f.deep > 24:
        _islands(f, r, bays, spots, q)
    if chest:
        _chest(f, f.a1 - 1, f.mid)


def _islands(f, r, bays, spots, q):
    """A roof as deep as a barn has goods stacked in two more rows down its length, with a post at each truss."""
    for far in (False, True):
        k = q + 6
        for a in spots:
            for h in range(q):
                f.set(a, h, k, 'post', far)
            f.set(a, q - 1, k + 2, 'hang', far)
            f.set(a, q + 2, k + 1, 'soft', far)
        for a, n in bays:
            kind = r.choice(('jars', 'grain', 'crates', 'sacks'))
            for i in range(n):
                for j in (0, 1):
                    if kind == 'jars':
                        f.set(a + i, 0, k + j, 'amphora', far)
                    elif kind == 'grain':
                        f.set(a + i, 0, k + j, 'hay', far)
                        if 0 < i < n - 1:
                            f.set(a + i, 1, k + j, 'hay_up', far)
                    elif kind == 'crates':
                        f.set(a + i, 0, k + j, 'barrel' if (i + j) % 2 else 'plank', far)
                        if (i + j) % 3 == 0:
                            f.set(a + i, 1, k + j, 'pot', far)
                    else:
                        f.set(a + i, 0, k + j, 'sack' if (i + j) % 2 else 'sack_b', far)
                        if j == 0 and i % 2:
                            f.set(a + i, 1, k + j, 'sack_b', far)


def _low(f, r, spots, story, chest):
    """A roof too low to stand up in at the sides: jars and trunks along both and room to walk in the middle."""
    for a in range(f.a0 + 1, f.a1):
        for far in (False, True):
            if r.random() < 0.75:
                f.set(a, 0, 1, r.choice(('amphora', 'amphora', 'barrel', 'sack', 'hay', 'trunk_s', 'sack_b')), far)
    for a in range(f.a0 + 4, f.a1 - 1, 7):
        if a not in spots:
            f.set(a, 0, 1, 'lantern')
    f.set((f.a0 + f.a1) // 2, 1, 2, 'soft')
    if story:
        _tell(f, f.a1 - 2, f.mid, story)
    if chest:
        _chest(f, f.a1 - 1, f.mid)


def _place(f, a, k):
    x, z = (a, f.k0 + k) if f.axis == 'x' else (f.k0 + k, a)
    return x, f.y, z


def _tell(f, a, k, story):
    x, y, z = _place(f, a, k)
    title, pages = STORIES[story]
    f.v.note(x, y, z, title, *pages, facing='west' if f.axis == 'x' else 'north')


def _chest(f, a, k):
    x, y, z = _place(f, a, k)
    f.v.loot(x, y, z, facing='west' if f.axis == 'x' else 'north')


# flats


def flat(v, x0, x1, y, z0, z1, kind, front=True):
    """Furnishes one room of a tenement, whose window side is at z0 - 1 and whose doors to its neighbours are at z 4 and 5: a wall across it with an arch, a bed behind and in front of it
    whatever the people do."""
    r = v.rng
    wide = x1 - x0 + 1
    if wide < 4:
        return
    cut = z0 + 7
    if z1 - cut > 4:
        v.fill(x0, y, cut, x1, y + 4, cut, 'plaster')
        mid = (x0 + x1) // 2
        v.fill(mid, y, cut, mid + 1, y + 2, cut, 'air')
        v.fill(mid - 1, y + 3, cut, mid + 2, y + 3, cut, 'beam_x') if wide > 5 else None
        # the bedroom
        blanket = r.choice(BLANKETS)
        v.fill(x0, y, z1 - 2, x0 + 1, y, z1, 'rack').fill(x0, y + 1, z1 - 2, x0 + 1, y + 1, z1 - 1, blanket).fill(x0, y + 1, z1, x0 + 1, y + 1, z1, 'carpet_white')
        v.set(x0 + 2, y, z1, 'barrel').set(x0 + 2, y + 1, z1, 'candle')
        if wide > 6:
            v.set(x1, y, z1 - 1, 'trunk_w').set(x1, y, z1, 'plank').set(x1, y + 1, z1, r.choice(('posy', 'posy_b', 'amphora')))
        v.fill(mid, y, cut + 2, mid + 1, y, cut + 3, r.choice(('carpet_r', 'rug_b', 'rug_c')))
        v.set(mid, y + 4, cut + 3, 'hang')
    # the room at the front
    if kind == 'table':
        v.set(x0 + 2, y, z0 + 1, 'rack').set(x0 + 3, y, z0 + 1, 'rack').set(x0 + 2, y + 1, z0 + 1, 'posy_b')
        v.set(x0 + 1, y, z0 + 1, 'wood_w').set(x0 + 4, y, z0 + 1, 'wood_e')
        v.set(x1, y, z0 + 6, 'cauldron')
        v.set(x0, y, z0 + 6, 'smoker_n').set(x0, y + 1, z0 + 6, 'brick').set(x0, y + 2, z0 + 6, 'brick').set(x0, y + 3, z0 + 6, 'brick')
    elif kind == 'weaver':
        v.set(x0 + 1, y, z0 + 1, 'loom').set(x0 + 2, y, z0 + 1, 'wood_n')
        v.set(x0, y, z0 + 6, 'wool_white').set(x0, y + 1, z0 + 6, 'cloth_p').set(x0 + 1, y, z0 + 6, 'wool_r')
        v.set(x1, y, z0 + 1, 'cauldron')
    elif kind == 'writer':
        v.set(x0 + 1, y, z0 + 1, 'cart').set(x0 + 2, y, z0 + 1, 'rack').set(x0 + 2, y + 1, z0 + 1, 'candle').set(x0 + 1, y, z0 + 2, 'wood_n')
        v.fill(x0, y, z0 + 6, x0 + 2, y + 1, z0 + 6, 'shelf').set(x0 + 1, y + 2, z0 + 6, 'amphora')
    elif kind == 'shrine':
        v.fill(x0 + 1, y, z0 + 6, x0 + 2, y, z0 + 6, 'marble').set(x0 + 1, y + 1, z0 + 6, 'candle').set(x0 + 2, y + 1, z0 + 6, 'posy')
        v.set(x0 + 1, y, z0 + 1, 'wood_s').set(x0 + 3, y, z0 + 1, 'wood_s')
    else:
        for x in range(x0, min(x1, x0 + 4)):
            v.set(x, y, z0 + 6, 'amphora' if x % 2 else 'barrel')
        v.set(x0 + 1, y, z0 + 1, 'craft').set(x0 + 2, y, z0 + 1, 'plank')


FLATS = ('table', 'weaver', 'store', 'writer', 'table', 'shrine')
