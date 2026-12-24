"""Food, ingots, gems, dust, books and the rest of what people carry, for the look pack.

These keep the game's own picture. The model takes its outline from the sprite and gives every pixel a depth by how far it lies from the
edge, so an apple is round, an ingot has a bevel and a feather stays thin. The faces show the texture of whatever pack the player has, so
nothing of the game's is copied here.
"""

import json
import math
import os

import numpy as np
from PIL import Image

from look_kit import board, close_up, first_person, item_definition, jar, quads_of, save_text, sprite_quads, swapped, third_person, vanilla, vanilla_tree

GRIPS = ('thirdperson_righthand', 'thirdperson_lefthand', 'firstperson_righthand', 'firstperson_lefthand')

# How deep a pixel is in units of a pixel, counted from the edge inwards. The last number holds for everything further in.
DEPTHS = {
    'bar': (2.4, 4.0), 'gem': (1.2, 2.6, 3.8, 4.6), 'lump': (2.4, 3.8, 4.8, 5.4), 'meat': (2.0, 3.2, 4.0), 'loaf': (2.6, 4.2, 5.2, 5.8),
    'biscuit': (1.8, 2.6), 'book': (2.8, 3.4), 'sheet': (0.6,), 'feather': (0.6, 1.0), 'hide': (1.0, 1.6), 'disc': (0.8, 1.2), 'rod': (1.6, 2.6, 3.0),
    'pile': (1.4, 2.8, 3.8, 4.4), 'bottle': (2.6, 4.2, 5.2), 'flask': (2.6, 4.2, 5.2), 'bowl': (2.6, 4.4, 5.6, 6.2), 'shard': (1.6, 2.2), 'thread': (1.2, 1.6), 'plate': (1.6, 2.4),
    'post': (2.0, 3.0, 4.0), 'mace': (2.0, 3.4, 4.6, 5.4),
}

KINDS = {
    'ball': 'apple golden_apple enchanted_golden_apple egg blue_egg brown_egg snowball ice_ball slime_ball magma_cream ender_pearl ender_eye clay_ball fire_charge '
            'wind_charge heart_of_the_sea sniffer_egg spider_eye fermented_spider_eye chorus_fruit popped_chorus_fruit',
    'bar': 'iron_ingot gold_ingot copper_ingot netherite_ingot brick nether_brick resin_brick',
    'gem': 'diamond emerald amethyst_shard echo_shard quartz prismarine_shard prismarine_crystals nether_star ghast_tear ice_crystal icicle flint lapis_lazuli',
    'lump': 'coal charcoal raw_iron raw_gold raw_copper netherite_scrap iron_nugget gold_nugget copper_nugget resin_clump honeycomb beetroot potato baked_potato '
            'poisonous_potato shulker_shell nautilus_shell turtle_scute armadillo_scute pitcher_pod cocoa_beans sulfur_spike',
    'meat': 'beef cooked_beef porkchop cooked_porkchop mutton cooked_mutton rabbit cooked_rabbit chicken cooked_chicken rotten_flesh cod cooked_cod salmon '
            'cooked_salmon tropical_fish pufferfish rabbit_foot melon_slice glistering_melon_slice carrot golden_carrot sweet_berries glow_berries',
    'loaf': 'bread pumpkin_pie cake',
    'biscuit': 'cookie dried_kelp disc_fragment_5',
    'book': 'book enchanted_book writable_book written_book knowledge_book',
    'sheet': 'paper map filled_map',
    'feather': 'feather phantom_membrane kelp wheat',
    'hide': 'leather rabbit_hide saddle name_tag',
    'disc': 'music_disc_11 music_disc_13 music_disc_5 music_disc_blocks music_disc_bounce music_disc_cat music_disc_chirp music_disc_creator music_disc_creator_music_box '
            'music_disc_far music_disc_flurry music_disc_lava_chicken music_disc_mall music_disc_mellohi music_disc_otherside music_disc_pigstep music_disc_precipice '
            'music_disc_relic music_disc_stal music_disc_strad music_disc_tears music_disc_wait music_disc_ward',
    'pile': 'redstone glowstone_dust gunpowder sugar bone_meal blaze_powder nether_wart wheat_seeds pumpkin_seeds melon_seeds beetroot_seeds torchflower_seeds '
            'ink_sac glow_ink_sac white_dye orange_dye magenta_dye light_blue_dye yellow_dye lime_dye pink_dye gray_dye light_gray_dye cyan_dye purple_dye blue_dye '
            'brown_dye green_dye red_dye black_dye',
    'bottle': 'glass_bottle honey_bottle dragon_breath experience_bottle ominous_bottle',
    'bowl': 'bowl mushroom_stew rabbit_stew beetroot_soup suspicious_stew',
    'shard': '*_pottery_sherd *_smithing_template *_banner_pattern copper_horse_armor iron_horse_armor golden_horse_armor diamond_horse_armor netherite_horse_armor',
    'thread': 'string lead arrow spectral_arrow trial_key ominous_trial_key firework_rocket',
    'rod': 'stick bone blaze_rod breeze_rod',
    'plate': 'totem_of_undying minecart chest_minecart furnace_minecart hopper_minecart tnt_minecart command_block_minecart end_crystal *_boat *_raft *_harness '
             '*_cushion hopper cauldron brewing_stand bell campfire soul_campfire flower_pot item_frame glow_item_frame armor_stand compass recovery_compass clock',
    'post': 'torch soul_torch redstone_torch copper_torch lever candle *_candle lantern soul_lantern copper_lantern *_copper_lantern sea_pickle turtle_egg',
    'mace': 'mace',
    'flask': 'potion splash_potion lingering_potion tipped_arrow',
}


def chosen():
    """Every item of the lists by its kind, with the names that begin with a star looked up in the jar."""
    names = [n[len('assets/minecraft/items/'):-len('.json')] for n in jar().namelist() if n.startswith('assets/minecraft/items/') and n.endswith('.json')]
    out = {}
    for kind, words in KINDS.items():
        out[kind] = [n for word in words.split() for n in (sorted(x for x in names if x.endswith(word[1:])) if word[0] == '*' else [word])]
    return out


def edge_distance(mask):
    """How far each pixel's middle lies from the nearest clear pixel's near side, with the outside of the picture clear."""
    size = mask.shape[0]
    clear = [(x, y) for y in range(-1, size + 1) for x in range(-1, size + 1) if not (0 <= x < size and 0 <= y < size and mask[y, x])]
    out = np.zeros(mask.shape)
    for y in range(size):
        for x in range(size):
            if mask[y, x]:
                out[y, x] = min(math.hypot(max(abs(x - cx) - 0.5, 0), max(abs(y - cy) - 0.5, 0)) for cx, cy in clear)
    return out


def depths(mask, kind):
    away = edge_distance(mask)
    if kind == 'ball':
        middle = away.max() + 0.5
        round_ = 2 * np.sqrt(np.maximum(middle ** 2 - (middle - away) ** 2, 0)) * 0.86
        return np.where(mask, np.maximum(np.round(round_), 1), 0)
    steps = DEPTHS[kind]
    return np.where(mask, np.take(steps, np.clip(np.floor(away + 0.01).astype(int), 0, len(steps) - 1)), 0)


def boxes(depth):
    """Rectangles of one depth that cover the picture, the largest first: (x0, y0, x1, y1, depth) with y counted down."""
    left = depth.copy()
    size = depth.shape[0]
    out = []
    while left.any():
        best = None
        for y in range(size):
            for x in range(size):
                d = left[y, x]
                if not d:
                    continue
                wide = size
                for y1 in range(y, size):
                    run = 0
                    while x + run < size and run < wide and left[y1, x + run] == d:
                        run += 1
                    wide = run
                    if not wide:
                        break
                    area = wide * (y1 - y + 1)
                    if best is None or area > best[0]:
                        best = (area, x, y, x + wide, y1 + 1, d)
        _, x0, y0, x1, y1, d = best
        left[y0:y1, x0:x1] = 0
        out.append((x0, y0, x1, y1, float(d)))
    return out


def solid(sources, masks, kind, display):
    """The model tree of one item. sources are its textures, each with the number of its tint or None, and where two have a pixel the first
    one is seen. A side is only there where the pixel beside it is not as deep."""
    whole = np.logical_or.reduce(masks)
    depth = depths(whole, kind)
    size = whole.shape[0]
    px = 16 / size
    room = np.zeros((size + 2, size + 2))
    room[1:-1, 1:-1] = depth
    elements, taken = [], np.zeros(whole.shape, dtype=bool)
    for number, ((_, tint), mask) in enumerate(zip(sources, masks)):
        for x0, y0, x1, y1, d in boxes(depth * (mask & ~taken)):
            half = d * 0.5
            uv = [v * px for v in (x0, y0, x1, y1)]
            faces = {'south': uv, 'north': [uv[2], uv[1], uv[0], uv[3]]}
            for side, beside, cut in (('west', room[y0 + 1:y1 + 1, x0], [uv[0], uv[1], uv[0] + px, uv[3]]),
                                      ('east', room[y0 + 1:y1 + 1, x1 + 1], [uv[2] - px, uv[1], uv[2], uv[3]]),
                                      ('up', room[y0, x0 + 1:x1 + 1], [uv[0], uv[1], uv[2], uv[1] + px]),
                                      ('down', room[y1 + 1, x0 + 1:x1 + 1], [uv[0], uv[3] - px, uv[2], uv[3]])):
                if (beside < d).any():
                    faces[side] = cut
            face = {'texture': '#%d' % number} if tint is None else {'texture': '#%d' % number, 'tintindex': tint}
            elements.append({'from': [x0 * px, 16 - y1 * px, round(8 - half, 3)], 'to': [x1 * px, 16 - y0 * px, round(8 + half, 3)],
                             'faces': {side: dict(face, uv=[round(v, 3) for v in cut]) for side, cut in faces.items()}})
        taken |= mask
    textures = {str(n): texture for n, (texture, _) in enumerate(sources)}
    return {'gui_light': 'front', 'textures': dict(textures, particle=sources[0][0]), 'elements': elements, 'display': display}


def written(data):
    """The model as text with one box to a line, a sixth as long as one number to a line."""
    boxes_ = ',\n'.join('  ' + json.dumps(element, separators=(',', ':')) for element in data['elements'])
    rest = ',\n'.join(' %s: %s' % (json.dumps(key), json.dumps(value)) for key, value in data.items() if key != 'elements')
    return '{\n%s,\n "elements": [\n%s\n ]\n}\n' % (rest, boxes_)


def facing(display, elements):
    """How the item is held. Seen the way the game holds its flat pictures a thick one shows little but its edge,
    so it turns its face to whoever holds it, in either hand."""
    ends = [z for box in elements for z in (box['from'][2], box['to'][2])]
    if max(ends) - min(ends) < 2.5 or display['firstperson_righthand'].get('rotation') != [0, -90, 25]:
        return display
    held = {'rotation': [4, -48, 10], 'translation': [0.9, 3.2, 0.8], 'scale': [0.6, 0.6, 0.6]}
    return dict(display, firstperson_righthand=held, firstperson_lefthand=held)


class Item:
    """What the sheets need to know of a written item."""

    def __init__(self, name, data, image):
        self.name, self.data, self.image, self.display = name, data, image, data['display']


def flat_model(name):
    """A vanilla model's textures and how it is held, with what its parents say filled in."""
    textures, display = {}, {}
    while name and not name.startswith('builtin/'):
        data = json.loads(jar().read('assets/minecraft/models/%s.json' % name.split(':')[-1]))
        textures = dict(data.get('textures', {}), **textures)
        display = dict(data.get('display', {}), **display)
        name = data.get('parent', '').split(':')[-1]
    for hand in ('thirdperson', 'firstperson'):
        right = display[hand + '_righthand']
        turn = right.get('rotation', [0, 0, 0])
        display.setdefault(hand + '_lefthand', dict(right, rotation=[turn[0], -turn[1], -turn[2]]))
    return textures, {grip: display[grip] for grip in GRIPS}


def leaves(tree):
    """The models a vanilla definition chooses from, each once."""
    if isinstance(tree, list):
        return [m for v in tree for m in leaves(v)]
    if not isinstance(tree, dict):
        return []
    if tree.get('type') == 'minecraft:model':
        return [tree]
    return list({m['model']: m for v in tree.values() for m in leaves(v)}.values())


def make(item, kind):
    tree = vanilla_tree(item)
    made = []
    for leaf in leaves(tree):
        textures, display = flat_model(leaf['model'])
        tints = len(leaf.get('tints', ()))
        # The game draws the first layer first, so the last one is on top.
        sources = []
        for n in reversed(range(sum(key.startswith('layer') for key in textures))):
            texture = textures['layer%d' % n]
            sources.append((texture if isinstance(texture, str) else texture['sprite'], n if n < tints else None))
        pictures = []
        for texture, _ in sources:
            image = vanilla(texture.split(':')[-1])
            pictures.append(np.asarray(image.convert('RGBA'))[:image.width])     # the first frame of one that moves
        name = leaf['model'].split('/')[-1]
        data = solid(sources, [p[..., 3] > 0 for p in pictures], kind, display)
        data['display'] = facing(display, data['elements'])
        save_text(written(data), 'models/item/look/%s.json' % name)
        made.append(Item(name, data, pictures[0] if len(pictures) == 1 else None))
    item_definition(item, swapped(tree, {m.name: m.name for m in made}))
    return made


def build(only=None):
    out = {}
    for kind, items in chosen().items():
        if not only or only in kind:
            out[kind] = [(made, made.name) for item in items for made in make(item, kind)]
    return out


def sheets(built, folder):
    """Four rows for twelve items at a time: the game's own in the hand, ours in the first person, in the third and close up."""
    pairs = [m for made in built.values() for m, _ in made if m.image is not None and not m.name[-2:].isdigit()]
    for i in range(0, len(pairs), 12):
        rows = [[], [], [], []]
        for m in pairs[i:i + 12]:
            quads = quads_of(m.data, m.image.astype(np.float32))
            rows[0].append(first_person(sprite_quads(Image.fromarray(m.image)), m.display, 130))
            rows[1].append(first_person(quads, m.display, 130))
            rows[2].append(third_person(quads, m.display, 130))
            rows[3].append(close_up(quads, 130))
        board(rows, [m.name for m in pairs[i:i + 12]]).save(os.path.join(folder, 'items_%02d.png' % (i // 12 + 1)))
