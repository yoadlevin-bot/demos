"""Scores for the 16.12 reels (music3). python3 score_1612.py [52|53|all]"""
import sys, os, numpy as np
sys.path.insert(0, '.')
from music3 import *


def sweep_lpf(x, t0, t1, f0, f1):
    y = x.copy(); blk = 1024
    for i in range(0, min(int(t1 * SR), len(x)), blk):
        t = i / SR; k = 0 if t < t0 else (t - t0) / (t1 - t0)
        fc = f0 * (f1 / f0) ** min(1, k)
        lo = max(0, i - 4096); seg = lpf(x[lo:i + blk], fc, 2)
        y[i:i + blk] = seg[-len(x[i:i + blk]):]
    return y


def thud():
    """tape slapped onto a screen: low boxy thud + sticky tape crackle"""
    d = .4; t = T(d); y = np.sin(2 * np.pi * np.cumsum(90 + 80 * np.exp(-t * 40)) / SR) * np.exp(-t * 12)
    y += bpf(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t * 25) * .35
    return np.tanh(y * 1.6) * .9


def roll(d):
    """paint roller: filtered noise with a rolling 'tick' pattern, rising in brightness"""
    t = T(d); n = rng.standard_normal(len(t)); y = np.zeros(len(t)); blk = 512
    for i in range(0, len(t), blk):
        fc = 600 + 3500 * (i / len(t)); seg = n[max(0, i - 1024):i + blk]
        y[i:i + blk] = bpf(seg, fc * .5, fc)[-len(n[i:i + blk]):]
    y *= (1 + .5 * np.sin(2 * np.pi * 22 * t)) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .1).clip(0)
    return y * .5


def tom(f=110):
    d = .35; t = T(d); return np.tanh(np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-t * 25)) / SR) * np.exp(-t * 9) * 1.6) * .8


def reel52(video='../out/reel52_raw.mp4', out='../out/REEL-2026-12-16.mp4'):
    """Renovation contractors, the site gets RENOVATED. 104 bpm, G minor.
    OLD (0-6): dusty lo-fi (mono, LPF 700, vinyl, wow): Rhodes Gm9 / Ebmaj7, lazy boom-bap. Tag on beat 1 = soft Rhodes clunk.
    Tapes slap on beats 3 and 4 = boxy thud + crackle (the beat stumbles under them).
    TAPE-STOP 6->7. DROP on 7 = BRASS BREAKBEAT (big beat): breakbeat kit (k 0, 1.75, 2.5 / s 1, 3), finger bass, organ stabs,
    brass section hits; the paint roller (7-9) = rising roller noise + the filter opening; dolly (10) = tom fill + low whoosh;
    scroll (11.5) = trumpet riff; snare roll into the TAP (15) = brass stab + clap; bubble (15.5) = vibes;
    half-beat cut 19.5, END on 20 = big brass Gm9 + crash, lighter groove under the number."""
    B = 60 / 104; g = lambda b: b * B; END = 20; DROP = 7; TAP = 15; secs = g(END) + 3.2; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (19.5 <= b < 20) or (14.5 <= b < 15)
    G = Mix(secs)
    # ---- OLD lo-fi part (0-7) ----
    lo_prog = [[55, 58, 62, 65, 69], [51, 55, 58, 62, 65]]
    rh = []
    for b0 in range(0, DROP, 2):
        ch = lo_prog[(b0 // 2) % 2]
        for j, m in enumerate(ch): rh.append((g(b0) + .02 + j * .018, m, 1.8 * B, 70))
    rh += [(g(3), m, .6, 80) for m in (43, 50)]  # clunk on the tag
    G.bus['rh'] = sf_part(rh, secs, 0, 4, gain=-2, rev=30)
    for i in range(0, DROP * 2):
        b = i / 2
        if i % 4 == 0 or i == 5: G.add('ldr', g(b) + .03, kick(.4, 48), .8)
        if i % 4 == 2: G.add('ldr', g(b) + .05, snare(), .45)
        G.add('ldr', g(b) + (.04 if i % 2 else 0), hat(), .05)
    G.bus['lbass'] = sf_part([(g(b), (43, 39)[(b // 2) % 2], 1.6 * B, 90) for b in range(0, DROP, 2)], secs, 0, 33, gain=-1, rev=10)
    # ---- NEW: brass breakbeat (7-) ----
    prog = [(43, [55, 58, 62, 65]), (39, [55, 58, 62, 67]), (36, [55, 58, 63, 67]), (38, [54, 57, 60, 62])]  # Gm7 Ebmaj7 Cm7 D7
    ch = lambda b: prog[int((b - DROP) // 2) % 4]
    patt_k = (0, 1.75, 2.5); patt_s = (1, 3)
    for bar in range(DROP, NB + 4, 4):
        for o in patt_k:
            b = bar + o
            if cut(b) or b >= NB: continue
            lite = b >= END
            G.add('dr', g(b), kick(.45, 52), .62 if lite else .95); M.kicks.append(g(b))
        for o in patt_s:
            b = bar + o
            if cut(b) or b >= NB or (TAP - 1 <= b < TAP): continue
            G.add('dr', g(b), snare(), .32 if b >= END else .55, .05); G.add('dr', g(b), clap(), .12 if b >= END else .22, .05)
        for o in (1.5, 3.75):  # ghost notes
            b = bar + o
            if not cut(b) and b < NB: G.add('dr', g(b), snare(), .12, -.1)
    for i in range(DROP * 4, NB * 4):
        b = i / 4
        if cut(b): continue
        G.add('dr', g(b) + (.014 if i % 2 else 0), hat(open_=(i % 8 == 6)), (.06 if i % 2 else .045) * (.7 if b >= END else 1), .3)
    # finger bass: syncopated
    bs = []
    for bar in range(DROP, NB + 2, 2):
        for o, iv in ((0, 0), (.75, 0), (1.5, 12), (1.75, 10)):
            b = bar + o
            if cut(b) or (TAP - .5 <= b < TAP) or b >= NB: continue
            bs.append((g(b), ch(b)[0] + iv, .35 * B, 100 if b < END else 80))
    G.bus['bass'] = sf_part(bs, secs, 0, 33, gain=-1, rev=8)
    # organ: offbeat stabs
    org = []
    for i in range(DROP, NB):
        for o in (.5, 1.5) if i % 2 == 0 else (.5,):
            b = i + o
            if cut(b) or b >= END + 2.5: continue
            org += [(g(b), m, .22 * B, 82) for m in ch(b)[1]]
    G.bus['org'] = sf_part(org, secs, 0, 16, gain=-2, rev=25)
    # brass section: hit on the drop, on each 2-bar start, trumpet riff on the scroll, stab on tap, end chord
    br = [(g(DROP), m, .6 * B, 112) for m in (55, 58, 62, 67)]
    br += [(g(b), m, .3 * B, 100) for b in (9, 13) for m in ch(b)[1][:3]]
    br += [(g(TAP), m, .45 * B, 115) for m in (55, 58, 62, 65)]
    br += [(g(END), m, 2.4 * B, 108) for m in (43, 55, 58, 62, 65, 69)]
    G.bus['brass'] = sf_part(br, secs, 0, 61, gain=-2, rev=35)
    riff = [(11.5, 67), (12, 70), (12.5, 72), (12.75, 74), (13.5, 72), (14, 70)]
    G.bus['tpt'] = sf_part([(g(b), m, .4 * B, 104) for b, m in riff], secs, 0, 56, gain=-2, rev=35)
    # dolly tom fill (9.5-10), snare roll into tap
    for k, f in enumerate((180, 150, 120, 95)): G.add('dr', g(9.5 + k * .125), tom(f), .5, .3 - k * .2)
    for k in range(6): G.add('dr', g(13.5 + k * .17), snare(), .1 + k * .04, -.2 + k * .06)
    G.add('dr', g(TAP), clap(), .5); G.add('dr', g(DROP), crash(), .08, .2); G.add('dr', g(END), crash(), .07, -.2)
    G.bus['vib'] = sf_part([(g(15.5), 79, .8, 100), (g(15.5) + .09, 82, .8, 96), (g(15.5) + .18, 86, 1.1, 96)], secs, 0, 11, gain=-2, rev=50)
    for k, f in (('rh', 2.0), ('lbass', 1.6), ('ldr', .9), ('bass', 2.0), ('org', 2.4), ('brass', 3.2), ('tpt', 2.4), ('vib', 1.4), ('dr', .85)):
        G.bus[k] = G.bus[k] * f
    if os.environ.get('DUMP'):
        for k, v in G.bus.items():
            a, b = (0, g(6)) if k in ('rh', 'lbass', 'ldr') else (g(8), g(14))
            print(k, round(20 * np.log10(np.sqrt((v[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9), 1))
    sc = M.sidechain(.4)
    for k in ('bass', 'org'): G.bus[k] = G.bus[k] * (0.6 + 0.4 * sc)
    nd = int(g(DROP) * SR)
    old = sum(G.bus[k] for k in ('rh', 'lbass', 'ldr'))
    old = np.repeat(old.mean(1, keepdims=True), 2, 1)
    tt = np.arange(len(old)) / SR; old = old * (1 + .008 * np.sin(2 * np.pi * .55 * tt))[:, None]
    old = lpf(old, 750, 2); old[nd:] = 0
    old = tape_stop(old, g(6), g(DROP) - .01)
    new = sum(v for k, v in G.bus.items() if k not in ('rh', 'lbass', 'ldr')); new[:nd] = 0
    new = sweep_lpf(new, g(DROP), g(9), 900, 16000)  # the roller 'paints' the sound open
    M.bus['old'] = old * 1.1; M.bus['new'] = new
    M.bus['vin'] = vinyl(secs) * np.r_[np.ones(nd), np.zeros(M.N - nd)][:, None] * 1.4
    for b, pan in ((1, -.3), (2, .3)): M.add('fx', g(b), thud(), .7, pan)
    M.add('fx', g(DROP), roll(2 * B), .35, 0)
    fx = [(0.0, 'whoosh', .12, 0, {'d': .3}), (g(3), 'pop', .12, -.4), (g(1), 'whoosh', .12, -.5, {'d': .22}), (g(2), 'whoosh', .12, .5, {'d': .22}),
          (g(DROP), 'whoosh', .22, 0, {'up': True, 'd': .45}), (g(10), 'whoosh', .18, -.3, {'d': .5}),
          (g(11.5), 'scroll', .07, 0), (g(TAP), 'riser', .14, 0, {'d': .8}), (g(TAP) - .03, 'tap', .6, 0), (g(TAP), 'haptic', .18, 0),
          (g(15.5), 'send', .28, .3), (g(END), 'impact', .26, 0), (g(END) + .45, 'digits', .22, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def timp(m, d=1.2):
    t = T(d); f = mtof(m); y = np.sin(2 * np.pi * f * t) * np.exp(-t * 3) + .4 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t * 5)
    y += lpf(rng.standard_normal(len(t)), 300) * np.exp(-t * 20) * .6
    return np.tanh(y * 1.3) * .8


def reel53(video='../out/reel53_raw.mp4', out='../out/REEL2-2026-12-16.mp4'):
    """Dental clinics x reservists, 'you don't need a 10,000 site'. CINEMATIC PIZZICATO -> ORCHESTRAL POP, 110 bpm, C major.
    0: the big '10,000' = timpani + low brass/string chord (serious, expensive); pizzicato ostinato (C minor-ish, A flat colour) ticking.
    Strike on beat 1 = pizz stab + whoosh. Roll-down 2-4.5 = descending pizzicato run, one note per digit step, landing on G.
    'מחיר קבוע' (5) = warm string chord (C major arrives). 'ובמילואים?' (6) = strings swell + snare roll; strike again on 7; half-beat silence 7.5.
    DROP on 8 ('2,600') = orchestral pop: kick 1/3 + clap 2/4, piano 8ths, legato strings, glockenspiel hook, pizz keeps going, crash.
    Phone rises (10) = string run up + whoosh; chips 11/12/13 = three rising glock notes; tap 15 = glock + clap; bubble 15.5 = celesta;
    half-beat cut 19.5, END on 20 = big C major + timpani, lighter groove under the number."""
    B = 60 / 110; g = lambda b: b * B; END = 20; DROP = 8; TAP = 15; secs = g(END) + 3.2; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (19.5 <= b < 20) or (7.5 <= b < 8)
    pre = [(36, [48, 51, 55, 60]), (32, [48, 51, 56, 60])]  # Cm | Ab
    prog = [(36, [60, 64, 67, 72]), (33, [60, 64, 69, 72]), (29, [60, 65, 69, 72]), (31, [59, 62, 67, 71])]  # C Am F G
    ch = lambda b: prog[int((b - DROP) // 2) % 4]
    # pizzicato ostinato throughout (8ths), minor before the drop (except 5-7 = C major), major after
    pz = []
    for i in range(0, NB * 2):
        b = i / 2
        if cut(b) or (2 <= b < 4.5) or b >= END + 2.5: continue
        if b < 5: c = pre[int(b // 2) % 2][1]
        elif b < DROP: c = [48, 52, 55, 60]
        else: c = ch(b)[1]
        m = c[(0, 2, 1, 3, 2, 1, 3, 2)[i % 8]] + (12 if b >= DROP else 0)
        pz.append((g(b), m, .2 * B, 92 if i % 2 == 0 else 74))
    run = [84, 82, 79, 77, 75, 72, 70, 67]  # the roll-down, one note per digit step
    pz += [(g(2 + k * .3125), m, .25 * B, 100) for k, m in enumerate(run)]
    pz += [(g(1), m, .3 * B, 100) for m in (48, 55)]
    M.bus['pz'] = sf_part(pz, secs, 0, 45, gain=-2, rev=35)
    # strings: low chord at 0, C major at 5, swell 6-7.5, legato after drop, run on 10, end chord
    stn = [(0.0, m, 1.9 * B, 92) for m in (36, 48, 51, 55)] + [(g(5), m, 1 * B, 86) for m in (48, 52, 55, 60)]
    stn += [(g(6), m, 1.45 * B, 70 + 12) for m in (53, 57, 60, 65)]
    for b0 in range(DROP, END, 2):
        if b0 >= 19.5: break
        stn += [(g(b0), m, min(2, 19.5 - b0) * B, 78) for m in ch(b0)[1][:3]]
    stn += [(g(9.5 + k * .0625), m, .1 * B, 70 + k * 3) for k, m in enumerate((72, 74, 76, 77, 79, 81, 83, 84))]
    stn += [(g(END), m, 2.6 * B, 96) for m in (48, 60, 64, 67, 72)]
    M.bus['str'] = sf_part(stn, secs, 0, 48, gain=-2, rev=55)
    M.bus['lbr'] = sf_part([(0.0, m, 1.6 * B, 96) for m in (36, 43, 48)] + [(g(END), m, 2 * B, 92) for m in (36, 43, 48)], secs, 0, 57, gain=-2, rev=45)
    M.add('dr', 0.0, timp(36), .9); M.add('dr', g(1), timp(43, .6), .5); M.add('dr', g(DROP), timp(36), .7); M.add('dr', g(END), timp(36), .8)
    for k in range(8): M.add('dr', g(6.5 + k * .125), snare(), .05 + k * .03, -.2 + k * .05)
    # drop groove
    for i in range(DROP, NB):
        b = float(i)
        if cut(b): continue
        lite = b >= END
        if i % 2 == 0: M.add('dr', g(b), kick(.45, 50), .6 if lite else .9); M.kicks.append(g(b))
        else: M.add('dr', g(b), clap(), .25 if lite else .4, .05)
        if i % 4 == 3 and not lite: M.add('dr', g(b + .5), kick(.4, 50), .55); M.kicks.append(g(b + .5))
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b): continue
        M.add('dr', g(b), hat(open_=(i % 2 == 1)), .05 if i % 2 else .04, .3)
    pn = []
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b) or b >= END + 2: continue
        pn += [(g(b), m, .4 * B, 76 if i % 2 else 88) for m in ch(b)[1]]
    pn += [(g(TAP), m, .8 * B, 100) for m in (72, 76, 79)]
    M.bus['pno'] = sf_part(pn, secs, 0, 0, gain=-2, rev=30)
    bs = []
    for i in range(DROP, NB):
        b = float(i)
        if cut(b) or (TAP - .5 <= b < TAP): continue
        bs.append((g(b), ch(b)[0] + (12 if i % 2 else 0), .9 * B, 100 if b < END else 80))
    M.bus['bass'] = sf_part(bs, secs, 0, 33, gain=-1, rev=10)
    hook = [(0, 79), (.5, 84), (1, 83), (1.5, 79), (2, 81), (3, 79), (3.5, 76)]
    gl = [(g(DROP + o), m, .5 * B, 96) for o, m in hook] + [(g(16 + o), m, .5 * B, 90) for o, m in hook if 16 + o < 19.5]
    gl += [(g(b), m, .6, 96) for b, m in ((11, 79), (12, 84), (13, 88))] + [(g(TAP), 91, .8, 100)]
    gl += [(g(END), 84, 1.2, 92), (g(END) + .08, 88, 1.2, 88)]
    M.bus['glk'] = sf_part(gl, secs, 0, 9, gain=-2, rev=45)
    M.bus['cel'] = sf_part([(g(15.5), 84, .8, 100), (g(15.5) + .09, 88, .8, 96), (g(15.5) + .18, 91, 1.1, 96)], secs, 0, 8, gain=-2, rev=50)
    M.add('dr', g(DROP), crash(), .07, .2); M.add('dr', g(END), crash(), .06, -.2); M.add('dr', g(TAP), clap(), .45)
    for k, f in (('pz', 2.8), ('str', 1.5), ('lbr', 1.6), ('pno', 1.8), ('bass', .8), ('glk', 2.4), ('cel', 1.4), ('dr', .85)):
        M.bus[k] = M.bus[k] * f
    if os.environ.get('DUMP'):
        for k, v in M.bus.items():
            print(k, 'pre', round(20 * np.log10(np.sqrt((v[:int(g(7) * SR)] ** 2).mean()) + 1e-9), 1), 'post', round(20 * np.log10(np.sqrt((v[int(g(8) * SR):int(g(15) * SR)] ** 2).mean()) + 1e-9), 1))
    sc = M.sidechain(.3)
    for k in ('pno', 'bass', 'str'): M.bus[k] = M.bus[k] * (0.7 + 0.3 * sc)
    fx = [(g(5), 'pop', .1, 0), (g(7), 'whoosh', .12, 0, {'d': .22}), (g(DROP), 'whoosh', .2, 0, {'up': True, 'd': .4}),
          (g(10), 'whoosh', .16, -.4, {'d': .45}), (g(11), 'pop', .08, .3), (g(12), 'pop', .08, .3), (g(13), 'pop', .08, .3),
          (g(TAP) - .03, 'tap', .6, -.3), (g(TAP), 'haptic', .18, -.3), (g(15.5), 'send', .28, .3), (g(END), 'impact', .24, 0), (g(END) + .45, 'digits', .22, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('52', 'all'): print(reel52())
    if w in ('53', 'all') and 'reel53' in globals(): print(reel53())
