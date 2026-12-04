"""Music v3 (04.12.2026): beat-synced scores composed PER REEL, with the edit built into the music.
Yoad (04.12): "זה סתם סטינג אפקטס שנדחפו סתם. אני צריך משהו שימשוך את תשומת הלב... גיוון וגם אולי מוזיקת רקע טובה ברקע ושיפור".
Idea: the music tells the same story as the picture.
 - old→new reels: the "old" part plays as a dusty, muffled lo-fi loop (vinyl, low-pass, mono), a tape-stop, then the beat DROPS into a crisp modern trap-pop groove exactly on the wipe.
 - build reels: the groove is assembled one instrument per layer, on the beat, as the site builds.
 - end card: drums cut for half a beat, then the hit lands with the CTA; groove continues filtered so the number is readable.
 Effects are few and musical (tuned to the key, on the grid): tap, message, camera whoosh, riser into the drop.
Drums/808/synths are synthesized here (808-style sounds are synthetic by nature); keys/bells come from the GeneralUser GS SoundFont
(free for commercial use). Nothing downloaded from music sites.
"""
import numpy as np, subprocess, wave, os, sys
from scipy import signal
import tinysoundfont as tsf
sys.path.insert(0, os.path.dirname(__file__))
from sfx2 import BANK as FX, R as RNG
SR = 44100
SF2 = '/home/claude/GeneralUser-GS/GeneralUser-GS.sf2'
rng = np.random.default_rng(4)

def T(d): return np.arange(int(d * SR)) / SR
def lpf(x, f, o=2): return signal.sosfilt(signal.butter(o, min(f, SR / 2 - 200), 'low', fs=SR, output='sos'), x, axis=0)
def hpf(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def bpf(x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def st(x, w=0): return np.stack([x, np.roll(x, int(w * SR))], 1) if x.ndim == 1 else x

# ---------- synthesized drums ----------
def kick(d=0.5, f0=50):
    t = T(d); f = f0 + 140 * np.exp(-t * 32); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
    y = np.tanh(y * 2.2) / np.tanh(2.2); y[:220] += rng.standard_normal(220) * np.linspace(.5, 0, 220)
    return y * .95
def b808(note, d, glide_from=None):
    t = T(d); f = np.full(len(t), mtof(note))
    if glide_from is not None: f = mtof(note) + (mtof(glide_from) - mtof(note)) * np.exp(-t * 18)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR); e = np.minimum(1, t / .005) * np.exp(-t * 1.3)
    y = np.tanh(y * e * 2.5) / np.tanh(2.5); y[-400:] *= np.linspace(1, 0, 400); return y * .8
def clap():
    d = .35; t = T(d); n = rng.standard_normal(len(t)); e = np.zeros(len(t))
    for o in (0, .011, .022): e += (t >= o) * np.exp(-(t - o).clip(0) * 140) * (t >= o)
    e += np.exp(-t * 18) * .35
    return bpf(n * e, 900, 5000) * 1.4
def snare():
    d = .3; t = T(d); return bpf(rng.standard_normal(len(t)), 1500, 8000) * np.exp(-t * 22) * .8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * .5
def hat(open_=False):
    d = .25 if open_ else .05; t = T(d); return hpf(rng.standard_normal(len(t)), 7000, 4) * np.exp(-t * (14 if open_ else 110)) * .5
def rim():
    d = .06; t = T(d); return (bpf(rng.standard_normal(len(t)), 2000, 6000) + np.sin(2 * np.pi * 1700 * t)) * np.exp(-t * 120) * .5
def crash():
    d = 1.6; t = T(d); return hpf(rng.standard_normal(len(t)), 4000) * np.exp(-t * 2.6) * .35

# ---------- synthesized tonal ----------
def saw(f, d):
    t = T(d); ph = (np.cumsum(np.broadcast_to(f, t.shape)) / SR) % 1; return 2 * ph - 1
def supersaw(notes, d, cutoff=3000):
    t = T(d); L = np.zeros(len(t)); Rr = np.zeros(len(t))
    for m in notes:
        for k, det in enumerate(np.linspace(-.18, .18, 7)):
            v = saw(mtof(m) * 2 ** (det / 12), d) * (1 - abs(det) * 1.5)
            if k % 2: L += v
            else: Rr += v
    y = np.stack([L, Rr], 1) / (len(notes) * 4)
    e = np.minimum(1, t / .02) * np.minimum(1, (d - t).clip(0) / .08); y = lpf(y, cutoff) * e[:, None]; return y
def pluck(m, d=.4):
    t = T(d); x = saw(mtof(m), d) + .5 * saw(mtof(m) * 2.005, d)
    out = np.zeros(len(t)); B = 256
    for i in range(0, len(t), B):  # fast decaying filter
        fc = 300 + 5000 * np.exp(-t[i] * 14); seg = x[max(0, i - 1024):i + B]
        out[i:i + B] = lpf(seg, fc)[-len(x[i:i + B]):]
    return out * np.exp(-t * 6) * .5

# ---------- soundfont parts ----------
def sf_part(notes, secs, bank, preset, gain=-4, rev=40):
    """notes: list of (t_seconds, midi, dur, vel)"""
    syn = tsf.Synth(gain=gain, samplerate=SR); sid = syn.sfload(SF2); syn.program_select(0, sid, bank, preset)
    syn.control_change(0, 91, rev)
    ev = sorted([(t, 1, m, v) for t, m, d, v in notes] + [(t + d, 0, m, 0) for t, m, d, v in notes])
    out = []; pos = 0; N = int(secs * SR)
    for t, on, m, v in ev:
        p = min(int(t * SR), N)
        if p > pos: out.append(np.frombuffer(syn.generate(p - pos), dtype=np.float32)); pos = p
        syn.noteon(0, m, v) if on else syn.noteoff(0, m)
    if pos < N: out.append(np.frombuffer(syn.generate(N - pos), dtype=np.float32))
    a = np.concatenate(out).reshape(-1, 2)[:N].astype(float)
    return a / (np.max(np.abs(a)) + 1e-9) * 0.8  # tinysoundfont renders very quietly

# ---------- mixing helpers ----------
class Mix:
    def __init__(s, secs): s.N = int(secs * SR); s.bus = {}; s.kicks = []
    def add(s, bus, t, x, g=1.0, pan=0.0):
        x = st(x) if x.ndim == 1 else x; o = int(t * SR)
        if o >= s.N: return
        b = s.bus.setdefault(bus, np.zeros((s.N, 2))); n = min(len(x), s.N - o)
        L, Rr = np.cos((pan + 1) * np.pi / 4) * 1.41, np.sin((pan + 1) * np.pi / 4) * 1.41
        if o < 0: x = x[-o:]; n = min(len(x), s.N); o = 0
        b[o:o + n, 0] += x[:n, 0] * g * L; b[o:o + n, 1] += x[:n, 1] * g * Rr
    def sidechain(s, depth=.55, rel=.18):
        e = np.ones(s.N); t = T(rel)
        for k in s.kicks:
            o = int(k * SR); n = min(len(t), s.N - o)
            if 0 <= o < s.N: e[o:o + n] = np.minimum(e[o:o + n], 1 - depth * np.exp(-t[:n] * 9) * (1 - t[:n] / rel))
        return e[:, None]

def tape_stop(x, t0, t1):
    a, b = int(t0 * SR), int(t1 * SR); seg = x[a:b].copy(); n = len(seg)
    rate = np.linspace(1, 0.05, n); pos = np.cumsum(rate); pos = pos / pos[-1] * (n * .52)
    out = np.stack([np.interp(pos, np.arange(n), seg[:, c]) for c in (0, 1)], 1) * np.linspace(1, 0, n)[:, None] ** .5
    x[a:b] = out; return x

def vinyl(secs):
    n = int(secs * SR); y = lpf(rng.standard_normal(n), 4000) * .004
    for _ in range(int(secs * 18)):
        o = rng.integers(0, n - 60); y[o:o + 60] += rng.standard_normal(60) * rng.uniform(.03, .12) * np.exp(-np.arange(60) / 8)
    return st(y, .0005)

def finish(mix, out_wav, fx_cues=(), fx_gain=.9, seed=3):
    y = sum(mix.bus.values())
    r = RNG(seed)
    for c in fx_cues:
        t, name, g = c[:3]; pan = c[3] if len(c) > 3 else 0; kw = c[4] if len(c) > 4 else {}
        s = FX[name](RNG(r.integers(1 << 30)), **kw)
        o = int((t - (len(s) / SR if name == 'riser' else 0)) * SR); n = min(len(s), mix.N - o)
        if n <= 0: continue
        L, Rr = np.cos((pan + 1) * np.pi / 4) * 1.41, np.sin((pan + 1) * np.pi / 4) * 1.41
        y[o:o + n, 0] += s[:n] * g * fx_gain * L; y[o:o + n, 1] += s[:n] * g * fx_gain * Rr
    y = y / (np.max(np.abs(y)) + 1e-9) * .9
    fo = int(.2 * SR); y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    w = wave.open(out_wav, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes()); w.close(); return out_wav

def mux(video, wav, out):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', wav, '-filter_complex',
                    '[1:a]acompressor=threshold=-16dB:ratio=2.5:attack=8:release=150:makeup=1.5,alimiter=limit=0.89,loudnorm=I=-14:TP=-1.0:LRA=8[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', out], check=True)
    os.remove(wav); return out
