"""Scores for the 31.12 reels (music3). python3 score_3112.py [72|73] [--dump]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def dump(M):
    for k, v in M.bus.items(): print(k, round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), 1))


def reel72(video='../out/reel72_raw.mp4', out='../out/REEL-2026-12-31.mp4'):
    """Physiotherapists POV 22:47. 90 bpm, F# minor (F#m9 | Dmaj7 | Bm9 | C#7sus, 4 beats each).
    NIGHT 0–4 = TRIP-HOP in the dark: muffled Rhodes (LPF 900), slow heavy kick + rim, vinyl, a soft music-box glint per search result (0.55/0.73/0.91 s).
    TAP 4 (result) = the filter half-opens, upright bass enters, brushed hats (site on screen). Snare drag 7→8.
    TAP 8 (WhatsApp) = DROP: JAZZ-HOP: full dusty kit, muted-trumpet hook (GM 59), Rhodes open, string pad; message sent 9.5 = vibes chime;
    half-beat cut 12.5; END 13 = F#m9 bloom + lighter groove."""
    B = 60 / 90; g = lambda b: b * B; END = 13; T1 = 4; DROP = 8; SEND = 9.5; secs = g(END) + 3.3; M = Mix(secs)
    cut = lambda b: (12.5 <= b < 13)
    prog = [(30, [54, 57, 61, 64, 68]), (26, [54, 57, 61, 62, 66]), (23, [50, 54, 57, 61, 62]), (25, [54, 56, 59, 61, 66])]
    ch = lambda b: prog[int(b // 4) % 4]
    rh = []
    for b0 in range(0, END + 8, 2):
        if cut(b0): continue
        r, c = ch(b0); v = 66 if b0 < DROP else (80 if b0 < END else 62)
        for j, m in enumerate(c): rh.append((g(b0) + j * .03, m, 1.9 * B, v))
    rhodes = sf_part(rh, secs, 0, 4, gain=-2, rev=40)
    # filter automation: 900 Hz → 2500 at T1 → open at DROP
    lo, mid, hi = lpf(rhodes, 900), lpf(rhodes, 2500), rhodes
    e1 = np.zeros(M.N); e2 = np.zeros(M.N)
    a = int(g(T1) * SR); e1[a:] = np.minimum(1, np.arange(M.N - a) / (.3 * SR))
    a = int(g(DROP) * SR); e2[a:] = 1
    M.bus['rhodes'] = (lo * (1 - e1[:, None]) + mid * e1[:, None]) * (1 - e2[:, None]) + hi * e2[:, None]
    vn = vinyl(secs); M.bus['vinyl'] = vn * 1.5
    # drums
    for i in range(0, int((END + 6) * 4)):
        b = i / 4; bb = b % 4
        if cut(b): continue
        lite = b >= END
        pre = b < DROP
        if bb in (0, 2.75) or (not pre and bb == 1.75):
            M.add('drums', g(b), kick(.5, 46), (.7 if pre else .95) * (.7 if lite else 1)); M.kicks.append(g(b))
        if bb in (1, 3):
            if pre: M.add('drums', g(b), rim(), .45, -.2)
            else: M.add('drums', g(b), snare(), .5 if lite else .8, .05)
        if b >= T1 and b % .5 == 0: M.add('drums', g(b) + (.05 if b % 1 else 0), hat(), .05 if pre else (.06 if lite else .1), .3)
    for k in range(8): M.add('drums', g(7 + k * .125), snare(), .03 + k * .02, -.2 + k * .05)
    # upright bass from T1
    bs = []
    for b in np.arange(T1, END + 6, 1):
        if cut(b): continue
        r = ch(b)[0]; m = r + (0 if b % 2 == 0 else 7) + 12
        bs.append((g(b), m, .9 * B, 92 if b < END else 70))
    M.bus['bass'] = sf_part(bs, secs, 0, 32, gain=-2, rev=20)
    # music-box glints on the 3 results + vibes chime on send
    gl = [(0.55, 85), (0.73, 88), (0.91, 92)]
    M.bus['box'] = sf_part([(t, m, .8, 96) for t, m in gl] + [(g(SEND), 97, 1.2, 100), (g(SEND) + .12, 101, 1.2, 90)], secs, 0, 10, gain=-2, rev=50)
    # muted trumpet hook after the drop
    hk = [(8, 73, .5), (8.5, 76, .5), (9, 78, 1), (10, 76, .5), (10.5, 73, .5), (11, 71, 1.5), (13.5, 73, .5), (14, 76, 1), (15, 73, 2)]
    M.bus['tpt'] = sf_part([(g(b), m, d * B * .9, 96) for b, m, d in hk], secs, 0, 59, gain=-2, rev=40)
    pd = []
    for b0 in range(DROP, END + 8, 4):
        r, c = ch(b0)
        for m in c[:3]: pd.append((g(b0), m + 12, 4 * B, 64))
    M.bus['pad'] = sf_part(pd, secs, 0, 49, gain=-2, rev=55)
    M.bus['hit'] = sf_part([(g(END) + j * .03, m, 2.6, 104) for j, m in enumerate((42, 54, 57, 61, 64, 68))], secs, 0, 0, gain=-2, rev=45)
    for b in (DROP, END): M.add('drums', g(b), crash(), .12, .2)
    G = dict(rhodes=1.4, vinyl=1.3, drums=1.25, bass=1.7, box=2.6, tpt=2.2, pad=2.0, hit=1.6)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.25)
    for k in ('bass', 'pad'): M.bus[k] = M.bus[k] * (0.75 + 0.25 * sc)
    fx = [(g(T1) - .03, 'tap', .6, 0), (g(T1), 'whoosh', .08, 0, {'d': .4}), (g(DROP) - .03, 'tap', .7, 0), (g(DROP), 'haptic', .2, 0),
          (g(DROP), 'impact', .18, 0), (g(SEND), 'send', .3, .3), (g(END), 'impact', .24, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


def reel73(video='/home/claude/demos/out/reel73_raw.mp4', out='/home/claude/demos/out/REEL2-2026-12-31.mp4'):
    """Cosmeticians, satisfying scroll with 3 stops (beats 4/8/12), WA tap 15, LAST DAY. ELECTRO SWING 124 bpm, G minor (Gm | Eb7 | Cm7 | D7, 4 beats each).
    Intro 0–4 = clarinet lead (GM 71) + walking upright bass + swung hats, no kick (phone drifts). Each scroll STOP lands on its beat with a brass
    stab (GM 61) and adds a layer: 4 = four-on-floor kick + clap 2&4, 8 = brass-section offbeat riff, 12 = stride piano (GM 0) + swung shaker.
    Snare roll 14→15; TAP 15 = brass fall + clap; bubble 15.5 = vibes; half-beat cut 18.5; END 19 = big Gm6 brass + crash, lighter groove."""
    B = 60 / 124; g = lambda b: b * B; END = 19; secs = g(END) + 3.3; M = Mix(secs)
    cut = lambda b: (18.5 <= b < 19)
    sw = lambda b: b + (.08 if (b % 1) == .5 else 0)   # swing the off-8ths
    prog = [(43, [55, 58, 62, 64]), (39, [55, 58, 61, 63]), (36, [55, 58, 60, 63]), (38, [54, 57, 60, 62])]
    ch = lambda b: prog[int(b // 4) % 4]
    for i in range(0, int((END + 6) * 2)):
        b = i / 2
        if cut(b): continue
        lite = b >= END; bb = b % 4
        if b >= 4 and b % 1 == 0:
            M.add('drums', g(b), kick(.35, 52), .6 if lite else .9); M.kicks.append(g(b))
            if bb in (1, 3): M.add('drums', g(b), clap(), .3 if lite else .5); M.add('drums', g(b), snare(), .25 if lite else .4, .05)
        M.add('drums', g(sw(b)), hat(open_=(b % 1 == .5 and b >= 8)), (.05 if lite else .09), .3)
        if b >= 12 and not lite: M.add('drums', g(sw(b)) + .02, hat(), .05, -.4)
    for k in range(8): M.add('drums', g(14 + k * .125), snare(), .03 + k * .02, -.2 + k * .05)
    # walking bass
    wb = []
    for b in range(0, END + 6):
        if cut(b): continue
        r, c = ch(b); steps = [0, 3, 7, 5] if b % 4 < 4 else [0]
        wb.append((g(b), r + 12 + steps[b % 4] - (12 if steps[b % 4] > 6 else 0), .85 * B, 96 if b < END else 76))
    M.bus['bass'] = sf_part(wb, secs, 0, 32, gain=-2, rev=20)
    # clarinet lead (G harmonic minor flavour), swung
    cl_ = [(0, 74, .5), (.5, 75, .5), (1, 74, .5), (1.5, 73, .5), (2, 74, 1), (3, 70, .5), (3.5, 67, .5),
           (4.5, 79, .5), (5, 78, .5), (5.5, 79, .5), (6, 82, 1), (7, 79, 1),
           (16, 74, .5), (16.5, 77, .5), (17, 79, 1), (17.5, 82, 1)]
    M.bus['clar'] = sf_part([(g(sw(b)), m, d * B * .9, 98) for b, m, d in cl_] + [(g(15) + j * .04, m, .3, 104) for j, m in enumerate((86, 84, 82, 79, 77, 74))], secs, 0, 71, gain=-2, rev=35)
    # brass: stabs on the stops, offbeat riff from 8, fall on the tap, big end chord
    br = []
    for b0 in (4, 8, 12):
        r, c = ch(b0)
        for m in c: br.append((g(b0), m + 12, .35, 120))
    for b in np.arange(8, END + 6, 1):
        if cut(b) or b >= END + 4: continue
        r, c = ch(b)
        if b % 2 == 1:
            for m in c[1:]: br.append((g(b + .5) + .08 * B, m + 12, .22, 92 if b < END else 70))
    for j, m in enumerate((79, 74, 70, 67)): br.append((g(15) + j * .01, m, .5, 116))
    for m in (43, 55, 58, 62, 64, 67): br.append((g(END), m + 12 if m > 50 else m, 1.6, 120))
    M.bus['brass'] = sf_part(br, secs, 0, 61, gain=-2, rev=35)
    # stride piano from 12
    pn = []
    for b in np.arange(12, END + 6, 1):
        if cut(b): continue
        r, c = ch(b)
        if b % 1 == 0: pn.append((g(b), r + 12, .3, 92))
        for m in c: pn.append((g(sw(b + .5)), m + 12, .25, 82 if b < END else 64))
    M.bus['piano'] = sf_part(pn, secs, 0, 0, gain=-2, rev=30)
    M.bus['bell'] = sf_part([(g(15.5), 91, 1.2, 100), (g(15.5) + .12, 94, 1.2, 90)], secs, 0, 11, gain=-3, rev=50)
    for b in (4, 8, 12, END): M.add('drums', g(b), crash(), .1, .2)
    M.add('drums', g(15), clap(), .5)
    G = dict(drums=.85, bass=2.0, clar=4.2, brass=4.0, piano=1.5, bell=3.0)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.25)
    for k in ('bass', 'piano', 'brass'): M.bus[k] = M.bus[k] * (0.75 + 0.25 * sc)
    fx = [(g(4), 'whoosh', .08, -.2, {'d': .3}), (g(8), 'whoosh', .08, .2, {'d': .3}), (g(12), 'whoosh', .08, -.2, {'d': .3}),
          (g(15) - .03, 'tap', .7, 0), (g(15), 'haptic', .2, 0), (g(15.5), 'send', .3, .3), (g(END), 'impact', .24, 0), (g(END) + .45, 'digits', .2, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('72', 'all'): print(reel72())
    if w in ('73', 'all') and 'reel73' in globals(): print(reel73())
