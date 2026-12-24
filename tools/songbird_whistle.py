"""The kill whistle of The Songbird's Requiem: six takes of a person whistling a short phrase that does not finish.

    python tools/songbird_whistle.py            writes WAVs to build/sound-lab, OGGs to the pack, sounds.json and the spectrograms
    python tools/songbird_whistle.py --lab      WAVs, spectrograms and the report only, nothing in the pack

Standard library and numpy for the sound, PIL for the pictures, ffmpeg for the OGG (mono, Vorbis quality 5, 44.1 kHz).
How it is put together:

  * a source and filter model: a near sine at the pitch, a faint second harmonic, and breath noise pushed through a band that
    follows the pitch (noise times a cosine at the pitch, then low passed), with more air on the attack and in the release;
  * the pitch scoops up into each note, drifts on a slow random walk and wavers with a vibrato whose rate and depth wander;
  * notes sit a few tens of cents off any scale, have uneven lengths, a soft attack and a ragged release;
  * a quiet breath in before the phrase, now and then a small crack or squeak, a room of 0.3 to 0.6 seconds round it;
  * the phrase sags and ends a little unfinished, and about 0.8 seconds later something far off starts to answer and stops short.

Every take is seeded, so the same command writes the same bytes.
"""
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / 'src/main/resources/assets/civilcraft'
OGG = PACK / 'sounds/songbird'
LAB = ROOT / 'build/sound-lab'
SHEETS = ROOT / 'build/sheets'
EVENT = 'songbird.whistle'
TAKES = 6
SR = 44100
PEAK = 0.708  # minus 3 dB


def cents(c):
    return 2.0 ** (c / 1200.0)


def smooth_noise(rng, n, hz, seconds_scale=1.0):
    """Slow random wander: noise at about hz points a second, joined with a smooth curve."""
    pts = max(4, int(n / SR * hz) + 3)
    knots = rng.standard_normal(pts)
    x = np.linspace(0, pts - 1, n)
    i = np.floor(x).astype(int).clip(0, pts - 2)
    f = x - i
    f = f * f * (3 - 2 * f)
    return knots[i] * (1 - f) + knots[i + 1] * f


def lowpass(x, cutoff):
    """A brick wall low pass done in the frequency domain, softened by a short taper so it does not ring."""
    spec = np.fft.rfft(x)
    freq = np.fft.rfftfreq(len(x), 1 / SR)
    gain = 1 / (1 + (freq / cutoff) ** 6)
    return np.fft.irfft(spec * gain, len(x))


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def note(rng, f0, dur, lift, last=False, answer=False):
    """One whistled note starting a little under f0 and scooping into it. Returns audio shaped by hand."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    share = t / dur
    # the scoop: starts 60 to 140 cents under, closes in fast, then settles
    scoop = -rng.uniform(60, 140) * np.exp(-t / rng.uniform(0.035, 0.07))
    drift = smooth_noise(rng, n, 3.0) * 9 + smooth_noise(rng, n, 9.0) * 3
    sag = -share * (rng.uniform(25, 70) if not last else rng.uniform(110, 190)) * (share ** (0.8 if last else 1.0))
    # vibrato: 4 to 6 Hz, growing late in the note, its rate and depth wandering
    rate = 5.0 + smooth_noise(rng, n, 1.5) * 0.45
    phase_v = 2 * np.pi * np.cumsum(rate) / SR + rng.uniform(0, 6.28)
    depth = (4 + 20 * share ** 1.5) * (0.6 + 0.4 * np.abs(smooth_noise(rng, n, 1.2)))
    vib = np.sin(phase_v) * depth
    pitch_c = lift + scoop + drift + sag + vib
    # a crack: now and then the pitch skips up for a few hundredths of a second
    if rng.random() < (0.22 if not answer else 0.0) and dur > 0.2:
        at = int(rng.uniform(0.35, 0.8) * n)
        w = int(rng.uniform(0.02, 0.045) * SR)
        bump = np.zeros(n)
        bump[at:at + w] = rng.uniform(260, 520) * np.hanning(min(w, n - at))
        pitch_c = pitch_c + bump
    f = f0 * cents(1) ** pitch_c
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.035 * np.sin(2 * ph + rng.uniform(0, 6)) + 0.008 * np.sin(3 * ph)
    # amplitude by hand: a soft attack that is not the same twice, a body that breathes, a ragged release
    attack = rng.uniform(0.035, 0.075)
    release = rng.uniform(0.05, 0.11) if not last else rng.uniform(0.16, 0.26)
    env = np.minimum(1, t / attack) ** 1.6
    env *= np.minimum(1, (dur - t) / release) ** (1.3 if not last else 2.2)
    env *= 1 + 0.06 * smooth_noise(rng, n, 6.0) + 0.1 * np.sin(phase_v + 1.1) * share
    if last:
        env *= 1 - 0.35 * share
    env = np.clip(env, 0, None)
    # breath: noise through a band that follows the pitch (heterodyne and low pass), plus air on the attack and release
    raw, raw2 = rng.standard_normal(n), rng.standard_normal(n)
    cut = rng.uniform(110, 190)
    band = lowpass(raw * 2 * np.cos(ph), cut) * np.cos(ph) + lowpass(raw2 * 2 * np.sin(ph), cut) * np.sin(ph)
    air = highpass(rng.standard_normal(n), 3500)
    air = lowpass(air, 6500)
    swell = np.exp(-t / 0.09) * 0.9 + np.exp(-np.maximum(dur - t, 0) / 0.07) * 0.5 + 0.08
    breath = band * (0.30 + 0.25 * swell) * (1 + 0.5 * smooth_noise(rng, n, 5)) + air * 0.009 * swell
    sound = (tone * 0.55 + breath) * env
    if last:
        sound[-int(0.05 * SR):] *= np.linspace(1, 0.25, int(0.05 * SR)) ** 2
    return sound


def inhale(rng, dur):
    """The breath taken before the phrase: filtered air that swells and is cut off by the first note."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    air = highpass(lowpass(rng.standard_normal(n), 4200), 700)
    env = np.minimum(1, t / (dur * 0.8)) ** 2.2 * np.minimum(1, (dur - t) / 0.02)
    return air * env * 0.07


def phrase(rng, base, answer=False):
    """Two to four notes. The line sags and ends where a tune would not."""
    count = int(rng.integers(2, 5)) if not answer else 2
    steps = [0.0]
    for _ in range(count - 1):
        steps.append(steps[-1] + float(rng.choice([-210, -150, -95, 140, 190, 280, 340])) + rng.normal(0, 28))
    steps = [s - 22 * i for i, s in enumerate(steps)]  # the whole thing leans downhill
    if not answer and count >= 3 and steps[-1] > steps[-2]:
        steps[-1] = steps[-2] - rng.uniform(80, 170)  # the last note falls away from the one before
    # a note held too long somewhere in the middle, the others short and not alike
    lengths = [float(rng.uniform(0.13, 0.31)) for _ in range(count)]
    lengths[int(rng.integers(0, count))] *= rng.uniform(1.6, 2.1)
    lengths[-1] = max(lengths[-1], 0.34) * rng.uniform(1.0, 1.4)
    out, at = [], 0.0
    for i in range(count):
        gap = rng.uniform(0.02, 0.09) if i else 0.0
        at += gap
        out.append((at, note(rng, base, lengths[i], steps[i], last=i == count - 1, answer=answer)))
        at += lengths[i]
    n = int((at + 0.1) * SR)
    mix = np.zeros(n)
    for start, snd in out:
        i = int(start * SR)
        mix[i:i + len(snd)] += snd[:n - i]
    return mix


def room(rng, x, tail, wet):
    """A small room: early reflections off a few walls and a tail of decaying, darkened noise. 0.3 to 0.6 seconds."""
    n = int(tail * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t / (tail / 5.5))
    ir = lowpass(ir, 5200)
    early = np.zeros(n)
    for d, g in ((0.007, 0.55), (0.0113, 0.4), (0.0171, 0.33), (0.0239, 0.22), (0.031, 0.15)):
        early[int(d * SR * rng.uniform(0.9, 1.1))] += g * rng.choice([-1, 1])
    ir = ir * 0.07 + early
    spec = np.fft.rfft(np.concatenate([x, np.zeros(n)]))
    wet_sig = np.fft.irfft(spec * np.fft.rfft(ir, len(x) + n), len(x) + n)
    dry = np.concatenate([x, np.zeros(n)])
    return dry + wet_sig * wet


def far(x):
    """What a long way off does to a sound: the top goes, the edges blur and it gets quiet."""
    spec = np.fft.rfft(x)
    freq = np.fft.rfftfreq(len(x), 1 / SR)
    gain = 1 / (1 + (freq / 2600) ** 4)
    y = np.fft.irfft(spec * gain, len(x))
    k = int(0.004 * SR)
    return np.convolve(y, np.ones(k) / k, mode='same')


def take(index):
    rng = np.random.default_rng(1986 * 100 + index)
    base = float(rng.uniform(1480, 2150))
    breath_in = inhale(rng, rng.uniform(0.16, 0.3))
    main = phrase(rng, base)
    gap = rng.uniform(0.04, 0.09)
    near = np.concatenate([breath_in, np.zeros(int(gap * SR)), main])
    near = room(rng, near, rng.uniform(0.32, 0.55), 0.22)
    # far off, about 0.8 seconds after the last note: the start of the phrase again, a little sharp and a little slow, and then nothing
    reply = phrase(rng, base * cents(rng.uniform(25, 75)), answer=True)
    reply = reply[:int(len(reply) * rng.uniform(0.62, 0.9))]
    reply = reply[:-int(0.05 * SR)] if len(reply) > 0.2 * SR else reply
    reply = room(rng, far(reply), 0.7, 0.9) * 0.085
    start = len(near) - int(0.45 * SR) + int(rng.uniform(0.72, 0.9) * SR)
    out = np.zeros(max(len(near), start + len(reply)) + int(0.2 * SR))
    out[:len(near)] += near
    out[start:start + len(reply)] += reply
    # the sound dies into the room, not into a cut
    fade = int(0.25 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    out -= np.mean(out)
    out = highpass(out, 260)
    out *= PEAK / np.max(np.abs(out))
    return out, base, start / SR


def write_wav(path, x):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


def spectrogram(x, name, note_text):
    """A spectrogram with the pitch track picked out of the audio itself, written as a png."""
    win, hop = 2048, 256
    window = np.hanning(win)
    frames = [x[i:i + win] * window for i in range(0, len(x) - win, hop)]
    spec = np.abs(np.fft.rfft(np.array(frames), axis=1)).T
    freq = np.fft.rfftfreq(win, 1 / SR)
    keep = freq <= 6000
    db = 20 * np.log10(spec[keep] + 1e-6)
    db = np.clip((db - (db.max() - 80)) / 80, 0, 1)
    w, h = db.shape[1], db.shape[0]
    img = (np.flipud(db) * 255).astype(np.uint8)
    base = Image.fromarray(img).convert('RGB')
    arr = np.asarray(base).astype(float)
    arr = np.stack([arr[..., 0] * 0.9, arr[..., 1] * 0.75 + 20, arr[..., 2] * 0.5 + 50], axis=-1).clip(0, 255).astype(np.uint8)
    scale_x, scale_y = 1, 2
    big = Image.fromarray(arr).resize((w * scale_x, h * scale_y), Image.NEAREST)
    draw = ImageDraw.Draw(big)
    band = (freq[keep] >= 900) & (freq[keep] <= 3600)
    track = []
    for k in range(w):
        col = spec[keep][:, k]
        peak = col[band].max()
        if peak > 0.04 * spec.max():
            track.append((k * scale_x, (h - 1 - (np.argmax(np.where(band, col, 0)))) * scale_y))
        else:
            track.append(None)
    for a, b in zip(track, track[1:]):
        if a and b and abs(a[1] - b[1]) < 40:
            draw.line([a, b], fill=(255, 210, 90), width=1)
    for hz in (1000, 2000, 3000, 4000, 5000):
        y = (h - 1 - int(hz / (freq[1]))) * scale_y
        draw.line([(0, y), (12, y)], fill=(255, 255, 255))
        draw.text((16, y - 5), f'{hz // 1000} kHz', fill=(255, 255, 255))
    secs = len(x) / SR
    for s in range(int(secs) + 1):
        px = int(s * SR / hop) * scale_x
        draw.line([(px, big.height - 10), (px, big.height)], fill=(255, 255, 255))
        draw.text((px + 3, big.height - 14), f'{s} s', fill=(255, 255, 255))
    draw.text((6, 4), f'{name}  {note_text}', fill=(255, 255, 255))
    return big


def encode(wav, ogg):
    ogg.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(wav), '-ac', '1', '-ar', '44100', '-c:a', 'libvorbis', '-q:a', '5',
                    '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', str(ogg)], check=True)


def main():
    lab_only = '--lab' in sys.argv
    LAB.mkdir(parents=True, exist_ok=True)
    SHEETS.mkdir(parents=True, exist_ok=True)
    report = []
    for i in range(1, TAKES + 1):
        x, base, answer_at = take(i)
        wav = LAB / f'whistle_{i}.wav'
        write_wav(wav, x)
        rms = 20 * math.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
        peak = 20 * math.log10(np.max(np.abs(x)))
        text = f'base {base:.0f} Hz, {len(x) / SR:.2f} s, peak {peak:.1f} dB, rms {rms:.1f} dB, far answer from {answer_at:.2f} s'
        spectrogram(x, f'whistle_{i}', text).save(SHEETS / f'songbird_whistle_{i}.png')
        report.append((i, text))
        if not lab_only:
            encode(wav, OGG / f'whistle_{i}.ogg')
    if not lab_only:
        path = PACK / 'sounds.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        data[EVENT] = {'sounds': [{'name': f'civilcraft:songbird/whistle_{i}', 'volume': 0.9, 'attenuation_distance': 24} for i in range(1, TAKES + 1)]}
        path.write_text(json.dumps(data, indent='\t') + '\n', encoding='utf-8', newline='\n')
    for i, text in report:
        print(f'whistle_{i}: {text}')


if __name__ == '__main__':
    main()
