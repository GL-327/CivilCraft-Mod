"""Offline composite of the slash, telegraph, shockwave and meteor at six moments each, over a dark and a light ground.

    python tools/vfx_sheet.py build/sheets/vfx-effects.png

It draws the real sprites from tools/fx.py with the same timing maths as com.civilcraft.vfx.Timing, in a flat plan or side view.
It is a check on the art and the timing, not a screenshot of the game: block displays are drawn as plain shapes.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fx  # noqa: E402

CELL = 200
SCALE = 4          # pixels per block in the cell
BG = ((30, 34, 48), (176, 182, 168))
_cache = {}


def sprite(name):
    if name not in _cache:
        arr, size, _ = fx.draw(name)
        _cache[name] = Image.fromarray(arr[:size], 'RGBA')
    return _cache[name]


def tint(img, rgb, k=1.0):
    r, g, b, a = [np.asarray(c, float) for c in img.convert('RGBA').split()]
    out = np.dstack([r / 255 * rgb[0] * k, g / 255 * rgb[1] * k, b / 255 * rgb[2] * k, a]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def lighten(rgb, k):
    return tuple(int(c + (255 - c) * k) for c in rgb)


def out_cubic(t):
    t = min(1, max(0, t))
    return 1 - (1 - t) ** 3


def in_out_sine(t):
    return 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, t)))


def front_delay(share, total):
    return round(total * (1 - (1 - min(1, max(0, share))) ** (1 / 3)))


def swing_frame(tick, steps):
    if tick <= steps:
        return max(0, min(4, int(max(0, tick) * 5 // (steps + 1))))
    return min(7, 5 + tick - steps - 1)


def reveal(share, ticks):
    if ticks < 8:
        return 1
    return round(2 + in_out_sine(share) * (ticks - 6))


def paste(canvas, img, cx, cy, px, rot=0.0):
    """Sprite img scaled to px pixels across, turned clockwise by rot degrees, centred on cx, cy. Nearest, so the pixels stay hard."""
    big = img.resize((max(1, int(px)),) * 2, Image.NEAREST)
    if rot:
        big = big.rotate(-rot, Image.NEAREST, expand=True)
    canvas.alpha_composite(big, (int(cx - big.width / 2), int(cy - big.height / 2)))


# slash

def slash_cell(moment, bg):
    steps, frm, to, radius = 4, -60.0, 60.0, 8.0
    im = Image.new('RGBA', (CELL, CELL), bg + (255,))
    colour = (110, 200, 255)
    cx, cy = CELL / 2, CELL * 0.78
    sweep = to - frm
    size = radius * 0.95 * 32 / 13.5
    d = ImageDraw.Draw(im)
    tick = moment
    share = out_cubic(min(tick - 1, steps) / steps) if tick >= 2 else 0
    angle = frm + sweep * share if tick >= 2 else frm - 8
    if tick <= steps + 1:
        frame = swing_frame(tick - 1, steps) if tick >= 2 else 0
    else:
        frame = swing_frame(steps + (tick - steps - 1), steps)
        angle = to
    if tick >= 2:
        psi = angle - 62
        paste(im, tint(sprite(f'swing_{frame}'), colour), cx, cy, size * SCALE, psi)
        paste(im, tint(sprite(f'swing_core_{frame}'), lighten(colour, 0.8)), cx, cy, size * SCALE * 1.01, psi)
        if 1 <= tick - 1 <= steps + 1 and frame < 5:
            for k in range(3):
                a = frm + sweep * out_cubic(min(steps, max(1, (k + 1) * steps / 4 + 1)) / steps)
                if tick - 1 >= (k + 1) * steps / 4 + 1:
                    fly = min(1.0, (tick - 1 - (k + 1) * steps / 4 - 1) / 3 + 0.2)
                    px = cx + math.sin(math.radians(a + 14 * fly)) * radius * (1.1 + 0.1 * k) * SCALE
                    py = cy - math.cos(math.radians(a + 14 * fly)) * radius * (1.1 + 0.1 * k) * SCALE + fly * 10
                    paste(im, tint(sprite('spark' if k % 2 == 0 else 'ember'), lighten(colour, 0.8)), px, py, 12)
    if tick <= steps + 2:
        bx = cx + math.sin(math.radians(angle)) * radius * 0.75 * SCALE
        by = cy - math.cos(math.radians(angle)) * radius * 0.75 * SCALE
        tx = cx + math.sin(math.radians(angle)) * radius * 1.0 * SCALE
        ty = cy - math.cos(math.radians(angle)) * radius * 1.0 * SCALE
        d.line([(bx, by), (tx, ty)], fill=(205, 210, 220, 255), width=4)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(120, 120, 130, 255))
    return im


# telegraph

def telegraph_cell(kind, age, bg, ticks=20):
    im = Image.new('RGBA', (CELL, CELL), bg + (255,))
    d = ImageDraw.Draw(im)
    grid = (96, 120, 80) if bg[0] < 100 else (128, 150, 104)
    for gx in range(0, CELL, 20):
        for gy in range(0, CELL, 20):
            if (gx // 20 + gy // 20) % 2:
                d.rectangle([gx, gy, gx + 19, gy + 19], fill=tuple(int(c * 0.9) for c in bg) + (255,))
    colour = (255, 120, 40)
    wash = tuple(int(c * 0.5) for c in colour)
    cx, cy = CELL / 2, CELL / 2
    if kind == 'circle':
        r = 5.0
        inside = lambda x, y: math.hypot(x, y) <= r
        share = lambda x, y: 1 - min(1, math.hypot(x, y) / r)
        ox, oy, ang = 0, 0, 0
    else:
        r = 8.0
        ox, oy = -3.2, 2.6   # cone origin, opening to the right-up
        a0 = math.radians(-20)
        inside = lambda x, y: (math.hypot(x - ox, y - oy) <= r and abs(math.atan2(-(y - oy), x - ox) - a0) <= math.radians(35))
        share = lambda x, y: min(1, math.hypot(x - ox, y - oy) / r)
    flash = age >= ticks
    stage = 2 if ticks - age <= 4 else (1 if (ticks - age) * 3 <= ticks else 0)
    after = age - ticks
    step = 0.25
    n = int(CELL / SCALE / step)
    for i in range(n):
        for j in range(n):
            x = -CELL / SCALE / 2 + i * step
            y = -CELL / SCALE / 2 + j * step
            if not inside(x + step / 2, y + step / 2):
                continue
            filled = reveal(share(x, y), ticks) <= age
            col = wash
            if flash and after < 2:
                col = (255, 255, 255)
            elif filled:
                col = colour if not flash else tuple(int(c * 0.9) for c in colour)
            if after >= 5:
                continue
            px, py = cx + x * SCALE, cy + y * SCALE
            d.rectangle([px, py, px + step * SCALE, py + step * SCALE], fill=col + (255,))
    # rim: a ring of short strips
    if after < 5:
        rimc = colour if stage == 0 else (lighten(colour, 0.45) if stage == 1 else (255, 255, 255))
        if flash:
            rimc = (255, 255, 255) if after < 2 else colour
        w = 3 if not flash else 7
        if kind == 'circle':
            d.ellipse([cx - r * SCALE, cy - r * SCALE, cx + r * SCALE, cy + r * SCALE], outline=rimc + (255,), width=w)
        else:
            pts = [(cx + ox * SCALE, cy + oy * SCALE)]
            for k in range(0, 71, 5):
                a = a0 + math.radians(-35 + k)
                pts.append((cx + (ox + math.cos(a) * r) * SCALE, cy + (oy - math.sin(a) * r) * SCALE))
            pts.append(pts[0])
            d.line(pts, fill=rimc + (255,), width=w)
    return im


# shockwave

def shock_cell(tick, bg, radius=6.0, waves=3, gap=3):
    im = Image.new('RGBA', (CELL, CELL), bg + (255,))
    d = ImageDraw.Draw(im)
    cx, cy = CELL / 2, CELL / 2
    run = max(4, gap * waves + 2)
    dust = (217, 208, 190)
    # the flat dust ring on the front
    t = tick / (run + 4)
    r = out_cubic(t) * radius
    frame = min(5, int(t * 6))
    if tick >= 1 and t <= 1.2:
        paste(im, tint(sprite(f'ring_wave_{frame}'), dust), cx, cy, max(8, r * 2 * SCALE * 1.05))
    for w in range(waves):
        share = (w + 1) / waves
        delay = max(1, front_delay(share, run))
        rr = radius * share
        phase = tick - delay
        if phase < -1 or phase > 11:
            continue
        lift = 0
        if phase == 0:
            lift = -0.1
        elif 1 <= phase < 4:
            lift = (phase / 3) * 0.7
        elif 4 <= phase < 9:
            lift = 0.7 * (1 - (phase - 4) / 4.0) if phase >= 5 else 0.7
        count = int(2 * math.pi * rr / 1.15)
        for k in range(count):
            a = 2 * math.pi * k / count
            wob = 0.5 + 0.5 * math.sin(3 * a + 0.8) * math.cos(5 * a)
            h = lift * (0.55 + 0.45 * wob + 0.2)
            px, py = cx + math.cos(a) * rr * SCALE, cy + math.sin(a) * rr * SCALE
            s = 4.6 * (1.0 + (0.5 * wob if lift > 0.2 else 0))
            shade = int(max(0, min(255, 120 + 170 * h)))
            d.rectangle([px - s, py - s, px + s, py + s], fill=(shade * 3 // 4, shade, shade // 2, 255), outline=(40, 50, 30, 255))
        if phase >= 6:
            for k in range(0, count, 5):
                a = 2 * math.pi * k / count
                px, py = cx + math.cos(a) * rr * SCALE, cy + math.sin(a) * rr * SCALE
                d.ellipse([px - 4, py - 4, px + 4, py + 4], outline=dust + (255,))
    return im


# meteor

def meteor_cell(moment, bg, fall=28, size=3.0):
    im = Image.new('RGBA', (CELL, CELL), bg + (255,))
    d = ImageDraw.Draw(im)
    ground = CELL * 0.82
    cx = CELL * 0.5
    colour = (255, 122, 26)
    reach = size * 2.4
    kind, t = moment
    d.rectangle([0, ground, CELL, CELL], fill=tuple(int(c * 0.82) for c in bg) + (255,))
    d.line([(0, ground), (CELL, ground)], fill=tuple(int(c * 0.6) for c in bg) + (255,), width=2)
    if kind == 'fall':
        p = t * t
        tt = t
        # marker closes in
        closing = 1 + 0.5 * (1 - in_out_sine(tt))
        rr = reach * 2 * 32 / 30 * SCALE * 0.5 * closing
        m = tint(sprite('target_ring'), colour).resize((int(rr * 2), int(rr * 0.7)), Image.NEAREST)
        im.alpha_composite(m, (int(cx - rr), int(ground - rr * 0.35)))
        # position: slant from upper right
        mx = cx + (1 - p) * 60
        my = ground - 18 - (1 - p) * 140
        back = (0.45, -0.9)
        length = (12 + size * 3) * (0.45 + 0.55 * p) * 3.4
        paste(im, tint(sprite('glow_wide'), colour), mx, my, size * 3.2 * 0.8 * SCALE * 0.9)
        for i, (wd, ln) in enumerate(zip((1.0, 0.75, 0.5, 0.3), (0.4, 0.6, 0.85, 1.0))):
            col = lighten(colour, 0.16 * i)
            w = size * wd * SCALE * 0.45
            ex, ey = mx + back[0] * length * ln, my + back[1] * length * ln
            nx, ny = -back[1], back[0]
            d.polygon([(mx + nx * w, my + ny * w), (mx - nx * w, my - ny * w), (ex, ey)], fill=col + (255,))
        w = size * 0.16 * SCALE * 0.45
        ex, ey = mx + back[0] * length * 0.8, my + back[1] * length * 0.8
        d.polygon([(mx + back[1] * -w, my + back[0] * w), (mx + back[1] * w, my - back[0] * w), (ex, ey)], fill=lighten(colour, 0.85) + (255,))
        s = size * SCALE * 0.55
        d.rectangle([mx - s, my - s, mx + s, my + s], fill=(110, 36, 18, 255), outline=(255, 150, 40, 255), width=3)
        d.rectangle([mx - s * 0.5, my - s * 0.4, mx + s * 0.1, my + s * 0.2], fill=(255, 140, 30, 255))
        for k in range(3):
            al = length * (0.2 + 0.25 * k) * 0.8
            paste(im, tint(sprite('ember'), lighten(colour, 0.3)), mx + back[0] * al + 8 * k - 8, my + back[1] * al, 14 - 3 * k)
    else:
        age = t   # ticks after landing
        # scorch always there once landed
        cool = min(1, age / 50)
        scol = tuple(int(a + (b - a) * cool) for a, b in zip((255, 154, 64), (46, 40, 36)))
        f = 0 if age < 18 else 1 if age < 34 else 2 if age < 48 else 3
        sc = tint(sprite(f'scorch_{f}'), scol).resize((int(size * 2.2 * SCALE), int(size * 2.2 * SCALE * 0.45)), Image.NEAREST)
        shrink = 1 if age < 58 else 0.6
        sc = sc.resize((max(1, int(sc.width * shrink)), max(1, int(sc.height * shrink))), Image.NEAREST)
        im.alpha_composite(sc, (int(cx - sc.width / 2), int(ground - sc.height / 2)))
        if age <= 2:
            rr = reach * 2 * SCALE * 0.55
            mk = tint(sprite('target_ring'), (255, 255, 255)).resize((int(rr * 2), int(rr * 0.7)), Image.NEAREST)
            im.alpha_composite(mk, (int(cx - rr), int(ground - rr * 0.35)))
        if age <= 7:
            frame = min(5, int(age / 7 * 6))
            paste(im, tint(sprite(f'flash_burst_{frame}'), lighten(colour, 0.6)), cx, ground - 40, size * 2.2 * SCALE * 1.2)
        if 1 <= age <= 14:
            frame = min(5, int(age / 14 * 6))
            rr = out_cubic(age / 14) * size * 3.2 * SCALE
            rg = tint(sprite(f'ring_wave_{frame}'), colour).resize((int(rr * 2), int(rr * 0.7)), Image.NEAREST)
            im.alpha_composite(rg, (int(cx - rr), int(ground - rr * 0.35)))
        if 3 <= age <= 22:
            frame = min(5, int((age - 3) / 19 * 6))
            paste(im, tint(sprite(f'puff_smoke_{frame}'), (96, 90, 84)), cx - 8, ground - 24 - age, size * 2.4 * SCALE * 0.9)
            paste(im, tint(sprite(f'puff_smoke_{frame}'), (110, 104, 98)), cx + 14, ground - 50 - age, size * 1.8 * SCALE * 0.9)
        if 0 <= age <= 20:
            for k in range(8):
                a = k * 0.8 + 0.3
                v = out_cubic(age / 20)
                px, py = cx + math.cos(a) * 60 * v, ground - 10 - abs(math.sin(a)) * 80 * v + 50 * v * v
                d.rectangle([px - 3, py - 3, px + 3, py + 3], fill=(120, 44, 20, 255))
    return im


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('build/sheets/vfx-effects.png')
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        ('slash', 9, [lambda b, m=m: slash_cell(m, b) for m in (1, 2, 3, 4, 5, 6, 8, 9)]),
        ('telegraph circle', 16, [lambda b, a=a: telegraph_cell('circle', a, b) for a in (0, 5, 10, 15, 19, 20, 22, 25)]),
        ('telegraph cone', 14, [lambda b, a=a: telegraph_cell('cone', a, b) for a in (0, 5, 10, 15, 19, 20, 22, 25)]),
        ('shockwave', 14, [lambda b, t=t: shock_cell(t, b) for t in (1, 3, 5, 8, 11, 14, 18, 22)]),
        ('meteor', 7, [lambda b, m=m: meteor_cell(m, b) for m in (('fall', 0.15), ('fall', 0.45), ('fall', 0.75), ('fall', 1.0), ('land', 1), ('land', 6), ('land', 20), ('land', 55))]),
    ]
    cols = 8
    pad = 6
    w = cols * (CELL + pad)
    sheet = Image.new('RGBA', (w * 2 + pad, len(rows) * (CELL + pad) + pad), (12, 12, 16, 255))
    for side, bg in enumerate(BG):
        for r, (_, scale, makers) in enumerate(rows):
            globals()['SCALE'] = scale
            for c, make in enumerate(makers):
                sheet.alpha_composite(make(bg), (side * (w + pad) + c * (CELL + pad) + pad, r * (CELL + pad) + pad))
    sheet.convert('RGB').save(out)
    print(out, sheet.size)


if __name__ == '__main__':
    main()
