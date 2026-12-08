"""Genera la banda sonora del video (musica + efectos sincronizados).

Uso: python3 audio.py <events.json> <salida.wav> [duracion_seg]

- Efectos: grabaciones reales con licencia CC0 (dominio publico) guardadas en
  assets/sfx/ (martillo, teclas, roces de aire, papel, campanita de metal).
  Fuentes en assets/sfx/FUENTES.md.
- Musica: guitarra criolla punteada (modelo fisico de cuerda pulsada,
  Karplus-Strong) con resonancia de caja y sala. Sin pads ni bateria electronica.
"""
import json
import os
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = os.path.join(HERE, 'assets', 'sfx')
rng = np.random.default_rng(11)


# ---------------------------------------------------------------- utilidades
def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)


def peak(x, f, q=2.0, g=0.6):
    """Realce suave alrededor de f (banda + mezcla)."""
    bw = f / q
    return x + g * sosfilt(butter(2, [f - bw / 2, f + bw / 2], 'band', fs=SR, output='sos'), x)


def add(buf, sig, t, pan=0.0, gain=1.0):
    i = int(round(t * SR))
    if i >= buf.shape[1] or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    j = min(buf.shape[1], i + len(sig))
    s = sig[: j - i] * gain
    buf[0, i:j] += s * np.cos((pan + 1) * np.pi / 4) * 1.4142
    buf[1, i:j] += s * np.sin((pan + 1) * np.pi / 4) * 1.4142


def room_ir(d, tau, pre=0.01, seed=0):
    r = np.random.default_rng(seed)
    t = np.arange(int(d * SR)) / SR
    ir = r.standard_normal((2, len(t))) * np.exp(-t / tau)
    ir[:, : int(pre * SR)] = 0
    ir = np.stack([lp(ir[c], 5000) for c in range(2)])
    return ir / np.sqrt((ir ** 2).sum(axis=1, keepdims=True))


def reverb(st, ir):
    return np.stack([fftconvolve(st[c], ir[c])[: st.shape[1]] for c in range(2)])


# ---------------------------------------------------------------- samples
_cache = {}


def S(name):
    if name not in _cache:
        sr, x = wavfile.read(os.path.join(SFX_DIR, name + '.wav'))
        x = x.astype(np.float64) / 32768.0
        if x.ndim > 1:
            x = x.mean(axis=1)
        x = x - x.mean()
        _cache[name] = x / (np.abs(x).max() + 1e-9)
    return _cache[name]


def onset(x, thr=0.25):
    return int(np.argmax(np.abs(x) > thr * np.abs(x).max()))


def cut(x, start, d, fade=0.012):
    """Recorte desde el ataque, con fundido corto al final."""
    y = x[start: start + int(d * SR)].copy()
    nf = min(len(y), int(fade * SR))
    y[-nf:] *= np.linspace(1, 0, nf)
    return y


def from_onset(x, d, pre=0.002, thr=0.25):
    i = max(0, onset(x, thr) - int(pre * SR))
    return cut(x, i, d)


def pitch(x, ratio):
    """Cambia la altura (y duracion) por remuestreo: ratio>1 = mas agudo."""
    up, down = 1000, int(round(1000 * ratio))
    return resample_poly(x, up, down)


KEYS = ['tecla-0%d' % i for i in range(1, 9)]


def soft_tap(gain_hf=0.0):
    """Toque de dedo sobre el vidrio: solo el ataque de una tecla real, apagado."""
    x = from_onset(S(KEYS[rng.integers(len(KEYS))]), 0.05)
    x = lp(x, 2600 + gain_hf)
    return x / (np.abs(x).max() + 1e-9)


def phone_key(space=False):
    """Tecla del teclado del celular: ataque corto de una tecla real, sin el rebote."""
    name = 'tecla-espacio' if space else KEYS[rng.integers(len(KEYS))]
    x = from_onset(S(name), 0.045 if not space else 0.06)
    x = lp(hp(x, 900 if not space else 400), 8000)
    x = pitch(x, rng.uniform(1.0, 1.12) if not space else 0.9)
    return x / (np.abs(x).max() + 1e-9)


def air(d, rate=1.0, start=None):
    """Tramo de un soplido de aire real, con envolvente de pasada."""
    a = S('aire')
    if start is None:
        start = rng.uniform(0.2, len(a) / SR - d * rate - 0.1)
    x = a[int(start * SR): int((start + d * rate) * SR)]
    if rate != 1.0:
        x = pitch(x, rate)
    n = len(x)
    t = np.linspace(0, 1, n)
    env = np.where(t < 0.55, (t / 0.55) ** 2, ((1 - t) / 0.45) ** 1.4)
    return hp(x * env, 150)


def swish(k=None):
    name = 'roce-%d' % (k if k else [3, 4, 7, 9][rng.integers(4)])
    return from_onset(S(name), 0.2, pre=0.03)


def hammer():
    m = from_onset(S('martillo-metal'), 0.5, pre=0.001)
    w = from_onset(S('martillo-madera'), 0.31, pre=0.001)
    n = max(len(m), len(w))
    x = np.zeros(n)
    x[: len(m)] += 0.85 * m
    x[: len(w)] += 0.7 * w
    return x / np.abs(x).max()


def bell(name, d, ratio=1.0):
    """Campanita de metal real, entibiada (sin el brillo extremo de la grabacion)."""
    x = from_onset(S(name), d, pre=0.001)
    if ratio != 1.0:
        x = pitch(x, ratio)
    return lp(x, 6500, 2)


def paper(i=1, d=0.25):
    return from_onset(S('papel-%d' % i), d, pre=0.02, thr=0.15)


# ---------------------------------------------------------------- guitarra
SR4 = SR * 4  # se sintetiza a 192 kHz para afinar bien y se baja a 48 kHz


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def ks_note(m, d, bright=0.5, decay=0.996, pos=0.18, vel=1.0):
    """Cuerda pulsada (Karplus-Strong extendido)."""
    f = mtof(m)
    L = int(round(SR4 / f))
    n = int(d * SR4)
    exc = rng.uniform(-1, 1, L)
    # dedo (no una) => excitacion mas blanda
    fc = 1500 + 4500 * bright * vel
    exc = sosfilt(butter(1, fc, 'low', fs=SR4, output='sos'), exc)
    # posicion de pulsado: filtro peine
    p = max(1, int(pos * L))
    exc = exc - np.concatenate([np.zeros(p), exc[:-p]])
    x = np.zeros(n)
    x[:L] = exc
    # perdida por ciclo que depende del tono (graves suenan mas)
    g = decay ** (440.0 / f) ** 0.25 if f < 440 else decay
    g = min(g, 0.9995)
    # promedio de 8 muestras a 192 kHz = mismo filtro de lazo que el clasico a 48 kHz
    Ld = max(8, int(round(SR4 / f - 3.5)))
    a = np.zeros(Ld + 8)
    a[0] = 1.0
    a[Ld:Ld + 8] = -g / 8
    y = lfilter([1.0], a, x)
    y = resample_poly(y, 1, 4)
    e = np.ones(len(y))
    r = int(0.08 * SR)
    e[-r:] = np.linspace(1, 0, r)
    return y * e * vel


def body(x):
    """Resonancias de caja de guitarra + recorte de agudos."""
    y = peak(x, 105, 3, 0.9)
    y = peak(y, 210, 3, 0.5)
    y = peak(y, 420, 2, 0.25)
    y = lp(y, 5200)
    return hp(y, 70)


CH = {  # acordes en posicion abierta (MIDI): bajo, bajo alterno, agudos
    'D':  (50, 57, [62, 66, 69]),
    'Bm': (47, 54, [59, 62, 66]),
    'G':  (43, 50, [59, 62, 67]),
    'A':  (45, 52, [57, 61, 64]),
}
PROG = ['D', 'Bm', 'G', 'A']


def build_music(dur, intro_end, outro_at):
    bpm = 92
    beat = 60 / bpm
    bar = beat * 4
    gtr = np.zeros((2, int(dur * SR)))
    nbars = int(np.ceil(outro_at / bar))
    for b in range(nbars):
        t0 = 0.15 + b * bar
        if t0 >= outro_at:
            break
        bass1, bass2, hi = CH[PROG[b % 4]]
        sparse = t0 < intro_end  # al principio: solo notas largas, deja leer
        if sparse:
            pat = [(0, bass1, 1.0), (1.0, hi[0], 0.55), (2.0, hi[1], 0.5), (3.0, hi[2], 0.45)]
        else:
            # punteo tipo "travis" en corcheas
            pat = [(0, bass1, 1.0), (0.5, hi[2], 0.55), (1.0, hi[0], 0.5), (1.5, hi[1], 0.5),
                   (2.0, bass2, 0.85), (2.5, hi[2], 0.5), (3.0, hi[0], 0.45), (3.5, hi[1], 0.5)]
        for k, (bt, m, v) in enumerate(pat):
            hum = rng.normal(0, 0.008)  # pequeno desfase humano
            vel = v * rng.uniform(0.9, 1.05)
            d = 2.2 if m < 52 else 1.6
            x = ks_note(m, d, bright=0.45 if m >= 55 else 0.3, vel=vel)
            pan = -0.25 if m < 52 else 0.15 + 0.1 * np.sin(k)
            add(gtr, x, t0 + bt * beat + hum, pan=pan, gain=0.32)
    # acorde final rasgueado suave con el dedo (D)
    te = outro_at + 0.05
    for k, m in enumerate([50, 57, 62, 66, 69, 74]):
        add(gtr, ks_note(m, 4.5, bright=0.4, decay=0.9975, vel=0.8), te + k * 0.028, pan=-0.3 + 0.12 * k, gain=0.3)
    gtr = np.stack([body(gtr[c]) for c in range(2)])
    gtr = gtr + 0.28 * reverb(gtr, room_ir(1.8, 0.45, 0.018, seed=3))
    # fundidos
    n = gtr.shape[1]
    fade = np.ones(n)
    fi = int(0.25 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fo0 = int((dur - 1.6) * SR)
    fade[fo0:] = np.linspace(1, 0, n - fo0) ** 1.5
    return gtr * fade


# ---------------------------------------------------------------- efectos
def build_sfx(events, dur):
    sfx = np.zeros((2, int(dur * SR)))
    star_i = 0
    for ev in events:
        t, ty = ev['t'], ev['type']
        if ty in ('hammer', 'hammerEnd'):
            add(sfx, hammer(), t - 0.004, gain=0.55 if ty == 'hammer' else 0.6)
        elif ty == 'pop':
            add(sfx, soft_tap(), t, gain=0.22)
        elif ty == 'whoosh':
            add(sfx, air(0.6, 1.0), t - 0.3, gain=0.5)
        elif ty == 'whooshBig':
            add(sfx, air(0.95, 1.0), t - 0.35, pan=-0.2, gain=0.55)
            add(sfx, swish(9), t + 0.2, pan=0.2, gain=0.12)
        elif ty == 'whooshOut':
            add(sfx, air(0.9, 0.85), t, gain=0.5)
        elif ty == 'swish':
            add(sfx, swish(), t - 0.06, pan=rng.uniform(-.35, .35), gain=0.09)
        elif ty == 'swipe':
            add(sfx, paper(3, 0.4), t - 0.05, gain=0.22)
        elif ty == 'msg':
            add(sfx, bell('ping-suave', 0.6, 0.85), t, gain=0.2)
            add(sfx, from_onset(S('toque-madera'), 0.25, pre=0.001), t, gain=0.12)
        elif ty == 'step':
            add(sfx, paper(2, 0.18), t, gain=0.18)
        elif ty == 'tap':
            add(sfx, soft_tap(), t, gain=0.3)
        elif ty == 'star':
            i = ev.get('i', star_i)
            star_i += 1
            x = pitch(soft_tap(1200), 1.0 + 0.06 * i)
            add(sfx, x, t, pan=-0.3 + 0.15 * i, gain=0.26)
        elif ty == 'chipIn':
            add(sfx, soft_tap(), t, gain=0.12)
        elif ty in ('key', 'keySpace'):
            add(sfx, phone_key(ty == 'keySpace'), t, pan=rng.uniform(-.12, .12), gain=rng.uniform(0.10, 0.14))
        elif ty == 'check':
            add(sfx, bell('ping-suave', 0.5, 0.95), t, gain=0.09)
        elif ty in ('kbUp', 'sheet'):
            add(sfx, paper(1, 0.22), t, gain=0.16)
        elif ty in ('kbDown', 'sheetDown'):
            add(sfx, paper(2, 0.2), t, gain=0.14)
        elif ty == 'select':
            add(sfx, soft_tap(800), t, gain=0.26)
        elif ty == 'success':
            add(sfx, bell('ping-metal', 1.6, 0.7), t + 0.22, pan=-0.1, gain=0.3)
            add(sfx, bell('ping-metal', 1.6, 0.88), t + 0.38, pan=0.15, gain=0.22)
    return sfx + 0.14 * reverb(sfx, room_ir(0.9, 0.18, 0.008, seed=5))


def main():
    events = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    dur = float(sys.argv[3]) if len(sys.argv) > 3 else max(e['t'] for e in events) + 5.0
    n = int(dur * SR)
    keys = [e['t'] for e in events if e['type'] in ('key', 'keySpace')]
    wipe = next(e['t'] for e in events if e['type'] == 'whooshBig')
    outro = next(e['t'] for e in events if e['type'] == 'hammerEnd')
    music = build_music(dur, intro_end=wipe, outro_at=outro - 0.4)[:, :n]
    sfx = build_sfx(events, dur)
    # la musica baja un poco mientras se tipea
    duck = np.ones(n)
    a, b = int((keys[0] - 0.2) * SR), int((keys[-1] + 0.3) * SR)
    r = int(0.4 * SR)
    duck[a - r:a] = np.linspace(1, 0.75, r)
    duck[a:b] = 0.75
    duck[b:b + r] = np.linspace(0.75, 1, r)
    mix = music * duck + sfx
    mix = np.tanh(mix * 1.2) / 1.2
    mix /= np.max(np.abs(mix)) + 1e-9
    mix *= 0.89
    wavfile.write(out, SR, (mix.T * 32767).astype(np.int16))
    print('ok', out, mix.shape, 'dur', dur)


if __name__ == '__main__':
    main()
