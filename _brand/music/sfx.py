"""Levin sound design (03.12.2026): original synthesized SFX + cue-based mixer for reels.
Yoad: "צריך סאונד אפקטס. נגיד קליק במסך, הגברת קול, ועוד כל מיני".
All sounds are generated here (numpy), so there is no licensing question.

Usage as a library:
  from sfx import mix_reel
  mix_reel('reel.mp4', 'music.mp3', music_start, cues, 'out.mp4')
  cues = [(t_seconds, 'whoosh', {opts}), ...]
CLI: python3 sfx.py --demo  -> writes sfx-demo.wav with every sound in a row.
Sounds: click, tap, pop, whoosh, swoosh_up, riser, impact, boom, ding, notify, tick, glitch, shimmer, type, success.
"""
import numpy as np, subprocess, wave, os, sys
SR = 44100
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(d * SR)) / SR
def env(n, a=0.002, r=None, shape=4.0):
    x = np.ones(n); na = max(1, int(a * SR)); x[:na] = np.linspace(0, 1, na)
    if r is None: tail = np.linspace(1, 0, n - na) ** shape; x[na:] = tail
    return x
def lp(x, fc):  # one-pole lowpass, fc may be array
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y
def bp(x, fc, q=4.0):  # simple state-variable bandpass with sweepable fc
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    y = np.empty_like(x); low = band = 0.0
    for i in range(len(x)):
        f = 2 * np.sin(np.pi * min(fc[i], SR / 6) / SR)
        high = x[i] - low - band / q; band += f * high; low += f * band; y[i] = band
    return y
def noise(d): return rng.standard_normal(int(d * SR))
def norm(x, peak=0.9): return x / (np.max(np.abs(x)) + 1e-9) * peak
def st(x, w=0.0):  # mono -> stereo with tiny haas width
    d = int(w * SR); r = np.concatenate([np.zeros(d), x])[:len(x)] if d else x
    return np.stack([x, r], 1)

# ---------- sounds ----------
def click():  # UI click: short filtered transient + tiny body
    t = t_(0.06); body = np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 160)
    tr = bp(noise(0.06), 4200, 2) * np.exp(-t * 400)
    return st(norm(0.6 * body + tr, 0.7))
def tap():  # finger tap on glass: low thump + click
    t = t_(0.12); th = np.sin(2 * np.pi * (180 * np.exp(-t * 30) + 70) * t) * np.exp(-t * 45)
    c = click()[:, 0]; th[:len(c)] += c * 0.5
    return st(norm(th, 0.8))
def pop():  # bubbly pop for text/badges
    t = t_(0.09); f = 500 + 900 * np.exp(-t * 60)
    return st(norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 55), 0.6))
def whoosh(d=0.45, up=False):  # band-passed noise sweep with swell
    n = noise(d); x = np.linspace(0, 1, len(n))
    fc = (300 + 3500 * x) if up else (3800 - 3200 * x ** 0.7)
    e = np.sin(np.pi * x) ** 1.6
    y = bp(bp(n, fc, 2.2), fc, 2.2) * e
    y = lp(lp(y, 7000), 9000)
    L = y; R = np.concatenate([np.zeros(int(0.012 * SR)), y])[:len(y)]
    pan = np.linspace(-0.6, 0.6, len(y))
    return norm(np.stack([L * (1 - pan) * 0.7, R * (1 + pan) * 0.7], 1), 0.75)
def swoosh_up(): return whoosh(0.35, up=True)
def riser(d=1.6):  # "volume up": rising noise + pitch, ends right at the hit
    t = t_(d); x = t / d
    n = lp(bp(bp(noise(d), 400 + 6000 * x ** 2, 3), 400 + 6000 * x ** 2, 3), 10000)
    s = np.sin(2 * np.pi * np.cumsum(200 + 900 * x ** 2) / SR) * 0.25
    e = x ** 2.2
    return st(norm((n + s) * e, 0.7), 0.008)
def impact():  # cinematic hit: sub drop + noise burst + reverb tail
    t = t_(1.2); sub = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 3) + 38) / SR) * np.exp(-t * 4)
    burst = lp(lp(lp(noise(1.2), 2500), 3000), 4000) * np.exp(-t * 18)
    tail = lp(lp(noise(1.2), 900), 1200) * np.exp(-t * 3.5) * 0.35
    return st(norm(sub * 1.0 + burst * 0.6 + tail, 0.95), 0.01)
def boom():  # softer low boom for end cards
    t = t_(0.9); return st(norm(np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 4) + 42) / SR) * np.exp(-t * 5), 0.85))
def ding():  # bright two-partial bell
    t = t_(1.0); y = (np.sin(2 * np.pi * 1318.5 * t) + 0.5 * np.sin(2 * np.pi * 2637 * t) + 0.25 * np.sin(2 * np.pi * 3951 * t)) * np.exp(-t * 6)
    return st(norm(y, 0.55), 0.006)
def notify():  # original 2-note message chime (not any app's real sound)
    a = ding()[:, 0]; t = t_(0.7)
    b = (np.sin(2 * np.pi * 1760 * t) + 0.4 * np.sin(2 * np.pi * 3520 * t)) * np.exp(-t * 7)
    out = np.zeros(int(0.12 * SR) + len(b)); out[:len(a[:len(out)])] += a[:len(out)] * 0.8; out[int(0.12 * SR):] += b
    return st(norm(out, 0.6), 0.006)
def tick():
    t = t_(0.03); return st(norm(bp(noise(0.03), 6000, 3) * np.exp(-t * 300), 0.45))
def glitch():
    d = 0.22; n = noise(d); g = np.resize(np.repeat(rng.choice([0, 1], size=int(d * 60) + 1), int(SR / 60)), len(n))
    sq = np.sign(np.sin(2 * np.pi * 110 * t_(d))) * 0.3
    return st(norm(bp(n, 2500, 1.2) * g + sq * g, 0.55))
def shimmer():  # sparkle for "free gift"/reveal
    d = 1.2; y = np.zeros(int(d * SR))
    for i, f in enumerate([2093, 2637, 3136, 4186, 5274]):
        o = int(i * 0.06 * SR); tt = t_(d)[: len(y) - o]
        y[o:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) / (1 + i * 0.3)
    return st(norm(y, 0.45), 0.01)
def type_(n=6, gap=0.07):
    c = tick()[:, 0]; y = np.zeros(int((n * gap + 0.05) * SR))
    for i in range(n):
        o = int(i * gap * SR + rng.uniform(-0.01, 0.01) * SR); o = max(o, 0); y[o:o + len(c)] += c * rng.uniform(.6, 1)
    return st(norm(y, 0.45))
def success():  # rising 3-note confirm
    y = np.zeros(int(0.7 * SR))
    for i, f in enumerate([880, 1108.7, 1318.5]):
        o = int(i * 0.08 * SR); tt = t_(0.5)
        s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 9)
        y[o:o + len(s)] += s[:len(y) - o]
    return st(norm(y, 0.55), 0.006)

BANK = {'click': click, 'tap': tap, 'pop': pop, 'whoosh': whoosh, 'swoosh_up': swoosh_up, 'riser': riser,
        'impact': impact, 'boom': boom, 'ding': ding, 'notify': notify, 'tick': tick, 'glitch': glitch,
        'shimmer': shimmer, 'type': type_, 'success': success}
_cache = {}
def get(name, **kw):
    k = (name, tuple(sorted(kw.items())))
    if k not in _cache: _cache[k] = BANK[name](**kw)
    return _cache[k]

def read_audio(path, start, dur):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(start), '-t', str(dur), '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()

def mix_reel(video, music, music_start, cues, out, music_gain=0.55, sfx_gain=1.0, duck=0.55):
    """cues: list of (time, name, gain) or (time, name, gain, kwargs). 'riser' is placed so it ENDS at time."""
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout)
    N = int(dur * SR)
    m = read_audio(music, music_start, dur)
    m = np.pad(m, ((0, max(0, N - len(m))), (0, 0)))[:N]
    # music fades
    fi, fo = int(0.25 * SR), int(0.8 * SR)
    m[:fi] *= np.linspace(0, 1, fi)[:, None]; m[-fo:] *= np.linspace(1, 0, fo)[:, None]
    fx = np.zeros((N, 2)); duckenv = np.ones(N)
    for c in cues:
        t, name, g = c[:3]; kw = c[3] if len(c) > 3 else {}
        s = get(name, **kw)
        o = int((t - (len(s) / SR if name == 'riser' else 0)) * SR)
        a, b = max(o, 0), min(o + len(s), N)
        if b <= a: continue
        fx[a:b] += s[a - o:b - o] * g
        if name in ('impact', 'boom', 'notify', 'success', 'ding'):  # duck music under the big moments
            L = min(int(0.5 * SR), N - a); duckenv[a:a + L] = np.minimum(duckenv[a:a + L], duck + (1 - duck) * np.linspace(0, 1, L) ** 2)
    sm = np.convolve(duckenv, np.ones(800) / 800, mode='same')
    y = m * music_gain * sm[:, None] + fx * sfx_gain
    y = np.tanh(y * 1.1) / np.tanh(1.1)  # soft clip glue
    wav = out + '.wav'
    w = wave.open(wav, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', wav, '-filter_complex',
                    '[1:a]loudnorm=I=-14:TP=-1.2:LRA=11[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', out], check=True)
    os.remove(wav)
    return out

if __name__ == '__main__' and '--demo' in sys.argv:
    parts = []
    for k in BANK:
        parts.append(get(k)); parts.append(np.zeros((int(0.35 * SR), 2)))
    y = norm(np.concatenate(parts), 0.9)
    w = wave.open('sfx-demo.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y * 32767).astype('<i2').tobytes()); w.close(); print('sfx-demo.wav')
