"""The menus, the text icons and the screens of the Bedrock pack.

A menu of ours is a chest window with one glyph of the font civilcraft:gui in its title (tools/gui.py). Bedrock ignores the font
but keeps the character, so ui/chest_screen.json looks for it in the title and draws the same picture behind the slots.

Bedrock's chest window is 166 or 220 high where Java's is 114 and 18 for each row, and its slots sit a few pixels lower. It also
only comes with three or six rows. window() cuts a Java picture into its bands and lays them where Bedrock has its slots.

What does not change with the menus lies in tools/bedrock: the dark inventory, the bare head up display, the plain sidebar, the
card on the pause screen and the wings.
"""

import io
import json
import os

import numpy as np
from PIL import Image

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bedrock')
FOLDER = 'textures/gui/civilcraft/'
# The colour tools/gui.py paints a bar in to swallow the word "Inventory", and the colour Bedrock writes that word in.
JAVA_INK, BEDROCK_INK = (64, 64, 64), (76, 76, 76)
ICON_PAGE, CELL = 1024, 64


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, 'PNG', optimize=True)
    return buffer.getvalue()


def dumps(data):
    return json.dumps(data, indent=2).encode('utf-8')


def window(image):
    """A Java window of one to six rows as a Bedrock window of three or six, and how many rows that one has."""
    art = np.asarray(image.convert('RGBA'))
    rows = (art.shape[0] - 114) // 18
    room = 3 if rows <= 3 else 6
    low = 18 * (rows - 3)
    title = [0, 1, 2, 3, 4, 5, 5, 5, 5, 5] + list(range(6, 17))
    chest = list(range(17, 17 + 18 * rows)) + [139 + low] * (18 * (room - rows))
    swallows = tuple(int(c) for c in art[76 + low, 100, :3]) == JAVA_INK
    label = [71] + list(range(74, 84)) if swallows else list(range(72, 82)) + [83]
    lower = list(range(84, 138)) + [139, 140, 141] + list(range(142, 160)) + list(range(163, 168))
    out = art[title + chest + [y + low for y in label + lower]].copy()
    assert out.shape[0] == (166 if room == 3 else 220), 'a window of %d rows came out %d high' % (rows, out.shape[0])
    if swallows:
        band = out[21 + 18 * room:32 + 18 * room]
        band[(band[..., :3] == JAVA_INK).all(axis=-1), :3] = BEDROCK_INK
    return Image.fromarray(out, 'RGBA'), room


def windows(assets):
    """Every menu picture of the font: its character, its name, its Bedrock picture and the rows of its window."""
    out = []
    for provider in assets.json('assets/civilcraft/font/gui.json')['providers']:
        if provider['type'] == 'bitmap':
            space, _, path = provider['file'].partition(':')
            image = assets.image('%s:%s' % (space, path[:-4]))
            assert image is not None, 'missing menu picture ' + provider['file']
            art, room = window(image)
            out.append((provider['chars'][0], path.rsplit('/', 1)[-1][:-4], art, room))
    return out


def chest_screen(menus):
    """The chest windows: the picture of a menu whose character is in the title, or the plain window for a real chest."""
    def has(char):
        return "(not (($container_title_copy - '%s') = $container_title_copy))" % char

    def when(char, name=None):
        entry = {'requires': has(char), '$cc_panel_visible': True, '$cc_vanilla_visible': False}
        if name:
            entry['$cc_panel_tex'] = FOLDER + name
        return entry

    def shell(variables, controls, **more):
        return dict({'type': 'panel', 'size': ['100%', '100%'], '$container_title_copy': '$container_title',
                     '$cc_panel_visible|default': False, '$cc_vanilla_visible|default': True}, **more, variables=variables, controls=controls)

    def background(room, fallback):
        return shell([when(char, name) for char, name, _, rows in menus if rows == room], [
            {'vanilla_bg@common.dialog_background_opaque': {'ignored': '$cc_panel_visible'}},
            {'civilcraft_bg': {'type': 'image', 'texture': '$cc_panel_tex', 'size': ['100%', '100%'], 'ignored': '$cc_vanilla_visible'}},
        ], **{'$cc_panel_tex|default': FOLDER + fallback})

    return {
        'namespace': 'chest',
        'cc_small_bg': background(3, 'panel_3'),
        'cc_large_bg': background(6, 'panel_6'),
        'cc_cell_image': shell([when(char) for char, _, _, _ in menus], [{'vanilla_cell@common.cell_image': {'ignored': '$cc_panel_visible'}}]),
        'small_chest_panel/root_panel': {'$dialog_background': 'chest.cc_small_bg', '$background_images': 'chest.cc_cell_image'},
        'large_chest_panel/root_panel': {'$dialog_background': 'chest.cc_large_bg', '$background_images': 'chest.cc_cell_image'},
    }


def glyph_pages(assets):
    """The pages of private characters: the health bar's icons on theirs and nothing at all on the rest, or they would show as boxes.
    E0 and E1 are the game's own, with the pictures of the controller's buttons."""
    blank = png(Image.new('RGBA', (256, 256)))
    pages = {'font/glyph_%02X.png' % page: blank for page in range(0xE2, 0xF9)}
    sheet = Image.new('RGBA', (ICON_PAGE, ICON_PAGE))
    page = None
    for provider in assets.json('assets/civilcraft/font/hud.json')['providers']:
        if provider['type'] == 'space':
            # A step to the right is a pixel nobody sees and a step to the left is nothing.
            for char, advance in provider['advances'].items():
                if advance > 0:
                    sheet.putpixel((ord(char) % 16 * CELL, ord(char) // 16 % 16 * CELL), (255, 255, 255, 1))
        elif provider['type'] == 'bitmap' and provider['file'].startswith('civilcraft:'):
            image = assets.image(provider['file'][:-4])
            side = image.width // len(provider['chars'][0])
            zoom = CELL // side
            for index, char in enumerate(provider['chars'][0]):
                page = ord(char) >> 8
                art = image.crop((index * side, 0, (index + 1) * side, image.height)).resize((side * zoom, image.height * zoom), Image.NEAREST)
                sheet.paste(art, (ord(char) % 16 * CELL, ord(char) // 16 % 16 * CELL))
    pages['font/glyph_%02X.png' % page] = png(sheet)
    return pages


def files(assets):
    out = {}
    for folder, _, names in os.walk(HERE):
        for name in names:
            path = os.path.join(folder, name)
            with open(path, 'rb') as source:
                out[os.path.relpath(path, HERE).replace(os.sep, '/')] = source.read()
    menus = windows(assets)
    for _, name, art, _ in menus:
        out[FOLDER + name + '.png'] = png(art)
    out['ui/chest_screen.json'] = dumps(chest_screen(menus))
    out.update(glyph_pages(assets))
    return out
