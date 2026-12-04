"""Levin sound design v2 (04.12.2026).
Yoad (04.12): "השתפרת בסאונד אפקטס אבל צריך להעלות את הרמה עוד הרבה... מוזיקת רקע טובה או לא. ועוד סאונד אפקטס על כל דבר שקורה במהלך הסרטון... בתשומת לב".
Rules this file implements:
- Default = NO music. Sound design carries the reel (Apple/Linear style UI sound). Music only if a track is genuinely good.
- A sound on EVERY on-screen event (each headline line, ring, badge, camera move, blur, wipe, chip change, tap, bubble, end-card element, digits).
- Every sound has variations (random pitch/timbre per hit), is panned to where it happens on screen, sits in one shared room (reverb), and the bus is glued (compressor) and mastered to -14 LUFS.
All sounds are synthesized here (no licensing).
Usage: from sfx2 import render_mix; render_mix('raw.mp4', cues, 'out.mp4', bed='air'|'flame'|None)
cues = [(t, name, gain, pan(-1..1), {kw})]  pan: -1 = left of screen, +1 = right.
"""
import numpy as np, subprocess, wave, os
from scipy import signal
SR = 44100

def T(d): return np.arange(int(d * SR)) / SR
def R(seed): return np.random.default_rng(seed)
def norm(x, p=0.9): return x / (np.max(np.abs(x)) + 1e-9) * p
def bpf(x, lo, hi, o=2):
    sos = signal.butter(o, [max(20, lo), min(hi, SR / 2 - 100)], 'band', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def lpf(x, f, o=2): return signal.sosfilt(signal.butter(o, min(f, SR / 2 - 100), 'low', fs=SR, output='sos'), x)
def hpf(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x)
def sweep_bp(x, f0, f1, q=3.0, curve=1.0):  # time-varying bandpass via short blocks
    n = len(x); out = np.zeros(n); B = 512
    for i in range(0, n, B):
        k = (i / max(1, n - 1)) ** curve; fc = f0 + (f1 - f0) * k
        lo, hi = fc / (1 + 1 / q), fc * (1 + 1 / q)
        out[i:i + B] = bpf(x[max(0, i - 2048):i + B], lo, hi)[-len(x[i:i + B]):]
    return out
def adsr(n, a=0.002, d=None, p=4.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e[na:] = np.linspace(1, 0, n - na) ** p; return e
def sine(f, d, ph=0):
    f = np.broadcast_to(np.asarray(f, float), (int(d * SR),)); return np.sin(2 * np.pi * np.cumsum(f) / SR + ph)

# ---------------- sound bank (mono, each takes rng for variation) ----------------
def s_tick(r):  # crisp UI tick (each headline line)
    d = 0.045; n = r.standard_normal(int(d * SR)); f = r.uniform(3800, 5200)
    return norm(bpf(n, f * .7, f * 1.4) * np.exp(-T(d) * 260) + 0.4 * sine(f * .5, d) * np.exp(-T(d) * 300), .5)
def s_line(r):  # soft "thup" for a headline line sliding up: air + tiny body
    d = 0.16; t = T(d); air = sweep_bp(r.standard_normal(len(t)), 900, 3200, 2.0) * np.sin(np.pi * np.minimum(t / d, 1)) ** 2
    body = sine(220 * r.uniform(.9, 1.15) + 120 * np.exp(-t * 40), d) * np.exp(-t * 35)
    return norm(air * .7 + body * .5, .55)
def s_slam(r):  # big headline / end-card title hit
    d = 0.5; t = T(d); sub = sine(55 + 70 * np.exp(-t * 18), d) * np.exp(-t * 9)
    snap = hpf(r.standard_normal(len(t)), 1500) * np.exp(-t * 90)
    return norm(sub + 0.35 * snap, .9)
def s_pop(r):
    d = 0.1; t = T(d); f0 = r.uniform(450, 650); f = f0 + 900 * np.exp(-t * 55)
    return norm(sine(f, d) * np.exp(-t * 50) + 0.15 * hpf(r.standard_normal(len(t)), 3000) * np.exp(-t * 300), .6)
def s_marker(r, d=0.35):  # pen/marker drawing a ring: squeaky scratch with wobble
    t = T(d); n = r.standard_normal(len(t)); wob = 1 + 0.25 * np.sin(2 * np.pi * r.uniform(9, 13) * t)
    y = sweep_bp(n, 2200, 3400, 6) * wob * np.sin(np.pi * t / d) ** .7
    return norm(y + 0.08 * sine(1400 * wob, d) * np.sin(np.pi * t / d), .5)
def s_error(r):  # soft "wrong" buzz (two low pulses), not harsh
    d = 0.32; t = T(d); y = np.sign(sine(140, d)) * 0.5 + sine(140, d)
    g = ((t < 0.11) | ((t > 0.16) & (t < 0.27))).astype(float); y = lpf(y * g, 1800)
    return norm(y * adsr(len(t), .003, p=1), .45)
def s_whoosh(r, d=0.5, up=False, low=False):
    t = T(d); x = t / d; n = r.standard_normal(len(t))
    f0, f1 = ((300, 4200) if up else (4200, 350)); f0, f1 = (f0 * .5, f1 * .5) if low else (f0, f1)
    y = sweep_bp(n, f0, f1, 1.8) * np.sin(np.pi * x) ** 1.5
    if low: y += 0.5 * sine(90 - 40 * x, d) * np.sin(np.pi * x) ** 2
    return norm(y, .7)
def s_focus(r, d=0.6):  # blur → sharp: muffled air that opens up + glassy tick
    t = T(d); n = r.standard_normal(len(t)); y = sweep_bp(n, 300, 6000, 1.5, curve=2) * (t / d) ** 1.2
    tk = np.zeros(len(t)); k = s_tick(r); tk[-len(k):] += k
    return norm(y * .6 + tk * .8, .5)
def s_laser(r, d=0.7):  # wipe: clean laser sweep (sine glide + shimmer)
    t = T(d); x = t / d; y = sine(600 + 1800 * x ** 1.3, d) * 0.5 + sine(1200 + 3600 * x ** 1.3, d) * 0.15
    y += sweep_bp(r.standard_normal(len(t)), 2000, 7000, 3) * 0.4
    return norm(y * np.sin(np.pi * x) ** .8, .45)
def s_sparkle(r):
    d = 1.0; y = np.zeros(int(d * SR)); notes = [2093, 2637, 3136, 3520, 4186, 5274]
    for i in range(7):
        f = r.choice(notes) * r.uniform(.995, 1.005); o = int((i * 0.045 + r.uniform(0, .02)) * SR); tt = T(d)[:len(y) - o]
        y[o:] += sine(f, len(tt) / SR) * np.exp(-tt * r.uniform(6, 9)) / (1 + i * .25)
    return norm(y, .4)
def s_flip(r):  # chip/card text flip: two quick clicks + paper air
    d = 0.14; y = np.zeros(int(d * SR)); a = s_tick(r); b = s_tick(r)
    y[:len(a)] += a; o = int(0.06 * SR); y[o:o + len(b)] += b[:len(y) - o] * .8
    y += sweep_bp(r.standard_normal(len(y)), 1500, 5000, 2) * np.exp(-T(d) * 25) * .4
    return norm(y, .5)
def s_tap(r):  # finger on glass: soft thump + glass click
    d = 0.15; t = T(d); th = sine(150 + 120 * np.exp(-t * 60), d) * np.exp(-t * 40)
    gl = bpf(r.standard_normal(len(t)), 3000, 8000) * np.exp(-t * 350)
    return norm(th + .5 * gl, .8)
def s_haptic(r):  # phone vibration buzz
    d = 0.18; t = T(d); y = sine(170, d) * (0.5 + 0.5 * np.sign(sine(32, d))) ; y = lpf(y, 600)
    return norm(y * adsr(len(t), .01, p=.6), .5)
def s_send(r):  # message send: short upward swish + bubble pop
    a = s_whoosh(r, .22, up=True) * .6; b = s_pop(r); y = np.zeros(len(a) + len(b) - int(.05 * SR))
    y[:len(a)] += a; y[len(a) - int(.05 * SR):] += b
    return norm(y, .55)
def s_notify(r):  # original 2-note chime (not an app sound)
    d = 0.8; y = np.zeros(int(d * SR))
    for o, f in [(0, 1567.98), (0.11, 2093.0)]:
        tt = T(d - o); s = (sine(f, d - o) + .35 * sine(2 * f, d - o) + .12 * sine(3 * f, d - o)) * np.exp(-tt * 7)
        y[int(o * SR):int(o * SR) + len(s)] += s
    return norm(y, .5)
def s_riser(r, d=1.2):
    t = T(d); x = t / d; n = sweep_bp(r.standard_normal(len(t)), 300, 7000, 3, curve=2)
    s = sine(180 + 700 * x ** 2, d) * .2 + sine(360 + 1400 * x ** 2, d) * .08
    return norm((n + s) * x ** 2.4, .6)
def s_impact(r):  # end-card hit: sub + punch + air tail
    d = 1.4; t = T(d); sub = sine(42 + 80 * np.exp(-t * 14), d) * np.exp(-t * 3.5)
    punch = lpf(r.standard_normal(len(t)), 3500) * np.exp(-t * 30)
    tail = lpf(r.standard_normal(len(t)), 1200) * np.exp(-t * 3) * .25
    return norm(sub + .5 * punch + tail, .95)
def s_digits(r, n=10, gap=0.045):  # phone number appears: rolling digit ticks rising in pitch
    y = np.zeros(int((n * gap + .08) * SR))
    for i in range(n):
        d = 0.035; t = T(d); f = 2400 + i * 140
        k = (sine(f, d) * .6 + bpf(r.standard_normal(len(t)), f, f * 1.5)) * np.exp(-t * 200)
        o = int(i * gap * SR); y[o:o + len(k)] += k * (0.6 + 0.04 * i)
    return norm(y, .45)
def s_modem(r):  # playful 2008 "dial-up" hint for the old site (short, quiet)
    d = 0.7; t = T(d); y = np.zeros(len(t))
    for a, b, f in [(0, .15, 1270), (.15, .3, 2225), (.3, .45, 1070), (.45, .7, 0)]:
        m = (t >= a) & (t < b)
        if f: y[m] = sine(f, d)[m]
        else: y[m] = bpf(r.standard_normal(m.sum()), 1000, 3000) * .6
    return norm(lpf(y, 3000) * adsr(len(t), .01, p=.5), .3)
def s_block(r, step=0):  # building block snaps into place (pitched up per step)
    d = 0.18; t = T(d); f = [392, 494, 587, 784, 988, 1175][step % 6]
    body = (sine(f, d) + .4 * sine(2 * f, d)) * np.exp(-t * 28)
    knock = lpf(r.standard_normal(len(t)), 2500) * np.exp(-t * 120)
    return norm(body * .6 + knock * .6 + sine(90, d) * np.exp(-t * 40) * .5, .55)
def s_scan(r, d=1.3):  # scanner line: soft electric hum gliding down the phone
    t = T(d); x = t / d; y = sine(220 + 60 * x, d) * .3 + sine(880 + 240 * x, d) * .12
    y += bpf(r.standard_normal(len(t)), 3000, 6000) * .15
    return norm(y * np.sin(np.pi * x) ** .6 * (1 + .2 * np.sin(2 * np.pi * 30 * t)), .35)
def s_ignite(r):  # candle lights: match strike + soft "fwoomp"
    d = 0.6; t = T(d); strike = bpf(r.standard_normal(len(t)), 2000, 7000) * np.exp(-t * 40) * (t < .08)
    fw = lpf(r.standard_normal(len(t)), 600) * np.sin(np.pi * np.minimum(t / .5, 1)) ** 1.5
    return norm(strike * .6 + fw * 1.0 + sine(120, d) * np.exp(-t * 8) * .2, .6)
def s_success(r):
    d = .8; y = np.zeros(int(d * SR))
    for i, f in enumerate([1046.5, 1318.5, 1568.0]):
        o = int(i * .07 * SR); tt = T(.6); s = (sine(f, .6) + .3 * sine(2 * f, .6)) * np.exp(-tt * 9)
        y[o:o + len(s)] += s[:len(y) - o]
    return norm(y, .5)
def s_swish_out(r): return s_whoosh(r, .3, up=False) * .7

def s_clock(r, tock=False):  # wall-clock tick / tock (waiting, old site)
    d = 0.06; t = T(d); f = 2600 if not tock else 1900
    return norm((bpf(r.standard_normal(len(t)), f * .8, f * 1.3) + .5 * sine(f * .5, d)) * np.exp(-t * 180), .4)
def s_pulse(r):  # soft sub "heartbeat" under the CTA
    d = 0.35; t = T(d); return norm(sine(48 + 30 * np.exp(-t * 25), d) * np.exp(-t * 11) + .1 * lpf(r.standard_normal(len(t)), 300) * np.exp(-t * 20), .7)
def s_twinkle(r):  # one soft glint (candle light)
    d = 0.9; t = T(d); f = r.choice([2637, 3136, 3520, 3951]); return norm((sine(f, d) + .2 * sine(f * 2.01, d)) * np.exp(-t * 6) * adsr(len(t), .004, p=.3), .35)
def s_scroll(r, n=6, gap=0.07):  # scroll wheel / auto-scroll: soft ticks
    y = np.zeros(int((n * gap + .06) * SR))
    for i in range(n):
        k = s_tick(r) * r.uniform(.4, .8); o = int(i * gap * SR); y[o:o + len(k)] += k
    return norm(lpf(y, 6000), .4)

BANK = dict(tick=s_tick, line=s_line, slam=s_slam, pop=s_pop, marker=s_marker, error=s_error, whoosh=s_whoosh,
            focus=s_focus, laser=s_laser, sparkle=s_sparkle, flip=s_flip, tap=s_tap, haptic=s_haptic, send=s_send,
            notify=s_notify, riser=s_riser, impact=s_impact, digits=s_digits, modem=s_modem, block=s_block,
            scan=s_scan, ignite=s_ignite, success=s_success, out=s_swish_out,
            clock=s_clock, pulse=s_pulse, twinkle=s_twinkle, scroll=s_scroll)

# ---------------- beds (very quiet, NOT music) ----------------
def bed_air(dur, r):  # room tone: soft filtered air, makes silence feel produced
    n = r.standard_normal(int(dur * SR)); return lpf(hpf(n, 200), 1800) * 0.02
def bed_flame(dur, r):  # candle flame: low breathy rumble + sparse tiny crackles
    n = int(dur * SR); y = lpf(r.standard_normal(n), 350) * 0.09 * (1 + .3 * np.sin(2 * np.pi * .7 * T(dur)))
    for _ in range(int(dur * 5)):
        o = r.integers(0, n - 800); c = hpf(r.standard_normal(600), 2500) * np.exp(-T(600 / SR) * 400)
        y[o:o + 600] += c * r.uniform(.02, .07)
    return y

def reverb_ir(sec=0.9, r=None):
    r = r or R(3); t = T(sec); n = r.standard_normal((len(t), 2)) * np.exp(-t * 6.5)[:, None]
    return np.stack([lpf(n[:, 0], 6000), lpf(n[:, 1], 5500)], 1)

def render_mix(video, cues, out, bed=None, music=None, music_start=0.0, music_gain=0.35, wet=0.16, seed=11):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout)
    N = int(dur * SR); dry = np.zeros((N, 2)); r = R(seed)
    for c in cues:
        t, name, g = c[:3]; pan = c[3] if len(c) > 3 else 0.0; kw = c[4] if len(c) > 4 else {}
        s = BANK[name](R(r.integers(1 << 30)), **kw) * g
        o = int((t - (len(s) / SR if name == 'riser' else 0)) * SR)
        a, b = max(o, 0), min(o + len(s), N)
        if b <= a: continue
        L, Rr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)  # equal-power pan
        dry[a:b, 0] += s[a - o:b - o] * L * 1.41; dry[a:b, 1] += s[a - o:b - o] * Rr * 1.41
    ir = reverb_ir()
    wetsig = np.stack([signal.fftconvolve(dry[:, 0], ir[:, 0])[:N], signal.fftconvolve(dry[:, 1], ir[:, 1])[:N]], 1)
    y = dry + norm(wetsig, np.max(np.abs(dry)) + 1e-9) * wet
    if bed == 'air': b = bed_air(dur, R(5)); y += np.stack([b, np.roll(b, 300)], 1)
    if bed == 'flame': b = bed_flame(dur, R(6)); y += np.stack([b, np.roll(b, 400)], 1)
    if music:
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(music_start), '-t', str(dur), '-i', music, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
        m = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy(); m = np.pad(m, ((0, max(0, N - len(m))), (0, 0)))[:N]
        fi, fo = int(.3 * SR), int(.8 * SR); m[:fi] *= np.linspace(0, 1, fi)[:, None]; m[-fo:] *= np.linspace(1, 0, fo)[:, None]
        y += m * music_gain
    fo = int(0.25 * SR); y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    y = np.tanh(y * 1.2) / np.tanh(1.2)
    wav = out + '.wav'; w = wave.open(wav, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', wav, '-filter_complex',
                    '[1:a]acompressor=threshold=-18dB:ratio=3:attack=5:release=120:makeup=2,loudnorm=I=-14:TP=-1.0:LRA=9[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', out], check=True)
    os.remove(wav); return out
