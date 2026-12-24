"""
How each creature with a player shaped body is built: broad arms or slim ones, how tall it stands and how it holds itself. The game
reads src/main/resources/civilcraft/mob_builds.json (com.civilcraft.mobs.look.MobBuild).

What a look's own description says comes first: a hunched wader stoops, a tall figure is tall and a gnome is not. Whatever says
nothing gets a build from its name, so a crowd is never one body repeated and a creature always looks like itself.
"""
import json
import os
import re

import mob_render

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'src', 'main', 'resources', 'civilcraft', 'mob_builds.json')
SAYS = {
    'stoop': r'hunch|stoop|bent (over|double|forward|under)|crouch|bowed|slump|doubled over|leaning on',
    'crawl': r'crawl|on all fours|drags itself|on its belly',
    'tall': r'\btall\b|lanky|towering|stretched|long.legged|long coat|on stilts|pulled long',
    'short': r'\bshort\b|\bsmall\b|\blittle\b|\btiny\b|squat|gnome|child|knee high|dumpy',
    'broad': r'\bbig\b|\bhuge\b|\bbroad\b|bulky|heavy|giant|thickset|barrel',
    'thin': r'\bthin\b|narrow|skinny|\bbony\b|starved|slight|spindl|stick|flat|wiry|bone',
}
# A few that the words would get wrong.
SET = {
    'morning_gnome': {'height': 0.62, 'slim': False},
    'underbed_stray': {'pose': 'swimming', 'slim': True},
    'underbed_bunny': {'height': 0.8},
    'nightlight_heap': {'height': 0.86, 'slim': False},
    'stacked': {'height': 1.08, 'slim': False},
    'grave_thrall': {'pose': 'crouching'},
    'lung_wheezer': {'pose': 'crouching'},
    'bonewood_gleaner': {'pose': 'crouching'},
    'insidebone_marrowling': {'height': 0.82},
    'lookingin_lashling': {'height': 0.8},
    'drip_droplet': {'height': 0.78},
    'idle_bucket': {'height': 0.92, 'slim': False},
    'lastreading_washer': {'height': 1.08, 'slim': False},
    'steps_plumbline': {'height': 1.15, 'slim': True},
    'shadow': {'height': 1.12, 'slim': True},
    'two_shadow': {'height': 1.15, 'slim': True},
}


def of(name, paint, suit=None):
    import mob_looks
    shell = mob_looks.SHELLS.get(name)
    text = ' '.join([paint.__doc__ or '', (shell and shell[0].__doc__) or '', name.replace('_', ' ')]).lower()
    says = {word for word, pattern in SAYS.items() if re.search(pattern, text)}
    seed = mob_render.seed_of(name, 'build')
    slim = seed % 100 < 46
    if 'thin' in says:
        slim = True
    if 'broad' in says or re.search(r'steel|iron|plate|stone|tin |welder|diver|suit of', text):
        slim = False
    height = (0.93, 0.97, 1.0, 1.0, 1.04, 1.07)[seed // 100 % 6]
    if 'tall' in says:
        height = 1.14
    elif 'short' in says:
        height = 0.84
    elif 'broad' in says:
        height = 1.1
    build = {'slim': slim, 'height': height}
    if 'crawl' in says:
        build['pose'] = 'swimming'
    elif 'stoop' in says:
        build['pose'] = 'crouching'
    build.update(SET.get(name, {}))
    return build


def write(builds):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    rows = ['\t"%s": %s' % (name, json.dumps(build)) for name, build in sorted(builds.items())]
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{\n' + ',\n'.join(rows) + '\n}\n')
