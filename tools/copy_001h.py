"""Copy 1.5, The Leaflet: MFLUX's own orientation leaflet. Glossy white, marker yellow, ink blue and a red for every number. Small, bright and safe."""

import math

import copykit
import places_leaflet
from copykit import *  # noqa: F401,F403

c = Copy('1.5')
c.world(sky=0xB4E4FF, fog=0xF2FAFF, clouds=0xFFFFFF, cloud_height=230, fog_end=320, sun_at=14, daylight=1.0, stars=0.0, sunlight=0xFFFBEA, light=0x58606A,
        music='minecraft:music.game', particle='end_rod', chance=0.0012)
c.biome('printed_lawn', grass=0x62D44E, foliage=0x4CC23C, water=0x3FA8FF, sky=0xB4E4FF, fog=0xF2FAFF, particle='end_rod', chance=0.0015, temp=0.6)
c.biome('ink_shore', grass=0xF2EEDC, foliage=0x9ED8A8, water=0x2F6BFF, sky=0xA8DCFF, fog=0xE8F4FF, particle='end_rod', chance=0.001, temp=0.6)
c.biome('fold_creases', grass=0xFFE23A, foliage=0xD8D84A, water=0x3FA8FF, sky=0xB4E4FF, fog=0xF2FAFF, particle='end_rod', chance=0.002, temp=0.6)

c.ground('lawn_print', 'dots', 0x5FD14B, accent=0x4DBE3D, second=0x7BE265)
c.ground('leaflet_paper', 'paper', 0xF4F1E6, accent=0xDAD6C6, second=0xFFFFFF)
c.ground('print_ink', 'plain', 0x2B3C8C, accent=0x3A4FA0, second=0x1E2B70)
c.ground('marker_block', 'lines', 0xFFE23A, accent=0xFFF27A, second=0xFFD010)
c.ore('graphite', 0x4A4E58, 'bar', 'flakes', 'rod', host='leaflet_paper')
c.ore('bent_staple', 0xB8C0CC, 'hook', 'twins', 'plate', host='leaflet_paper')
c.ore('highlight', 0xFFE84A, 'star', 'beads', 'bead', host='leaflet_paper')
c.ore('gloss', 0xCFF4FF, 'ring', 'shards', 'disc', host='leaflet_paper')
c.food('free_biscuit', 'sweet', 0xE8B868, a=0xFFE08A, b=0xB07830)
c.food('welcome_juice', 'flask', 0xFFA030, a=0xFFC860, b=0xE8FFFF)

wood = c.mat('c001h_birch', 'wood', 0xE8C98A)
inkm = c.mat('c001h_ink', 'enamel', 0x2441A8)
steel = c.mat('c001h_steel', 'metal', 0xC9CED6)
paperm = c.mat('c001h_paper', 'satin', 0xFFFFFF)
redm = c.mat('c001h_red', 'enamel', 0xE8442F)
yel = c.mat('c001h_yellow', 'enamel', 0xFFD43B)
pink = c.mat('c001h_eraser', 'clay', 0xF4A0B8)
grey = c.mat('c001h_graphite', 'rock', 0x4A4E58)
clear = c.mat('c001h_cap', 'crystal', 0xFFF04A)
glow = c.mat('c001h_marker', 'energy', 0xFFF04A)


def tick(m, x, y0, y1, step, size):
    for i, y in enumerate(range(y0, y1, step)):
        long = size * (1.9 if i % 5 == 0 else 1.0)
        m.box(x, y, 8.4, x + long, y + 0.5, 8.9, inkm)


@model('ruler', grip=(8, 1), motion='greatsword')
def ruler(m):
    haft(m, -5, 4, 2, wood, redm, [(-3, -2), (1, 2)])
    m.box(6, 3, 7.3, 10, 31, 8.7, paperm)
    m.box(5.6, 3, 7.0, 6.2, 31, 9.0, yel)
    tick(m, 6.2, 5, 30, 2, 0.8)
    m.box(4, 2, 6.8, 12, 3.4, 9.2, steel)
    m.box(6, 30.8, 7.6, 10, 32, 8.4, wood)
    m.box(7.2, 25, 8.7, 8.8, 26, 9.0, redm)


@model('pencil', grip=(8, -13.6), motion='polearm')
def pencil(m):
    m.rod(8, -12, 17, 2.4, yel)
    m.rod(8, -16, -12, 2.4, pink)
    m.rod(8, -13, -11, 2.8, steel)
    m.cone(8, 17, 25, 2.2, 0.5, wood, steps=4)
    m.cone(8, 23, 31, 0.9, 0.1, grey, steps=3)
    m.box(7.2, -4, 9.3, 8.8, -3, 9.6, inkm)
    m.box(7.2, 2, 9.3, 8.8, 3, 9.6, inkm)
    m.box(7.2, 8, 9.3, 8.8, 9, 9.6, inkm)


@model('desk_stapler', grip=(8, 0), motion='hammer')
def desk_stapler(m):
    haft(m, -9, 14, 1.8, wood, redm, [(-8, -6), (2, 3)], cap=steel)
    m.box(1.5, 14, 5.5, 14.5, 18, 10.5, inkm)
    m.rbox(8, 20, 8, 13, 3.4, 5, steel, axis='x', angle=-6)
    m.box(13, 17, 6.2, 16, 18.4, 9.8, inkm)
    m.box(1.8, 18, 7, 3.4, 22, 9, steel)
    m.box(6.8, 22, 7, 9.2, 23, 9, redm)
    m.box(14, 14.4, 7, 16, 15.4, 9, steel)


@model('highlighter', grip=(8, 2), motion='staff')
def highlighter(m):
    m.rod(8, -10, -8, 3.8, inkm)
    m.rod(8, -8, 16, 3.6, yel)
    m.box(6.7, -2, 9.6, 9.3, 12, 9.9, glow, glow=True)
    m.rod(8, 16, 27, 3.0, clear)
    m.cone(8, 27, 31.8, 1.8, 0.4, glow, steps=3)
    m.box(10.2, 4, 7.4, 11, 25, 8.6, steel)


bow('rubber_band', redm, wood, yel, accent=inkm, length=34, style='recurve', string='white_wool')
pickaxe('paper_punch', steel, wood, redm, accent=inkm, glow=glow, length=24, style='straight')
toolaxe('craft_knife', steel, yel, redm, accent=inkm, length=21, style='hatchet', flip=False)
shovel('bookmark_spade', redm, wood, steel, accent=yel, length=25, style='square')
hoe('lined_hoe', inkm, wood, steel, accent=redm, length=25, style='sickle')
fishing_rod('clip_rod', steel, wood, redm, accent=yel, length=37, style='reel')


@model('sticky_note', kind='block')
def sticky_note(m):
    m.box(3, 2, 3, 13, 2.8, 13, yel)
    m.box(3, 2.8, 3, 13, 3.1, 5, redm)
    for y in (6, 8, 10):
        m.box(4.5, 2.8, y, 10 + (y % 3), 3.3, y + 0.8, inkm)
    m.rbox(12, 3, 12, 2.6, 0.4, 2.6, paperm, axis='y', angle=45)


@model('gold_star', kind='block')
def gold_star(m):
    for i in range(5):
        a = math.radians(90 + i * 72)
        m.rbox(8 + math.cos(a) * 3, 8 + math.sin(a) * 3, 8, 2.8, 6.6, 1.6, yel, axis='z', angle=i * 72)
    m.box(5.4, 5.4, 7.2, 10.6, 10.6, 8.8, yel)
    m.box(7, 7, 8.6, 9, 9, 9.2, glow, glow=True)


@model('free_pen', kind='block')
def free_pen(m):
    m.rbox(8, 8, 8, 2.4, 15, 2.2, inkm, axis='z', angle=-35)
    m.rbox(11, 12, 8, 2.8, 5, 2.4, steel, axis='z', angle=-35)
    m.rbox(5.4, 4, 8, 1.4, 2.4, 1.4, redm, axis='z', angle=-35)
    m.box(7, 7, 7, 9, 9, 9.4, yel)


icons('popup', main=paperm, trim=inkm, dark=wood, accent=redm, lit=glow, helm='hat', face='open', top='ridge', arms='sleeves', front='buttons', back='pack', legs='kilt', boots='shoes')


@armor('popup')
def popup(s):
    """One sheet folded into a suit. A newspaper boat for a hat, a vest in three panels with creases, a skirt of tabs and slots, flat shoes and
    a long cape folded like a leaflet. White with blue print, a red tab on the breast and yellow marker on every hem."""
    s.ramp('paper', ['FFFFFF', 'F0EBD6', 'CFC8AA', '9A9378'], 'WwvV')
    s.ramp('ink', ['6A8CFF', '3A5FE0', '2441A8', '152A6E'], 'IiJj')
    s.ramp('red', ['FF8A7A', 'E8442F', 'B02A1C'], 'RrQ')
    s.ramp('hi', ['FFF48A', 'FFD43B', 'D8A010'], 'YyH')
    s.dot('K', 0x20243A)
    h = s.head
    h.map('t', ['WWWvvWWW'] * 8)
    for face in 'frbl':
        h.map(face, ['IiIiIiIi', 'jjjjjjjj'] + ['........'] * 6)
    hat = s.hat
    hat.map('f', ['...WW...', '..WwwW..', '.WwwwwW.', 'WwwvvwwW', 'IIIIIIII', '........', '........', '........'])
    hat.map('b', ['...WW...', '..WwwW..', '.WwwwwW.', 'WwwvvwwW', 'IIIIIIII', '........', '........', '........'])
    hat.map('r', ['...WW...', '..WWwW..', '.WwwwwW.', 'WwvvvwwW', 'IIIIIIII', '........', '........', '........'])
    hat.copy('r', 'l', flip=True)
    hat.map('t', ['WWWvvWWW', 'WWWvvWWW', 'WWWvvWWW', 'WWWvvWWW', 'WWWvvWWW', 'WWWvvWWW', 'WWWvvWWW', 'WWWvvWWW'])
    b = s.body
    fold = 'WWvWWvWW'
    b.map('f', ['IIWWWWII', 'IiWWWWiI', fold, 'WWvRRvWW', 'WWvRRvWW', fold, 'IIIIIIII', 'YYYYYYYY', fold, 'WWvWWvWW', 'WWvWWvWW', 'W.vWWv.W'])
    b.map('b', ['IIWWWWII', 'IiWWWWiI', fold, fold, fold, fold, 'IIIIIIII', 'YYYYYYYY', fold, fold, fold, 'W.vWWv.W'])
    b.map('r', ['IWWI', 'WWvW', 'WvWW', 'WWvW', 'WvWW', 'WWvW', 'IIII', 'YYYY', 'WWvW', 'WvWW', 'WWvW', 'W.vW'])
    b.copy('r', 'l', flip=True)
    b.map('t', ['IIIIIIII', 'IWWWWWWI', 'IWWWWWWI', 'IIIIIIII'])
    a = s.arm
    for face in 'frbl':
        a.map(face, ['IIII', 'WWvW', 'WvWW', 'WWvW', 'WvWW', 'WWvW', 'WvWW', 'WWvW', 'YYYY', 'WWvW', 'WvWW', 'W.vW'])
    a.map('t', ['IIII', 'IWWI', 'IWWI', 'IIII'])
    w = s.waist
    w.map('f', ['YYYYYYYY', 'WRWWWWRW', 'W.WvvW.W', 'WRWWWWRW', 'W.WvvW.W'], y=7)
    w.map('b', ['YYYYYYYY', 'WWWvvWWW', 'W.WvvW.W', 'WWWvvWWW', 'W.WvvW.W'], y=7)
    w.map('r', ['YYYY', 'WRWW', 'W.vW', 'WRWW', 'W.vW'], y=7)
    w.copy('r', 'l', flip=True)
    g = s.leg
    for face in 'frbl':
        g.map(face, ['WvWv', 'WWvW', 'WvWW', 'WWvW', 'WvWW', 'WWvW', 'IIII', 'WvWW', 'WWvW', 'YYYY', '....', '....'])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['WWWW', 'IIII', 'jjjj'], y=9)
    f.map('f', ['WvvW', 'IRRI', 'jjjj'], y=9)
    f.map('u', ['jjjj', 'jIIj', 'jIIj', 'jjjj'])
    wings(s, 'paper', shape='cape', lining='ink', edge='hi')


# What stands on the page.
places_leaflet.draw(c)
