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
