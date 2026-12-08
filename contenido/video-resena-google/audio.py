"""Genera la banda sonora original del video (musica + efectos sincronizados).

Uso: python3 audio.py <events.json> <salida.wav>
Todo se sintetiza aca (sin samples de terceros): pad, pulsos, bajo, bateria suave
y efectos (toques, estrellas, tipeo, golpe de martillo, campanita de exito).
"""
import json
import sys

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 48000
DUR = 40.0
N = int(SR * DUR)
rng = np.random.default_rng(7)

BPM = 100
BEAT = 60 / BPM          # 0.6 s
BAR = BEAT * 4           # 2.4 s
BEAT_IN = 7.2            # entra el pulso (barra 3)
BEAT_OUT = 33.6          # sale el pulso (barra 14)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_adsr(n, a, d, s, r, sr=SR):
    a_n, d_n, r_n = int(a * sr), int(d * sr), int(r * sr)
    s_n = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([
        np.linspace(0, 1, max(a_n, 1)),
        np.linspace(1, s, max(d_n, 1)),
        np.full(s_n, s),
        np.linspace(s, 0, max(r_n, 1)),
    ])
    return e[:n] if len(e) >= n else np.pad(e, (0, n - len(e)))


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def add(buf, sig, t, pan=0.0, gain=1.0):
    """Suma una senal mono en buf estereo en el tiempo t con paneo (-1..1)."""
    i = int(t * SR)
    if i >= buf.shape[1] or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]
        i = 0
    j = min(buf.shape[1], i + len(sig))
    s = sig[: j - i] * gain
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    buf[0, i:j] += s * l * 1.4142
    buf[1, i:j] += s * r * 1.4142


def tt(d):
    return np.arange(int(d * SR)) / SR


# ---------------------------------------------------------------- musica
CHORDS = {
    'D':  (38, [54, 57, 61, 64]),
    'Bm': (35, [54, 57, 59, 62]),
    'G':  (31, [54, 55, 59, 62]),
    'A':  (33, [52, 57, 59, 61]),
    'Df': (38, [50, 54, 57, 61, 64]),
}
PROG = ['D', 'Bm', 'G', 'A'] * 4 + ['Df']   # 17 barras


def pad_voice(f, d):
    t = tt(d)
    x = np.zeros_like(t)
    for det in (-0.0025, 0.0025):
        ph = rng.random() * 6.28
        for h in range(1, 8):
            x += np.sin(2 * np.pi * f * (1 + det) * h * t + ph * h) / (h ** 1.6)
    return x


def pluck(f, d=0.9, bright=0.35):
    t = tt(d)
    e = np.exp(-t / 0.28) * np.minimum(1, t / 0.004)
    x = np.sin(2 * np.pi * f * t) + bright * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.12) \
        + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t / 0.07)
    return x * e


def build_music():
    pad = np.zeros((2, N))
    plk = np.zeros((2, N))
    bass = np.zeros((2, N))
    drums = np.zeros((2, N))

    for b, name in enumerate(PROG):
        t0 = b * BAR
        if t0 >= DUR:
            break
        root, notes = CHORDS[name]
        last = name == 'Df'
        d = (DUR - t0 + 0.2) if last else BAR + 0.7
        # pad
        for k, m in enumerate(notes):
            v = pad_voice(mtof(m), d)
            e = env_adsr(len(v), 0.45, 0.6, 0.8, 0.9 if not last else 2.5)
            add(pad, v * e, t0, pan=(-0.5 + k / max(1, len(notes) - 1)) * 0.8, gain=0.055)
        # arpegio (pulsos)
        tones = sorted(notes)[-4:]
        pattern = [0, 2, 1, 3, 2, 1, 3, 2]
        if t0 < BEAT_IN:
            steps = [(i * BEAT, tones[pattern[i * 2] % 4] + 12) for i in range(4)]
        elif last:
            steps = [(i * BEAT / 2, tones[min(i, 3)] + 12) for i in range(4)]
        else:
            steps = [(i * BEAT / 2, tones[pattern[i] % 4] + 12) for i in range(8)]
        for k, (dt, m) in enumerate(steps):
            vel = 1.0 if k % 2 == 0 else 0.72
            add(plk, pluck(mtof(m), 1.0 if not last else 2.2), t0 + dt,
                pan=0.35 * np.sin(k * 1.7 + b), gain=0.075 * vel)
        # bajo
        if BEAT_IN <= t0 < BEAT_OUT + BAR or last:
            for dt, dur in ([(0, 0.95), (BEAT * 1.5, 0.5), (BEAT * 2.5, 0.8)] if not last else [(0, 3.0)]):
                tb = tt(dur)
                f = mtof(root + 12)
                x = (np.sin(2 * np.pi * f * tb) + 0.25 * np.sin(2 * np.pi * 2 * f * tb)) \
                    * np.exp(-tb / (0.5 if not last else 1.2)) * np.minimum(1, tb / 0.01)
                add(bass, x, t0 + dt, gain=0.16)

    # bateria suave
    nb = int((BEAT_OUT - BEAT_IN) / BEAT)
    for i in range(nb):
        t0 = BEAT_IN + i * BEAT
        if i % 2 == 0:  # bombo
            tk = tt(0.35)
            f = 45 + 95 * np.exp(-tk / 0.035)
            ph = 2 * np.pi * np.cumsum(f) / SR
            k = np.sin(ph) * np.exp(-tk / 0.13)
            add(drums, k, t0, gain=0.42)
        else:  # aro / palmas suave
            tn = tt(0.16)
            nz = bp(rng.standard_normal(len(tn)), 1200, 5200) * np.exp(-tn / 0.035)
            add(drums, nz, t0, pan=0.05, gain=0.11)
        for s in range(4):  # shaker 16avos
            ts = t0 + s * BEAT / 4
            tn = tt(0.06)
            nz = hp(rng.standard_normal(len(tn)), 7000) * np.exp(-tn / 0.014)
            acc = [0.55, 0.25, 0.4, 0.25][s]
            add(drums, nz, ts, pan=0.3, gain=0.07 * acc)

    # reverb simple para pad y pulsos
    irt = tt(1.6)
    ir = rng.standard_normal((2, len(irt))) * np.exp(-irt / 0.45)
    ir[:, :int(0.012 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
    wet = np.stack([fftconvolve(plk[c] + 0.5 * pad[c], ir[c])[:N] for c in range(2)])

    pad = np.stack([lp(pad[c], 2600) for c in range(2)])
    music = pad + plk + bass + drums + 0.22 * wet
    # fundido de entrada y salida
    fade = np.ones(N)
    fi = int(0.35 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fo0 = int(37.6 * SR)
    fade[fo0:] = np.linspace(1, 0, N - fo0) ** 1.6
    return music * fade


# ---------------------------------------------------------------- efectos
def s_click(gain=1.0, tone=2200):
    t = tt(0.05)
    nz = hp(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.004)
    sn = np.sin(2 * np.pi * tone * t) * np.exp(-t / 0.012)
    return (0.6 * nz + 0.5 * sn) * gain


def s_blip(f0, f1, d=0.12, tau=0.05):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t / 0.02)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / tau) * np.minimum(1, t / 0.002)


def s_bell(f, d=1.2, tau=0.45):
    t = tt(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / tau) \
        + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / (tau * 0.5)) \
        + 0.18 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / (tau * 0.3))
    return x * np.minimum(1, t / 0.002)


def s_whoosh(d=0.6, lo=300, hi=3500, peak=0.55):
    n = int(d * SR)
    nz = rng.standard_normal(n)
    out = np.zeros(n)
    seg = 512
    for i in range(0, n, seg):
        k = i / n
        fc = lo * (hi / lo) ** (np.sin(np.pi * min(1, k * 1.05)) * 0.999)
        chunk = nz[max(0, i - 2048): i + seg]
        y = bp(chunk, fc * 0.6, min(fc * 1.6, SR / 2 - 100))
        out[i:i + seg] = y[-len(out[i:i + seg]):]
    t = np.arange(n) / n
    e = np.where(t < peak, (t / peak) ** 2, ((1 - t) / (1 - peak)) ** 1.5)
    return out * e


def s_hammer(big=False):
    t = tt(1.6)
    x = np.zeros_like(t)
    parts = [(523, 0.9, 0.35), (1336, 0.55, 0.22), (2211, 0.4, 0.14), (3104, 0.3, 0.09), (4520, 0.2, 0.05)]
    for f, a, tau in parts:
        x += a * np.sin(2 * np.pi * f * t + rng.random()) * np.exp(-t / (tau * (1.4 if big else 1)))
    thump = np.sin(2 * np.pi * (70 + 60 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.09)
    nz = hp(rng.standard_normal(len(t)), 1500) * np.exp(-t / 0.008)
    return 0.55 * x * np.minimum(1, t / 0.0008) + 0.9 * thump + 0.5 * nz


def s_key(space=False):
    t = tt(0.04)
    nz = bp(rng.standard_normal(len(t)), 1800 if not space else 900, 6000 if not space else 3000) * np.exp(-t / 0.006)
    tick = np.sin(2 * np.pi * (rng.uniform(1700, 2300) if not space else 900) * t) * np.exp(-t / 0.008)
    return 0.7 * nz + 0.35 * tick


def build_sfx(events):
    sfx = np.zeros((2, N))
    D6 = 86
    star_notes = [D6, D6 + 2, D6 + 4, D6 + 7, D6 + 9]
    for ev in events:
        t, ty = ev['t'], ev['type']
        if ty in ('hammer', 'hammerEnd'):
            add(sfx, s_hammer(ty == 'hammerEnd'), t - 0.005, gain=0.33 if ty == 'hammer' else 0.38)
        elif ty == 'pop':
            add(sfx, s_blip(1100, 620, 0.14, 0.045), t, gain=0.22)
        elif ty == 'whoosh':
            add(sfx, s_whoosh(0.55, 250, 2800), t - 0.25, gain=0.20)
        elif ty == 'whooshBig':
            w = s_whoosh(0.95, 180, 4200, 0.6)
            add(sfx, w, t - 0.25, pan=-0.3, gain=0.26)
            add(sfx, s_whoosh(0.95, 200, 3800, 0.62), t - 0.23, pan=0.3, gain=0.26)
        elif ty == 'whooshOut':
            add(sfx, s_whoosh(0.9, 3500, 250, 0.7), t, gain=0.22)
        elif ty == 'swish':
            add(sfx, s_whoosh(0.3, 600, 4500, 0.45), t - 0.08, pan=rng.uniform(-.4, .4), gain=0.10)
        elif ty == 'swipe':
            add(sfx, s_whoosh(0.4, 500, 3000, 0.4), t, gain=0.12)
        elif ty == 'msg':
            add(sfx, s_bell(mtof(88), 0.8, 0.18), t, gain=0.13)
            add(sfx, s_bell(mtof(95), 0.9, 0.22), t + 0.09, gain=0.12)
        elif ty == 'step':
            add(sfx, s_blip(1500, 1250, 0.08, 0.025), t, gain=0.10)
        elif ty == 'tap':
            add(sfx, s_click(1.0), t, gain=0.28)
        elif ty == 'star':
            i = ev.get('i', 0)
            add(sfx, s_bell(mtof(star_notes[i]), 0.6, 0.16), t, pan=-0.4 + 0.2 * i, gain=0.14)
        elif ty == 'chipIn':
            add(sfx, s_blip(900, 760, 0.07, 0.02), t, gain=0.07)
        elif ty in ('key', 'keySpace'):
            add(sfx, s_key(ty == 'keySpace'), t, pan=rng.uniform(-.15, .15), gain=rng.uniform(0.13, 0.19))
        elif ty == 'check':
            add(sfx, s_bell(mtof(93), 0.5, 0.12), t, gain=0.10)
            add(sfx, s_bell(mtof(98), 0.6, 0.15), t + 0.06, gain=0.09)
        elif ty in ('kbUp', 'kbDown', 'sheet', 'sheetDown'):
            add(sfx, s_whoosh(0.32, 400, 2200, 0.4), t, gain=0.07)
        elif ty == 'select':
            add(sfx, s_blip(1300, 900, 0.1, 0.03), t, gain=0.15)
        elif ty == 'success':
            for k, m in enumerate([74, 78, 81, 86]):
                add(sfx, s_bell(mtof(m + 12), 1.6, 0.5), t + 0.25 + k * 0.075, pan=-0.3 + 0.2 * k, gain=0.13)
            for k in range(14):  # brillos del confeti
                add(sfx, s_bell(rng.uniform(3500, 7000), 0.25, 0.05), t + 0.3 + rng.uniform(0, 1.4),
                    pan=rng.uniform(-.8, .8), gain=0.025)
    # un poco de reverb a los efectos
    irt = tt(0.9)
    ir = rng.standard_normal((2, len(irt))) * np.exp(-irt / 0.2)
    ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
    wet = np.stack([fftconvolve(sfx[c], ir[c])[:N] for c in range(2)])
    return sfx + 0.12 * wet


def main():
    events = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    music = build_music()
    sfx = build_sfx(events)
    # la musica baja un poco mientras se tipea (los clics se escuchan mejor)
    duck = np.ones(N)
    a, b = int(17.2 * SR), int(22.8 * SR)
    r = int(0.4 * SR)
    duck[a - r:a] = np.linspace(1, 0.78, r)
    duck[a:b] = 0.78
    duck[b:b + r] = np.linspace(0.78, 1, r)
    mix = 0.9 * music * duck + sfx
    mix = np.tanh(mix * 1.3) / 1.3
    mix /= np.max(np.abs(mix)) + 1e-9
    mix *= 0.89
    wavfile.write(out, SR, (mix.T * 32767).astype(np.int16))
    print('ok', out, mix.shape)


if __name__ == '__main__':
    main()
