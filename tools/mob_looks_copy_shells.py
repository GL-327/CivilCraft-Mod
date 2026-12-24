"""Outlines for the copies' people. Their skins give each a face and clothes, but a mannequin is the same box for all of them, so each one
also wears a rigid shell that breaks the box: a long coat, a creel and net, a drum, a walking frame, a test card cape, a banner. A shell
follows the body's turn and not the swing of a limb, so nothing here crosses the legs where they move. Drawn on the stand-in biped: head 24
to 32, body 12 to 24 and 8 wide, arms to x 8, legs 0 to 12. All of them are raised a block, so they may reach from 0 to 48."""

import math

from mob_looks import *  # noqa: F401,F403


def drum(k, cy, cz, r, length, tone, rim, head):
    """A drum lying on its side along x: eight staves round the axis, a skin on each end and a brass hoop at each end."""
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        side = 2 * r * math.tan(math.pi / 8) + 1
        k.at(0, cy + r * math.sin(a), cz + r * math.cos(a), length, 1.8, side, tone if i % 2 else rim, rot=('x', 90 - math.degrees(a)))
    for sx in (-1, 1):
        k.at(sx * (length / 2 + 0.2), cy, cz, 0.8, 2 * r - 1, 2 * r - 1, head)
        k.at(sx * (length / 2 - 0.2), cy, cz, 1.2, 2 * r + 2.4, 2 * r + 2.4, 'C89A3C')


@shell('morning_caller', 'biped', lift=16)
def morning_caller(k):
    """A long grey overcoat that flares to the knee with a popped collar, a folded umbrella planted like a cane and a dawn coloured band."""
    coat, dark, light = '84848A', '5C5C64', 'A8A8AC'
    k.at(0, 10, 3.3, 9.4, 8, 1.4, coat)
    k.at(0, 4.2, 3.9, 11.4, 4.4, 1.4, coat)
    k.at(0, 10, -3.3, 9.4, 8, 1.4, dark)
    k.at(0, 4, -4, 12, 4.8, 1.4, dark)
    k.at(-4.9, 9, 0, 1.4, 10, 6, dark)
    k.at(4.9, 9, 0, 1.4, 10, 6, coat)
    k.at(-5.8, 4.2, 0, 1.4, 4.4, 7, dark)
    k.at(5.8, 4.2, 0, 1.4, 4.4, 7, coat)
    k.at(0, 1.8, 4, 11.8, 0.8, 1.6, light)
    k.at(0, 1.8, -4.2, 12.4, 0.8, 1.6, coat)
    k.at(0, 26.6, -2.8, 9.6, 3.2, 1.6, coat)
    for sx in (-1, 1):
        k.at(sx * 3.6, 25.8, 1.6, 2.2, 2.6, 2.4, light)
    k.at(0, 24.2, 2.8, 1, 0.8, 1, 'F0B848')
    k.at(-9.4, 14, 2.6, 0.9, 28, 0.9, '5A4430')
    k.at(-9.4, 22, 2.6, 2.8, 14, 2.8, '8A6A44')
    k.at(-9.4, 18, 2.6, 3.2, 1.2, 3.2, 'F0B848')
    k.at(-9.4, 29.6, 2.6, 0.9, 3, 0.9, 'C89A3C')
    k.at(-9.4, 0.8, 2.6, 1, 1.6, 1, '38383E')
    k.at(-9.4, 29.6, 2.6, 1, 1, 1, '38383E')
    k.at(-8, 0.6, 2.6, 3, 1.2, 1.2, '8A5A3A')


@shell('lowtide_wader', 'biped', lift=16)
def lowtide_wader(k):
    """A hunched wader: a green hump over the shoulders, a creel of woven reed on the back, a long net on a pole slung diagonally behind him
    and wide rolled-down boot cuffs."""
    green, dark, reed, wood = '5E7A44', '334A28', 'A87A44', '8A6A3A'
    k.at(0, 24.6, -3.6, 9.6, 5, 3.8, green)
    k.at(0, 28, -3.4, 7, 2, 3.2, dark)
    k.at(0, 17.6, -6.4, 7.6, 9.4, 3.6, reed)
    k.at(0, 17.6, -6.4, 8.4, 1, 4.2, wood)
    k.at(0, 13.6, -6.4, 8.4, 1, 4.2, wood)
    k.at(0, 23.2, -6.4, 8.4, 1.8, 4.6, '70502A')
    k.at(0, 24.6, -6.4, 2, 1.6, 2, '3A2A18')
    k.beam(7.2, 1.6, -3, 40, -9.6, 1.2, wood)
    for dx in (-5.4, 0.6):
        k.at(dx - 3, 43.2, -9.6, 1.2, 8, 1.2, wood)
    k.at(-5.4, 40, -9.6, 7, 1.2, 1.2, wood)
    k.at(-5.4, 46.6, -9.6, 7, 1.2, 1.2, wood)
    k.at(-5.4, 43.2, -9.6, 5.4, 5.4, 0.8, 'C8C8A8')
    k.at(0, 18.2, -9.6, 1, 6, 0.8, 'C8C8A8')
    for sx in (-1, 1):
        k.at(sx * 2, 6.6, 0, 5.6, 3.4, 5.6, dark)
        k.at(sx * 2, 8.4, 0, 6.4, 1, 6.4, green)


@shell('nursery_drummer', 'biped', lift=16)
def nursery_drummer(k):
    """A tin soldier with a red and white drum slung on his belly, crossed sticks at his chest and a clockwork key turning on his back."""
    drum(k, 16.4, 6.6, 6, 11, 'C0382E', 'E6E4DC', 'F4F2EC')
    for sx in (-1, 1):
        k.at(sx * 3, 19, 11.6, 0.8, 0.8, 3, 'E6E4DC')
        k.at(sx * 3, 22, 3.4, 0.8, 7, 0.8, '8E4E30', rot=('z', sx * 20))
    k.at(0, 19, -2.8, 1.2, 1.2, 3.4, '8E9CA8')
    k.at(0, 19, -4.6, 8.6, 2.4, 1.2, 'C89A3C')
    for sx in (-1, 1):
        k.at(sx * 4, 19, -4.6, 3.6, 5.6, 1.2, 'C89A3C')
        k.at(sx * 4, 19, -4.6, 1.6, 3, 1.4, 'E8584A')


@shell('rustsea_strider', 'biped', lift=16)
def rustsea_strider(k):
    """A welded walking frame round his legs: a hip bar, splayed steel struts to wide foot plates, a tall smokestack and a short one on his
    back and rusted plates on both shoulders."""
    rust, steel, deep, dark = 'C06C46', '8490A0', '5C6672', '363C46'
    k.at(0, 14.6, 0, 22, 1.8, 6, deep)
    for sx in (-1, 1):
        k.beam(sx * 7.4, 14, sx * 11, 1.6, 0, 1.6, steel)
        k.beam(sx * 7.4, 14, sx * 11, 1.6, 4, 1.6, steel)
        k.at(sx * 11, 0.9, 0, 6, 1.8, 10, dark)
        k.at(sx * 9.2, 8, 0, 1.2, 1.2, 7, rust)
        k.at(sx * 8.6, 25.4, 0, 5.4, 3, 8, '8E4E30')
        k.at(sx * 8.6, 27, 0, 3, 1.2, 5, rust)
        k.at(sx * 4, 17, 4.4, 1, 6, 1, steel)
    k.at(2.4, 33, -5.2, 3.2, 24, 3.2, deep, rot=('z', 4))
    k.at(2.8, 45.4, -5.2, 4.4, 1.6, 4.4, dark)
    k.at(-3.2, 30, -5.2, 2.4, 14, 2.4, steel)
    k.at(-3.2, 37.4, -5.2, 3.4, 1.2, 3.4, dark)
    k.at(0, 19, -4.4, 8.6, 8, 1.4, '8E4E30')
    k.at(0, 24.4, -4.4, 8.6, 1.2, 1.6, steel)


@shell('static_ghost', 'biped', lift=16)
def static_ghost(k):
    """A broadcast ghost: a test card cape down his back in colour bars with a torn hem, and a cyan and a magenta copy of it slipping out of
    register behind the shoulders."""
    bars = ['F4F4F4', 'F0E060', '48E0E0', '58D058', 'D040C0', 'E04040', '4060D8']
    for i, tone in enumerate(bars):
        x = (i - 3) * 2.2
        bottom = 2 + (i * 5) % 5
        k.at(x, (bottom + 26) / 2, -3.4, 2.2, 26 - bottom, 0.9, tone)
    k.at(0, 27.4, -3.4, 15.4, 1.4, 1.2, 'DCE4E8')
    for sx, tone in ((-1, '48E0E0'), (1, 'D040C0')):
        k.at(sx * 9.4, 18, -2.6, 1.6, 20, 1.4, tone)
        k.at(sx * 9.4, 7.4, -2.6, 1.6, 3, 1.4, tone)
        k.at(sx * 6.4, 27.6, 0, 3.2, 1.6, 7, tone)


@shell('piglin_guard', 'biped', lift=16)
def piglin_guard(k):
    """A standard bearer: a spear taller than two men planted behind him with a red banner and gold finial, broad gold pauldrons and a
    hanging gold edged tasset."""
    gold, gold2, red, wood = 'E8C860', 'C89A3C', '9E2A2A', '4A2E1A'
    k.at(6.4, 20.5, -4.2, 1.3, 41, 1.3, wood)
    k.spike(6.4, 41, -4.2, 5, 2.4, gold, steps=3)
    k.at(6.4, 40.2, -4.2, 3, 0.8, 3, gold2)
    k.at(1.2, 33, -4.2, 11, 13, 0.8, red)
    k.at(1.2, 39.6, -4.2, 11.4, 1, 1.2, gold)
    k.at(1.2, 26.4, -4.2, 11.4, 1, 1.2, gold)
    for x in (-3.6, 0, 3.6):
        k.at(x + 1.2, 24.4, -4.2, 2.2, 3.4, 0.8, red)
    k.at(1.2, 33, -4.4, 3.6, 3.6, 0.8, gold)
    for sx in (-1, 1):
        k.at(sx * 8.6, 25.6, 0, 5.4, 2.6, 8.4, gold2)
        k.at(sx * 8.6, 27.4, 0, 3.6, 1.4, 6, gold)
        k.spike(sx * 9.8, 27, 0, 4, 2, gold, steps=2)
    k.at(0, 12.2, 2.9, 7.4, 5, 1, '7A5030')
    k.at(0, 14.6, 3, 7.8, 0.9, 1.2, gold)
    k.at(0, 9.6, 3, 7.8, 0.9, 1.2, gold)


@shell('leaflet_folded_crane', 'parrot', lift=0, zoom=1.5)
def folded_crane(k):
    """A paper crane that has been unfolded into a bird: a creased cream body, a long neck and a red tipped beak, two raised wings of
    creased paper and a tail. It is drawn at one and a half times the parrot under it."""
    paper, fold, ink, red = 'F0EAD8', 'C8C0A8', '2A2A34', 'C83020'
    k.at(0, 6.4, 0, 5.4, 5, 8.4, paper)
    k.at(0, 4.2, 0, 4, 1.4, 6.4, fold)
    k.at(0, 9, 5.2, 1.8, 4.6, 1.8, paper)
    k.at(0, 12.2, 6.2, 1.8, 3.2, 1.8, paper)
    k.at(0, 14.2, 7.2, 2.4, 2.2, 3.2, paper)
    k.at(0, 14.2, 9.6, 0.9, 0.9, 2.6, red)
    k.at(1.3, 14.6, 8.4, 0.5, 0.5, 0.5, ink)
    k.at(-1.3, 14.6, 8.4, 0.5, 0.5, 0.5, ink)
    k.at(0, 8.2, -4.8, 1.6, 2.4, 3, paper)
    k.at(0, 9.8, -6.6, 1.3, 2.2, 2.6, paper)
    k.at(0, 11.6, -8.2, 1, 2, 2.2, fold)
    k.at(0, 13.2, -9.4, 0.8, 1.6, 1.6, red)
    for sx in (-1, 1):
        k.at(sx * 6, 9.6, 0, 7.6, 0.7, 7, paper, rot=('z', sx * 22))
        k.at(sx * 11.2, 12, 0, 4.6, 0.7, 5, fold, rot=('z', sx * 30))
        k.at(sx * 3.6, 8.6, 0, 3.4, 0.7, 7.6, fold, rot=('z', sx * 12))
        k.at(sx * 13.6, 13.4, 0, 1.6, 0.8, 3.4, red, rot=('z', sx * 30))


def skirt(k, coat, dark, light, top=14, width=9.2, flare=1.8):
    """A coat that hangs below the waist and flares: front and back panels in two layers and a flap on each side, the hem a little wider."""
    k.at(0, top - 4, 3.3, width, 8, 1.4, coat)
    k.at(0, top - 10, 3.9, width + flare, 4.6, 1.4, coat)
    k.at(0, top - 4, -3.3, width, 8, 1.4, dark)
    k.at(0, top - 10, -4, width + flare, 4.6, 1.4, dark)
    for sx, tone in ((-1, dark), (1, coat)):
        k.at(sx * (width / 2 + 0.5), top - 5, 0, 1.4, 10, 6, tone)
        k.at(sx * (width / 2 + 1.4), top - 10, 0, 1.4, 4.6, 7, tone)
    k.at(0, top - 12.6, 4, width + flare - 0.4, 0.8, 1.6, light)
    k.at(0, top - 12.6, -4.2, width + flare + 0.2, 0.8, 1.6, coat)


@shell('bonewood_surveyor', 'biped', lift=16)
def bonewood_surveyor(k):
    """A long grey coat to the shins, a surveyor's tripod and theodolite strapped upright on his back and a red and white levelling pole."""
    skirt(k, '86866E', '626252', 'A8A890')
    k.beam(-1.6, 29, -7.4, 1.4, -7.4, 1.2, '3E3E34')
    k.beam(1.6, 29, 7.4, 1.4, -7.4, 1.2, '3E3E34')
    k.at(0, 16.4, -10.4, 1.2, 29, 1.2, '3E3E34', rot=('x', 7))
    k.at(0, 30, -7.4, 4, 2.4, 4, '626252')
    k.at(0, 32.6, -7.4, 3.2, 3, 3.2, 'DDD2B6')
    k.at(0, 33.4, -3.4, 1.8, 1.8, 6.4, '3E3E34')
    k.at(0, 33.4, -0.2, 2.6, 2.6, 0.8, 'F4EEDC')
    for i in range(6):
        k.at(9.6, 3 + i * 5.4, 2, 1.2, 5.4, 1.2, 'F4EEDC' if i % 2 else 'C03A30')


@shell('lastreading_washer', 'biped', lift=16)
def lastreading_washer(k):
    """A heavy rubber apron that stands out round the knees, wide boots, a pressure tank of lead on his back and a hose looped round it."""
    rubber, deep, lead, hose = '8A7C2C', '5A501A', '525C6A', '2E2808'
    k.at(0, 9.4, 4, 10, 10, 1.4, deep)
    k.at(0, 3.6, 4.6, 11.6, 3.6, 1.4, deep)
    k.at(0, 8, -3.6, 9.6, 11, 1.2, rubber)
    for sx in (-1, 1):
        k.at(sx * 2, 1.6, 0.4, 5.4, 3.2, 6.6, deep)
    k.ring(21, 3.2, 14, 2.6, lead, segs=8, cz=-7)
    k.at(0, 28.6, -7, 5.4, 1.6, 5.4, '2A3038')
    k.at(0, 14, -7, 7, 1.6, 7, '2A3038')
    k.at(0, 30.2, -7, 1.6, 1.6, 1.6, 'F2C41E')
    k.ring(19, 4.8, 1.6, 1.4, hose, segs=8, cz=-7)
    k.ring(23, 4.8, 1.6, 1.4, hose, segs=8, cz=-7)
    k.at(-6.8, 13, -4, 1.4, 1.4, 6.4, hose)
    k.at(-7.4, 9, -1, 1.4, 8, 1.4, hose)


@shell('lastreading_watchman', 'biped', lift=16)
def lastreading_watchman(k):
    """A lead lined pack with the warning sign on it, a tall aerial with a red lamp on the end and a hand lamp bracket on one shoulder."""
    lead, deep, ash = '868078', '525C6A', 'B8B4AC'
    k.at(0, 17.6, -5.6, 8.8, 11.6, 3.6, deep)
    k.at(0, 17.6, -7.6, 7.2, 9.6, 0.8, lead)
    k.at(0, 17.6, -8.2, 3.2, 3.2, 0.6, 'F2C41E')
    k.at(0, 17.6, -8.5, 1.2, 1.2, 0.6, '2A3038')
    k.at(0, 24.6, -5.6, 7, 1.6, 3, ash)
    k.at(3.4, 36, -5.6, 0.8, 22, 0.8, '525C6A')
    k.at(3.4, 46.8, -5.6, 1.6, 1.6, 1.6, 'D83A2A', glow=True)
    k.at(-3.4, 31, -5.6, 0.8, 12, 0.8, '525C6A')
    k.at(0, 11, -5.2, 6, 1.4, 2.4, deep)
    k.at(-6.4, 28.4, 0, 3.6, 1.6, 4.4, deep)
    k.at(-6.4, 30.4, 0, 1.2, 3, 1.2, deep)


@shell('hangingsea_drifter', 'biped', lift=16)
def hangingsea_drifter(k):
    """A life ring round his hips in red and white, coils of rope on the shoulder and an oar carried slanting across his back."""
    for i in range(8):
        a = math.radians(i * 45)
        k.at(7.6 * math.cos(a), 12.8, 7.6 * math.sin(a), 3, 2.6, 4.4, 'F0F0F0' if i % 2 else 'C03A30', rot=('y', -math.degrees(a)))
    k.at(-7.4, 28, -1, 1, 1, 3.6, 'D2B880')
    k.ring(28, 2.2, 2.4, 1.2, 'D2B880', segs=8, cx=-7, cz=-1)
    k.ring(30.4, 2.2, 2.4, 1.2, 'B59A6A', segs=8, cx=-7, cz=-1)
    k.beam(-7, 2, 5, 37, -6.8, 1.2, '8A724A')
    k.at(5.8, 41, -6.8, 3.4, 7, 0.8, 'A88C58', rot=('z', -16))
    k.at(0, 9.4, -4, 8.8, 5, 1.6, '645E28')


@shell('lung_wheezer', 'biped', lift=16)
def lung_wheezer(k):
    """A ribcage of bone that stands out past the smock on both sides, a hooped pair of breathing canisters on the back and a bellows."""
    for i in range(5):
        y = 14 + i * 2.2
        w = 5.6 + (2 - abs(i - 2)) * 0.9
        for sx in (-1, 1):
            k.at(sx * w, y, 0.4, 1.4, 1, 6.4 - i * 0.2, 'E2D0B8' if i % 2 else 'FAF0E2')
        k.at(0, y, 3.2, w * 2, 0.9, 1, 'D0688A')
    k.at(0, 19, -2.6, 1.2, 12, 1.2, 'B49C84')
    for sx in (-1, 1):
        k.ring(19, 2, 13, 1.8, 'D0688A', segs=8, cx=sx * 3.2, cz=-6.4)
        k.at(sx * 3.2, 26.2, -6.4, 3, 1.4, 3, '96385A')
    k.at(0, 24, -6.4, 8, 1.2, 1.4, 'F4A0B8')
    for i in range(4):
        k.at(0, 13 + i * 1.8, -4.6, 4.4 + (i % 2) * 1.6, 1.2, 2.2, 'F4A0B8' if i % 2 else '96385A')


@shell('orrery_nudger', 'biped', lift=16)
def orrery_nudger(k):
    """A lamplighter's long coat and the pole he kept: a pole taller than he is held upright at his side with a brass hook and a lit wick."""
    skirt(k, '3E4660', '2A3048', '58607C')
    k.at(10, 22.4, 1.6, 1.2, 44.8, 1.2, '8A6A30')
    k.at(10, 45.2, 1.6, 2.4, 1, 2.4, 'D0A458')
    k.at(8.2, 46.3, 1.6, 4.86, 1, 1, 'D0A458', rot=('z', -21.25))
    k.at(6.4, 45.6, 1.6, 1.6, 1.6, 1.6, 'FFE8A0', glow=True)
    k.at(10, 33, 1.6, 1.8, 0.8, 1.8, 'D0A458')
