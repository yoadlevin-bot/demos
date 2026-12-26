"""Scores for the 26.12 reels (music3). python3 score_2612.py [64|65|all] [--dump]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def timp(m, d=1.2):
    t = T(d); f = mtof(m); y = np.sin(2 * np.pi * f * t) * np.exp(-t * 3) + .4 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t * 5)
    y += lpf(rng.standard_normal(len(t)), 300) * np.exp(-t * 20) * .6
    return np.tanh(y * 1.3) * .8


def dusty_snare():
    d = .28; t = T(d)
    y = bpf(rng.standard_normal(len(t)), 900, 6000) * np.exp(-t * 16) * .8 + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 26) * .6
    return np.tanh(y * 1.6) * .8


def dump(M):
    for k, v in M.bus.items(): print(k, round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), 1))


def reel64(video='../out/reel64_raw.mp4', out='../out/REEL-2026-12-26.mp4'):
    """Dental clinics, 'what you get for 1,000 ₪' (giant words fly into the phone). ORCHESTRAL HIP-HOP 90 bpm, D minor (Dm | Bb | Gm | A).
    0 = pizzicato ostinato (GM 45) + a lazy boom-bap kick, the phone rises. Every giant word (beats 1, 3, 5) = ORCHESTRA HIT (GM 55) + timpani
    and adds one section: 1 strings (GM 48), 3 dusty snare + hats, 5 French horn line (GM 60).
    Snare roll 6-6.5, half-beat silence 6.5, DROP 7 on the price stamp = full beat + brass section stabs (GM 61) + choir (GM 52) + 808 sub + crash.
    TAP 9 = pizz chord + clap; chat 9.5 = celesta; cut 10.5; END 11 = orch hit + timpani roll, lighter groove under the number."""
    B = 60 / 90; g = lambda b: b * B; END = 10; DROP = 6; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (5.5 <= b < 6) or (9.5 <= b < 10)
    prog = [(38, [62, 65, 69]), (34, [62, 65, 70]), (31, [62, 67, 70]), (33, [61, 64, 69])]
    ch = lambda b: prog[int(b // 2) % 4]
    # pizzicato ostinato 8ths, throughout
    pz = []
    for i in range(0, NB * 2):
        b = i / 2
        if cut(b) or b > END + 3: continue
        r, c = ch(b); m = [r + 12, c[0], c[1], c[0], r + 24, c[2], c[1], c[0]][i % 8]
        pz.append((g(b), m, .4 * B, 92 if i % 2 == 0 else 74))
    pz += [(g(8) + j * .01, m, .5 * B, 112) for j, m in enumerate(ch(8)[1])]
    M.bus['pizz'] = sf_part(pz, secs, 0, 45, gain=-2, rev=30)
    # orchestra hits + timpani on the words, the drop and the end
    hits = [0, 2, 4, DROP, END]
    oh = []
    for b in hits:
        r, c = ch(b); oh += [(g(b) + j * .004, m, .7 * B, 120) for j, m in enumerate([r + 12] + [x + 12 for x in c])]
        M.add('timp', g(b), timp(r + 12 if b < DROP else r, 1.4), .9 if b < DROP else 1.1)
    for k in range(10): M.add('timp', g(END - 1) + k * B / 10, timp(38, .4), .1 + k * .03)
    M.bus['hit'] = sf_part(oh, secs, 0, 55, gain=-1, rev=45)
    # strings from 1
    sr = [(g(b), m, 2 * B, 76) for b in range(0, int(END) + 3, 2) for m in ch(b)[1] if not cut(b)]
    M.bus['str'] = sf_part(sr, secs, 0, 48, gain=-3, rev=50)
    # drums: kick boom-bap from 0; snare+hats from 3; full from drop
    for i in range(0, NB * 2):
        b = i / 2
        if cut(b): continue
        lite = b >= END
        if b % 4 in (0, 2.5) or (b >= DROP and b % 4 in (1.75 + .25, 3.5) and False):
            M.add('drums', g(b), kick(.45, 46), .55 if b < DROP else (.6 if lite else .9)); M.kicks.append(g(b))
        if b >= DROP and b % 4 == 3.5 and not lite: M.add('drums', g(b), kick(.4, 46), .6); M.kicks.append(g(b))
        if b >= 2 and b % 2 == 1: M.add('drums', g(b), dusty_snare(), .5 if b < DROP else (.4 if lite else .7), .05)
        if b >= 2: M.add('drums', g(b) + (.02 if i % 2 else 0), hat(), .05 if i % 2 else .08, -.3)
        if b >= DROP and i % 2 and not lite: M.add('drums', g(b) + .015, hat(), .04, .3)
    for k in range(8): M.add('drums', g(5 + k * .0625), dusty_snare(), .06 + k * .04, -.2 + k * .05)
    for b in (8,): M.add('drums', g(b), clap(), .4, .1)
    # French horn line from 5
    hn = [(g(4), 69, 1 * B, 92), (g(5), 70, .45 * B, 88), (g(5.5) - .02, 69, .3 * B, 80)]
    hn += [(g(b), m, d * B, 96) for b, m, d in ((6, 74, 1), (7, 72, .5), (7.5, 70, .5), (8, 69, 1.5), (10, 74, 2))]
    M.bus['horn'] = sf_part(hn, secs, 0, 60, gain=-2, rev=45)
    # drop: brass section stabs + choir + 808
    br = []
    for b in (DROP, DROP + 1.5, DROP + 2, DROP + 3.5, END):
        if cut(b): continue
        br += [(g(b) + j * .005, m, (.9 if b == END else .35) * B, 116) for j, m in enumerate([ch(b)[0] + 24] + ch(b)[1])]
    M.bus['brass'] = sf_part(br, secs, 0, 61, gain=-2, rev=40)
    cr = [(g(b), m, 2 * B, 72) for b in range(DROP, int(END) + 3, 2) for m in ch(b)[1] if not cut(b)]
    M.bus['choir'] = sf_part(cr, secs, 0, 52, gain=-3, rev=60)
    for b in range(DROP, NB, 2):
        if cut(b): continue
        M.add('sub', g(b), b808(ch(b)[0], 2 * B * .95), .4 if b < END else .3)
    cel = [(g(8.5), 86, .6, 100), (g(8.5) + .1, 89, .7, 96), (g(8.5) + .2, 93, .9, 92)]
    M.bus['cel'] = sf_part(cel, secs, 0, 8, gain=-3, rev=50)
    for b in (DROP, END): M.add('drums', g(b), crash(), .12, .2)
    G = dict(pizz=1.4, hit=1.7, timp=.6, str=.6, drums=.9, horn=.42, brass=2.6, choir=.8, sub=.8, cel=1.3)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.35)
    for k in ('str', 'choir', 'pizz'): M.bus[k] = M.bus[k] * (0.65 + 0.35 * sc)
    fx = [(0.0, 'impact', .18, 0)] + [(g(b) + g(1.4) - .3, 'whoosh', .14, 0, {'d': .3, 'low': True}) for b in (0, 2, 4)] + \
         [(g(DROP), 'riser', .16, 0, {'d': .9}), (g(DROP), 'impact', .3, 0), (g(8) - .03, 'tap', .7, 0), (g(8), 'haptic', .2, 0),
          (g(8.5), 'send', .3, .3), (g(END), 'impact', .3, 0), (g(END) + .45, 'digits', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


def guitar_chord(notes, d, drive=4.0, cutoff=3200):
    """overdriven power chord (synth: detuned saws -> tanh -> cab lpf)"""
    t = T(d); x = np.zeros(len(t))
    for m in notes:
        for det in (-.06, .06): x += saw(mtof(m) * 2 ** (det / 12), d)
    x = np.tanh(x * drive) * .5
    x = lpf(hpf(x, 90), cutoff, 4) * np.minimum(1, t / .004) * np.exp(-t * .9)
    x[-300:] *= np.linspace(1, 0, 300); return st(x, .012)


def filt_region(x, t0, t1, t2, f0, f1):
    """low-pass from t0; cutoff f0 until t1, then opens to f1 at t2; untouched after t2"""
    y = x.copy(); blk = 1024; a = int(t0 * SR); e = min(int(t2 * SR), len(x))
    for i in range(a, e, blk):
        t = i / SR; k = 0 if t < t1 else (t - t1) / (t2 - t1)
        fc = f0 * (f1 / f0) ** min(1, k)
        lo = max(0, i - 4096); seg = lpf(x[lo:i + blk], fc, 2)
        y[i:i + blk] = seg[-len(x[i:i + blk]):]
    return y


def reel65(video='../out/reel65_raw.mp4', out='../out/REEL2-2026-12-26.mp4'):
    """Car garages, 'the button', starts on the result. BLUES-ROCK SHUFFLE 96 bpm, E (E7 | A7 | E7 | B7, 2 beats each), triplet swing.
    0-2 RESULT: the full band at once (shuffle kit, boogie bass GM 33, overdriven boogie guitar riff root-5/root-6) + a notification chime on the bubble.
    2 PULL BACK / rewind: reverse whoosh, the band drops into a muffled flashback (low-pass 600 Hz), guitar out, bass + kick + rim + organ pad (GM 16).
    3-4.5 PUSH into the button: the low-pass opens 600 Hz -> 5 kHz, snare roll 4-4.5, half-beat silence 4.5.
    TAP 5 = everything back + organ stab + crash; typing = rim ticks; SEND 6.75 = guitar lick up the E blues scale + send; cut 9.5; END 10 = E9 ring + crash."""
    B = 60 / 96; g = lambda b: b * B; END = 10; TAP = 5; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (4.5 <= b < 5) or (9.5 <= b < 10)
    sw = 2 / 3
    prog = [(40, 'E7'), (45, 'A7'), (40, 'E7'), (47, 'B7')]
    root = lambda b: prog[int(b // 2) % 4][0]
    band_on = lambda b: (b < 2) or (b >= TAP)
    gtr = np.zeros((M.N, 2))
    for i in range(0, NB):
        for half in (0, sw):
            b = i + half
            if cut(b) or b > END + 6: continue
            lite = b >= END
            r = root(b)
            # drums: shuffle hats/ride, kick 1 & 3 (+ the swung 'and' of 2), snare 2 & 4
            if band_on(b) or 2 <= b < TAP:
                M.add('drums', g(b) + (.012 if half else 0), hat(), (.07 if half else .1) * (.6 if lite else 1), -.3)
            if half == 0 and i % 2 == 0: M.add('drums', g(b), kick(.4, 48), .55 if lite else .85); M.kicks.append(g(b))
            if half and i % 4 == 1 and band_on(b): M.add('drums', g(b), kick(.35, 48), .5)
            if half == 0 and i % 2 == 1 and band_on(b): M.add('drums', g(b), snare(), .42 if lite else .62, .05)
            if half == 0 and i % 2 == 1 and not band_on(b): M.add('drums', g(b), rim(), .25, .2)
            # boogie guitar: root-5 on the beat, root-6 on the swung 8th
            if band_on(b) and not lite:
                x = guitar_chord([r, r + 7] if half == 0 else [r, r + 9], sw * B * .95, drive=3.5, cutoff=2800)
                o = int(g(b) * SR); n = min(len(x), M.N - o); gtr[o:o + n] += x[:n] * (.9 if half == 0 else .75)
    M.bus['gtr'] = gtr
    # boogie bass (walking up r, 3, 5, 6, b7, 6, 5, 3 in swung 8ths)
    bs = []
    walk = [0, 4, 7, 9, 10, 9, 7, 4]
    for i in range(0, NB):
        for j, half in enumerate((0, sw)):
            b = i + half
            if cut(b) or b > END + 6: continue
            bs.append((g(b), root(b) - 12 + walk[(i * 2 + j) % 8], sw * B * .9, 100 if half == 0 else 84))
    M.bus['bass'] = sf_part(bs, secs, 0, 33, gain=-2, rev=15)
    # organ pad in the flashback, stabs on the tap and afterwards on the swung 'and' of 4
    og = [(g(2), m, 3 * B, 70) for m in (52, 56, 59, 62)] + [(g(TAP) + j * .005, m, .5 * B, 112) for j, m in enumerate((64, 68, 71, 74))]
    for i in range(TAP + 1, int(END) + 2):
        if i % 2 == 1 and not cut(i + sw): og += [(g(i + sw) + j * .004, root(i) + 24 + iv, .3 * B, 96) for j, iv in enumerate((0, 4, 10))]
    og += [(g(END) + j * .01, m, 2.2 * B, 104) for j, m in enumerate((52, 56, 59, 62, 66))]
    M.bus['organ'] = sf_part(og, secs, 0, 16, gain=-2, rev=40)
    # notification chime on the bubble + send lick + end ring
    cel = [(.08, 88, .5, 104), (.2, 92, .7, 100)]
    M.bus['cel'] = sf_part(cel, secs, 0, 8, gain=-3, rev=45)
    lick = [(g(6.75) + k * B / 3, m, .3 * B, 104) for k, m in enumerate((64, 67, 69, 70, 71, 74, 76))]
    lick += [(g(END), 52, 2.4 * B, 112), (g(END) + .01, 59, 2.4 * B, 108), (g(END) + .02, 64, 2.4 * B, 104), (g(END) + .03, 68, 2.4 * B, 100), (g(END) + .04, 74, 2.4 * B, 96)]
    M.bus['lead'] = sf_part(lick, secs, 0, 29, gain=-2, rev=35)
    for k in range(8): M.add('drums', g(4 + k * .0625), snare(), .06 + k * .045, -.2 + k * .05)
    for b in (TAP, END): M.add('drums', g(b), crash(), .1, .2)
    # flashback: muffle everything that plays 2..5, opening from 3 to 4.5
    for k in ('drums', 'bass', 'gtr', 'organ'):
        M.bus[k] = filt_region(M.bus[k], g(2), g(3), g(4.5), 600, 5000)
    G = dict(drums=.8, gtr=.62, bass=.8, organ=1.0, cel=1.3, lead=1.4)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.3)
    for k in ('organ', 'gtr'): M.bus[k] = M.bus[k] * (0.7 + 0.3 * sc)
    fx = [(0.05, 'notify', .3, 0), (g(2) - .05, 'out', .22, 0), (g(3), 'whoosh', .14, 0, {'d': .8, 'low': True}),
          (g(TAP) - .03, 'tap', .7, 0), (g(TAP), 'haptic', .2, 0), (g(5.6), 'whoosh', .12, -.3, {'d': .4}),
          (g(6.75), 'send', .4, .3), (g(END), 'impact', .3, 0), (g(END) + .45, 'digits', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('64', 'all'): print(reel64())
    if w in ('65', 'all') and 'reel65' in globals(): print(reel65())
