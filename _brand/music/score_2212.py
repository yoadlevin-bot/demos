"""Scores for the 22.12 reels (music3). python3 score_2212.py [56|57|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def reel56(video='../out/reel56_raw.mp4', out='../out/REEL-2026-12-22.mp4'):
    """Physiotherapists old->new. 116 bpm. OLD (beats 0-5.5): dusty LO-FI D minor (muffled mono Rhodes Dm9 | Bbmaj7, lazy boom-bap,
    vinyl, pinch 'squeeze'); each ring (1.5/2.75/4) = low Rhodes clunk. TAPE-STOP 5.5->6.
    DROP on 6 (new phone slides in) = ELECTRO-SWING (Dm | Gm | A7 | Dm): four-on-floor, claps 2&4, SWUNG hats, upright bass walking
    (GM 32), stride piano off-beat chords (GM 0), muted-trumpet stabs (GM 59) on the drop and the dolly; trumpet hook (GM 56) from the
    dolly (8); snare roll 9-10, TAP 10 = brass stab, bubble 10.5 = vibes bell; half-beat cut 14.5; END 15 = big brass chord + crash."""
    B = 60 / 116; g = lambda b: b * B; END = 15; DROP = 6; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (14.5 <= b < 15)
    sw = lambda b: g(b) + (B * .16 if abs((b * 2) % 2 - 1) < 1e-6 else 0)  # swing the off-8ths
    # ---------- OLD: lo-fi ----------
    lo = Mix(secs); rh = []
    for b, ch in ((0, [38, 45, 48, 53, 57, 64]), (2, [34, 41, 45, 50, 57, 62]), (4, [38, 45, 48, 53, 57, 64])):
        rh += [(g(b) + j * .025, m, 1.9 * B, 72) for j, m in enumerate(ch)]
    rh += [(g(b), m, .5 * B, 86) for b in (1.5, 2.75, 4) for m in (26, 33)]
    lo.bus['rh'] = sf_part(rh, secs, 0, 4, gain=-3, rev=25) * .85
    for b in (0, 1.75, 2.5, 4, 5.25): lo.add('dr', g(b), kick(.4, 48), .8)
    for b in (1, 3, 5): lo.add('dr', g(b), snare(), .38)
    for i in range(0, 22): lo.add('dr', g(i * .5) + (.04 if i % 2 else 0), hat(), .05)
    y = sum(lo.bus.values()); y = lpf(y, 1150, 2); y = np.repeat(y.mean(1, keepdims=True), 2, 1)
    tt = np.arange(len(y)) / SR
    y = y * (1 + .005 * np.sin(2 * np.pi * .55 * tt))[:, None]
    y = y * (1 - .25 * np.exp(-((tt - .45) / .2) ** 2))[:, None]
    y[int(g(DROP) * SR):] = 0; y = tape_stop(y, g(5.5), g(DROP)); nd = int(g(DROP) * SR)
    M.bus['lofi'] = y * .95 + vinyl(secs) * np.r_[np.ones(nd), np.zeros(M.N - nd)][:, None]
    # ---------- NEW: electro-swing ----------
    prog = [(38, [62, 65, 69]), (43, [62, 67, 70]), (45, [61, 64, 67, 69]), (38, [62, 65, 69, 72])]
    ch = lambda b: prog[int((b - DROP) // 2) % 4]
    for i in range(DROP, NB):
        b = float(i)
        if cut(b): continue
        lite = b >= END
        M.add('drums', g(b), kick(.38, 54), .6 if lite else .9); M.kicks.append(g(b))
        if i % 2 == 1 and not (9 <= b < 10): M.add('drums', g(b), clap(), .25 if lite else .42)
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b): continue
        M.add('drums', sw(b), hat(open_=(i % 2 == 1 and b < END)), .06 if i % 2 else .04, .35)
    for k in range(8): M.add('drums', g(9 + k * .125), snare(), .1 + k * .04, -.2 + k * .05)
    # walking upright bass
    bs = []
    for bar in range(DROP, NB, 2):
        r = ch(bar)[0]
        for o, m in ((0, r), (.5, r + 12), (1, r + 7), (1.5, r + 10)):
            b = bar + o
            if cut(b) or (10 <= b < 10.5): continue
            bs.append((sw(b), m, .45 * B, 104 if b < END else 84))
    M.bus['bass'] = sf_part(bs, secs, 0, 32, gain=-1, rev=10)
    # stride piano: off-beat chord stabs
    pn = []
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if i % 2 == 0 or cut(b) or b > END + 2: continue
        for j, m in enumerate(ch(b)[1]): pn.append((sw(b) + j * .006, m, .22 * B, 88))
    M.bus['piano'] = sf_part(pn, secs, 0, 0, gain=-2, rev=25)
    # muted-trumpet stabs on drop / dolly / tap
    st_ = []
    for b0 in (DROP, DROP + .5, 8, 8.75, 10, END):
        for m in ch(b0)[1]: st_.append((g(b0), m + 12, (.35 if b0 != END else 1.6) * B, 100))
    M.bus['stab'] = sf_part(st_, secs, 0, 59, gain=-2, rev=35)
    # trumpet hook from the dolly
    hook = [(0, 74, .5), (.5, 77, .5), (1, 81, .75), (1.75, 79, .25), (2, 77, .5), (2.5, 76, .5), (3, 74, 1)]
    ld = [(sw(8 + o), m, d * B, 96) for o, m, d in hook if not (9.75 <= 8 + o < 10.25)]
    ld += [(sw(11 + o), m, d * B, 92) for o, m, d in hook if 11 + o < 14.5]
    M.bus['lead'] = sf_part(ld, secs, 0, 56, gain=-2, rev=45)
    bl = [(g(10.5), 81, .6, 100), (g(10.5) + .09, 86, .7, 96), (g(END), 74, 1.4, 90), (g(END), 81, 1.4, 84)]
    M.bus['bell'] = sf_part(bl, secs, 0, 11, gain=-3, rev=50)
    for b in (DROP, END): M.add('drums', g(b), crash(), .08, .2)
    M.bus['bass'] *= 1.0; M.bus['piano'] *= 1.5; M.bus['stab'] *= 1.3; M.bus['lead'] *= 1.7; M.bus['bell'] *= .9; M.bus['drums'] *= .8
    sc = M.sidechain(.4)
    for k in ('bass', 'piano'): M.bus[k] = M.bus[k] * (0.6 + 0.4 * sc)
    fx = [(0.0, 'whoosh', .12, 0, {'d': .3}), (g(1.5), 'marker', .16, .3), (g(2.75), 'marker', .16, -.4), (g(4), 'marker', .16, .3),
          (g(DROP), 'whoosh', .3, -.5, {'up': True, 'd': .45}), (g(DROP), 'riser', .2, 0, {'d': .9}),
          (g(8), 'whoosh', .2, 0, {'low': True, 'd': .6}), (g(10) - .03, 'tap', .7, 0), (g(10), 'haptic', .2, 0), (g(10.5), 'send', .38, .3),
          (g(END), 'impact', .35, 0), (g(END) + .45, 'digits', .26, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def conga(f=200, d=.22, slap=False):
    t = T(d); fr = f * (1 + .35 * np.exp(-t * 60))
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * (22 if slap else 12))
    if slap: y += bpf(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 70) * .6
    return y * .7


def cowbell():
    d = .25; t = T(d); y = (np.sign(np.sin(2 * np.pi * 562 * t)) + np.sign(np.sin(2 * np.pi * 845 * t))) * .5
    return bpf(y, 500, 3000) * np.exp(-t * 18) * .35


def reel57(video='../out/reel57_raw.mp4', out='../out/REEL2-2026-12-22.mp4'):
    """Mortgage advisors A/B. SALSA-POP 104 bpm, A minor (Am | Dm | G | C). Beats 0-6: piano MONTUNO (GM 0) + clave 2-3 + guiro-like shaker,
    no bass. A on beat 2 = trumpets (GM 56) rising figure; B on 4 = trombone (GM 57) falling answer. Half-beat breath 5.5.
    DROP on 6 (both phones + 'A או B'): conga tumbao, cowbell on the beat, baby bass anticipated tumbao (GM 33), soft kick, horns together;
    timbale roll 9-10; TAP 10 = horn-section stab; bubble 10.5 = vibes; half-beat cut 14.5; END 15 = horn chord + crash, lighter groove."""
    B = 60 / 104; g = lambda b: b * B; END = 15; DROP = 6; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (14.5 <= b < 15) or (5.5 <= b < 6) or (9.75 <= b < 10)
    prog = [(45, [57, 60, 64]), (38, [57, 62, 65]), (43, [55, 59, 62]), (36, [55, 60, 64])]
    ch = lambda b: prog[int(b // 2) % 4]
    # montuno: syncopated broken octaves/chords on the 8ths (2-bar = 4 beats here, simplified per 2 beats)
    pat = [0, .5, 1, 1.5]
    mt = []
    for i in range(NB * 2):
        b = i / 2
        if cut(b) or b > END + 2.5 or (END < b < END + .5): continue
        notes = ch(b)[1]; k = i % 4
        sel = [notes[0] + 12, notes[2] + 12] if k in (0, 3) else [notes[1] + 12, notes[0] + 24]
        for j, m in enumerate(sel): mt.append((g(b) + j * .004, m, .3 * B, 92 if b >= DROP else 82))
    M.bus['piano'] = sf_part(mt, secs, 0, 0, gain=-2, rev=25)
    clave = [0, .75, 1.5, 2.5, 3]  # 4-beat cell
    for bar in range(0, NB, 4):
        for o in (1, 2, 2.75, 3.5, 4.5):  # 2-3 son clave over 2 cells
            b = bar + o - 1
            if not cut(b): M.add('perc', g(b), rim(), .2, .35)
    for i in range(NB * 4):
        b = i / 4
        if cut(b): continue
        M.add('perc', g(b), hat(), .035 if i % 2 else .05, -.4)
    # after the drop
    for i in range(DROP, NB):
        b = float(i)
        if cut(b): continue
        lite = b >= END
        M.add('drums', g(b), kick(.3, 58), .45 if lite else .6); M.kicks.append(g(b))
        M.add('perc', g(b), cowbell(), .5 if not lite else .3, .25)
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b): continue
        k = i % 4  # tumbao: slap on 2, open tones on 4&
        if k == 1: M.add('perc', g(b), conga(320, slap=True), .55, -.3)
        if k == 3: M.add('perc', g(b), conga(196), .6, -.2)
        if k == 2: M.add('perc', g(b), conga(250), .35, -.25)
    bs = []
    for bar in range(DROP, NB, 2):
        r = ch(bar)[0]; nr = ch(bar + 2)[0]
        for o, m in ((0, r), (1.5, r + 7)):
            b = bar + o
            if not cut(b): bs.append((g(b), m, 1.2 * B, 104 if b < END else 84))
    M.bus['bass'] = sf_part(bs, secs, 0, 33, gain=-1, rev=10)
    for k in range(8): M.add('perc', g(9 + k * .125), conga(420 - k * 20, .12, slap=True), .15 + k * .04, .1 * (-1) ** k)
    tp = [(g(2) + k * .5 * B, m, .45 * B, 100) for k, m in enumerate([69, 72, 76, 81])]
    tp += [(g(DROP) + k * .5 * B, m, .45 * B, 96) for k, m in enumerate([69, 72, 76, 81])]
    for b0 in (10, END):
        for m in ch(b0)[1]: tp.append((g(b0), m + 12, (.3 if b0 == 10 else 1.5) * B, 104))
    tp += [(g(12 + k * .5), m, .4 * B, 88) for k, m in enumerate([81, 79, 76, 79, 81, 84])]
    M.bus['tpt'] = sf_part(tp, secs, 0, 56, gain=-2, rev=40)
    tb = [(g(4) + k * .5 * B, m, .5 * B, 100) for k, m in enumerate([64, 60, 57, 52])]
    tb += [(g(DROP + 2) + k * .5 * B, m, .5 * B, 96) for k, m in enumerate([64, 60, 57, 52])]
    tb += [(g(END), m, 1.5 * B, 96) for m in (45, 52)]
    M.bus['tbn'] = sf_part(tb, secs, 0, 57, gain=-2, rev=40)
    bl = [(g(10.5), 81, .8, 100), (g(10.5) + .1, 84, .8, 96)]
    M.bus['bell'] = sf_part(bl, secs, 0, 11, gain=-3, rev=50)
    M.add('drums', g(END), crash(), .06, .2); M.add('drums', g(DROP), crash(), .05, -.2)
    M.bus['piano'] *= 1.4; M.bus['perc'] *= 1.6; M.bus['drums'] *= .7; M.bus['tpt'] *= 1.2; M.bus['tbn'] *= 1.1; M.bus['bass'] *= 1.0; M.bus['bell'] *= .8
    sc = M.sidechain(.2); M.bus['bass'] = M.bus['bass'] * (0.8 + 0.2 * sc)
    fx = [(0.0, 'whoosh', .1, 0, {'d': .3}), (g(2), 'pop', .14, .4), (g(4), 'pop', .14, -.4), (g(DROP), 'whoosh', .16, 0, {'up': True, 'd': .4}),
          (g(8), 'scroll', .1, 0), (g(10) - .03, 'tap', .6, .3), (g(10), 'haptic', .18, .3), (g(10.5), 'send', .32, -.2),
          (g(END), 'impact', .22, 0), (g(END) + .45, 'digits', .2, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def busdump(fn):
    import music3
    orig = music3.finish
    def f(mix, *a, **k):
        for n, b in mix.bus.items(): print(n, round(20 * np.log10(np.sqrt((b ** 2).mean()) + 1e-9), 1))
        return orig(mix, *a, **k)
    globals()['finish'] = f; r = fn(); globals()['finish'] = orig; return r


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('56', 'all'): print(busdump(reel56))
    if w in ('57', 'all'): print(busdump(reel57))
