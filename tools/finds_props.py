"""What comes out of the finds of the server world and of the lab cities when somebody uses them: the water that stands up, the wedge in the
ground, the board of a closure notice, the tray and the cart. The things themselves are in models_finds.py, and a part is built and placed as city_props.py says.

    python tools/finds_props.py        writes models/item/finds and items/finds
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import city_props  # noqa: E402
import models_campus  # noqa: E402
import models_finds  # noqa: E402

WATER = 0x3F76E4
PARTS = {}


def part(name, tint=None):
    """tint: a colour for a part drawn in one of the game's own grey textures."""
    def wrap(build):
        PARTS[name] = (build, tint)
        return build
    return wrap


@part('water', tint=WATER)
def water(m):
    """Three blocks of standing water in the texture the game's own water has, so that it moves and lets the light through."""
    rows = []
    for y in (-16, 0, 16):
        faces = {side: [1, 0, 15, 16] for side in ('north', 'south', 'east', 'west')}
        if y == 16:
            faces['up'] = [1, 1, 15, 15]
        rows.append({'from': [1, y, 1], 'to': [15, y + 16, 15], 'faces': {side: {'uv': uv, 'texture': '#0', 'tintindex': 0} for side, uv in faces.items()}})
    return rows, {'0': 'minecraft:block/water_still'}


@part('wedge')
def wedge(m):
    models_finds.wedge(m)


@part('notice')
def notice(m):
    """The board on its post. It stands on the ground when its middle is half a block up, and its face is +Z."""
    m.box(6.9, 0.0, 7.0, 9.1, 13.0, 9.0, 'wood_spruce')
    m.rbox(8, 0.6, 8, 4.6, 1.2, 4.6, 'stone', 'y', 20)
    m.box(-0.6, 11.4, 7.3, 16.6, 24.6, 8.6, 'wood_spruce')
    m.box(0.2, 12.2, 8.5, 15.8, 23.8, 8.8, 'paper')
    m.box(0.2, 20.6, 8.6, 15.8, 23.4, 8.95, 'hazard_stripe')
    for x in (1.0, 14.0):
        for y in (12.8, 19.2):
            m.box(x, y, 8.7, x + 1.0, y + 1.0, 9.1, 'steel')


@part('tray')
def tray(m):
    models_campus.tray_flat(m)


@part('cart')
def cart(m):
    models_campus.cart_body(m)


@part('cart_wheel')
def cart_wheel(m):
    models_campus.cart_wheel(m)


def build_all():
    for name, (build, tint) in PARTS.items():
        city_props.save('models/item/finds', name, city_props.boxes(name, build, False))
        item = {'type': 'minecraft:model', 'model': 'civilcraft:item/finds/' + name}
        if tint is not None:
            item['tints'] = [{'type': 'minecraft:constant', 'value': tint}]
        city_props.save('items/finds', name, {'model': item})
    print('%d parts' % len(PARTS))


if __name__ == '__main__':
    build_all()
