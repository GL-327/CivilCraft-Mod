"""Ways in for places that had none: a door that was only painted on, a ledge a step too high, a floor without a ladder.

tools/walk.py walks through every structure and says which chests and notes nobody can get to. What was missing is written down
here, one line for each place, and copykit.py puts it in after everything else is drawn, so that decay does not eat it again.

    step x y z [block]              one block to get up a ledge. Without a block it is made of what it leans on
    ladder x y0 y1 z side           a ladder that looks to that side, so the wall is behind it
    door x y z side wood [hinge]    a real door that looks to that side
    cut x y z                       an opening. Numbers may be spans such as 9..11
    put x y z block                 blocks. Spans as well

Check with: python tools/walk.py structures/<name>.json
"""
WAYS = {
    'closedown_dead_set': 'step 21 2 37',
    'closedown_front_room': 'ladder 40 1 3 11 north; ladder 40 1 3 43 north',
    'closedown_ring_hole': 'ladder 18 1 3 12 south; ladder 20 1 3 25 south',
    'closedown_shopfront': 'step 29 1 19',
    'dayb_bakery': 'ladder 43 1 2 26 south',
    # The crew went up the inside of the mast, on scaffolding they never took away.
    'fallenoff_half_crane': 'put 14 1..18 14 scaffolding[bottom=false,distance=0]',
    'fallenoff_ring_hole': 'cut 18 1..2 40; put 20 14 18 fallenoff_swarf',
    'finalorder_boarded_weir': 'ladder 9 4 4 11 east; ladder 13 1 5 0 north; ladder 18 1 5 24 south',
    # Whoever was here last cut one strip of the tape and left it at that.
    'finalorder_post': 'cut 11 1..2 3..4',
    'finalorder_sandbag_line': 'cut 17 1..2 12',
    'finalorder_sealed_store': 'cut 20 1..2 1',
    'finalorder_signature_hole': 'ladder 29 1 7 0 north; cut 34 1..2 10',
    # Every floor of the mill had the hole for the ladder and none had the ladder.
    'lamplit_moth_roost': 'ladder 6 23 24 5 south; ladder 9 9 10 4 south; ladder 12 30 32 4 south; ladder 13 16 17 15 north',
    'smileplease_album': 'cut 3..5 2 0',
    'smileplease_chairs': 'cut 14 1..2 18',
    'unlit_tape_hut': 'ladder 5 1 2 3 east; ladder 22 1 2 21 south',
}
SOLID = ('planks', 'concrete', 'wool', 'log', 'stone', 'bricks', 'block', 'terracotta', 'deepslate', 'tiles')


def _span(word):
    a, _, b = word.partition('..')
    return int(a), int(b or a)


def _leans_on(b, x, y, z):
    """The block next to it at the same height, or under it, that a step may be made of."""
    import walk
    for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0), (1, -1, 0), (-1, -1, 0), (0, -1, 1), (0, -1, -1)):
        role = b.get(x + dx, y + dy, z + dz)
        if role and role != 'air' and walk.kind(b.palette[role]) == walk.FULL and not b.palette[role].split('[')[0].endswith(('_stairs', '_slab', 'chest', 'barrel', 'lectern')):
            return role
    return None


def mend(b):
    """Puts the ways into a finished drawing."""
    def role(block):
        name = 'way_' + block.split('[')[0]
        own = block.split('[')[0].startswith(b.name.split('_')[0] + '_')
        b.use(**{name: 'cc:' + block if own else block})
        return name

    for line in WAYS.get(b.name, '').split(';'):
        word = line.split()
        if not word:
            continue
        if word[0] == 'ladder':
            x, y0, y1, z = map(int, word[1:5])
            b.use(**{'way_ladder_' + word[5]: 'ladder[facing=%s]' % word[5]})
            b.fill(x, y0, z, x, y1, z, 'way_ladder_' + word[5])
        elif word[0] == 'door':
            x, y, z = map(int, word[1:4])
            hinge = word[6] if len(word) > 6 else 'left'
            for up, half in enumerate(('lower', 'upper')):
                name = 'way_door_%s_%s_%s' % (word[4], hinge, half)
                b.use(**{name: '%s_door[facing=%s,half=%s,hinge=%s,open=false]' % (word[5], word[4], half, hinge)})
                b.set(x, y + up, z, name)
        elif word[0] == 'step':
            x, y, z = map(int, word[1:4])
            made = role(word[4]) if len(word) > 4 else _leans_on(b, x, y, z)
            if made is None:
                raise ValueError('%s: nothing to make the step at %s of' % (b.name, word[1:4]))
            b.set(x, y, z, made)
        else:
            (x0, x1), (y0, y1), (z0, z1) = map(_span, word[1:4])
            b.fill(x0, y0, z0, x1, y1, z1, 'air' if word[0] == 'cut' else role(word[4]))
