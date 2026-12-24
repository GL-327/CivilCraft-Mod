"""Poseidon's Trident (TridentGear.java): a harbour statue's trident, gone green, with one tine that is not its own."""

from models import model

BRONZE, GREEN, WORN = 'bronze', 'verdigris', 'copper_patina'

# Drawn long and then taken down to what an item model may span.
SIZE, FOOT = 0.81, -17.5


def _shrink(m):
    def at(p):
        return [8 + (p[0] - 8) * SIZE, (p[1] - FOOT) * SIZE - 15.4, 8 + (p[2] - 8) * SIZE]
    for element in m.elements:
        element['from'], element['to'] = at(element['from']), at(element['to'])
        if element['turn']:
            axis, angle, origin = element['turn']
            element['turn'] = (axis, angle, at(origin))


@model('poseidons_trident', grip=(8, 1.2), motion='lance')
def poseidons_trident(m):
    # The shaft: cast in lengths, greener toward the foot where the sea kept it wet.
    m.rod(8, -14, -5, 1.7, GREEN).rod(8, -5, 7, 1.5, WORN).rod(8, 7, 17, 1.6, BRONZE)
    m.cone(8, -14, -17.5, 1.1, 0.25, GREEN, steps=4)
    for y in (-13.6, -5.4, 6.6):
        m.box(6.7, y, 6.7, 9.3, y + 0.9, 9.3, BRONZE)
    # Harbour rope where the hands go, with a loose end.
    for i in range(6):
        m.rbox(8, 0.1 + i * 1.02, 8, 2.1, 0.8, 2.1, 'stripped_birch_log', 'z', 9 if i % 2 else -7)
    m.path([(9, 0.2), (10.1, -1.4), (9.9, -3.2), (10.6, -4.6)], 0.6, 0.6, 'stripped_birch_log', taper=0.6)
    # Barnacles and a strand of weed on the foot.
    for x, y, z, s in ((7.1, -11.6, 9, 1.1), (8.8, -10.2, 9, 0.8), (7.3, -8.7, 6.9, 0.9), (9, -7.4, 7.2, 0.7), (6.9, -10, 7.6, 0.6)):
        m.box(x - s / 2, y, z - s / 2, x + s / 2, y + s * 0.8, z + s / 2, 'calcite')
        m.box(x - s / 5, y + s * 0.4, z - s / 5, x + s / 5, y + s * 0.85, z + s / 5, 'gray_concrete')
    m.path([(6.9, -12.6), (5.8, -11), (6.5, -9), (5.4, -7.2)], 0.8, 0.25, 'dried_kelp_side', zc=8.9, taper=0.5)
    # The head: a shell-shaped socket with a lamp of sea light in it.
    m.cone(8, 16.4, 19.4, 0.9, 2.3, BRONZE, steps=4)
    m.box(4.9, 19.2, 6.5, 11.1, 20.6, 9.5, BRONZE)
    m.gem(8, 19.9, 2.5, 3.8, 'sea_lantern', glow=True)
    m.ring(8, 19.9, 2.2, 0.55, 3.4, BRONZE, segs=8)
    # The yoke: two arms that swell out and turn up into the outer tines, like water going round a pier.
    for side in (-1, 1):
        x = lambda d: 8 + side * d
        m.path([(x(2.4), 19.7), (x(4.6), 19.3), (x(6.2), 20.3), (x(6.7), 22.2), (x(6.3), 24.4)], 1.7, 1.7, BRONZE, taper=0.8)
        m.path([(x(3.2), 18.5), (x(4.6), 17.7), (x(5.2), 16.5), (x(4.5), 15.7)], 0.9, 0.9, GREEN, taper=0.45)
    # Left tine: the statue's own, worn green.
    m.slab(0.9, 24, 2.5, 30, 1.2, WORN).slab(1.35, 23.6, 2.05, 31, 1.7, BRONZE)
    m.spike(1.7, 29.8, 1.9, 35.6, 1.7, WORN, depth=1.1)
    m.spike(1.1, 29.6, -0.6, 27.4, 1.1, WORN, depth=0.8, steps=3).spike(2.3, 29.6, 3.9, 27.6, 1.0, WORN, depth=0.8, steps=3)
    # Middle tine: the tall one.
    m.slab(7, 20.6, 9, 31.6, 1.4, BRONZE).slab(7.6, 21.6, 8.4, 33, 2.0, BRONZE)
    m.slab(7.7, 22.4, 8.3, 30.4, 2.3, 'prismarine_bricks', glow=True)
    m.spike(8, 31.4, 8, 40, 2.2, BRONZE, depth=1.3, steps=5)
    m.spike(7.2, 31.6, 5.1, 28.8, 1.3, BRONZE, depth=0.9, steps=3).spike(8.8, 31.6, 10.9, 28.8, 1.3, BRONZE, depth=0.9, steps=3)
    # Right tine: the fourth. Plain bright iron from another trident, riveted on and a little too short.
    m.slab(13.4, 23.4, 15.2, 28.6, 1.3, 'iron_block').slab(13, 23.2, 15.6, 24.4, 2.0, BRONZE)
    for y in (24.9, 26.6):
        m.gem(14.3, y, 0.8, 2.0, 'raw_iron_block')
    m.spike(14.3, 28.4, 14.5, 33.4, 1.8, 'iron_block', depth=1.1)
    m.spike(14.9, 28.4, 16.6, 26.4, 1.0, 'iron_block', depth=0.8, steps=3)
    _shrink(m)
