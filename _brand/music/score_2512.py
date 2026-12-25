"""Scores for the 25.12 reels (music3). python3 score_2512.py [62|63|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def logdrum(m, d=.4):
    """Amapiano log drum: pitched, short pitch-drop, a bit of saturation and a hollow 'wood' overtone."""
    t = T(d); f = mtof(m) * (1 + .5 * np.exp(-t * 45))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5) + .25 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * np.exp(-t * 14)
    return np.tanh(y * 2.0) * .55


def wood():
    d = .07; t = T(d); return (np.sin(2 * np.pi * 1180 * t) + .5 * np.sin(2 * np.pi * 2450 * t)) * np.exp(-t * 90) * .45


def reel62(video='../out/reel62_raw.mp4', out='../out/REEL-2026-12-25.mp4'):
    """Accountants, Google without a site. 112 bpm, G minor.
    0-4.5 SEARCH: muffled jazzy piano Gm9 pad-chord + soft shaker; every result card (0, 1, 2) = a descending marimba note (D-C-Bb: 'others');
    our card (3) = low marimba A + suspended chord; ring 4.5 = low piano cluster + marker; 4.5-6.5 heartbeat sub-kick; half-beat stop 6.5.
    DROP 7 (circle wipe into the site) = AMAPIANO (Gm9 | Ebmaj9 | Cm9 | D7): soft four-on-floor, shaker 16ths, woodblock/rim on the off-beats,
    claps 2&4, syncopated LOG-DRUM bass, jazzy piano chords (GM 0) with the and-of-2 anticipation, airy pad (GM 89);
    scroll 9 / push 12 whoosh; snare roll 13; TAP 14 = piano stab + clap; bubble 14.5 = vibes; cut 20.5; END 21 big chord, lighter groove."""
    B = 60 / 112; g = lambda b: b * B; END = 21; DROP = 7; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (6.5 <= b < 7) or (20.5 <= b < 21)
    prog = [(43, [58, 62, 65, 69]), (39, [58, 62, 65, 67]), (36, [58, 63, 67, 70]), (38, [57, 60, 66, 72])]
    ch = lambda b: prog[int((b - DROP) // 4) % 4] if b >= DROP else prog[0]
    # ---- intro ----
    pi = [(g(0) + j * .02, m, g(6.4), 70) for j, m in enumerate((43, 58, 62, 65, 69))]
    intro = sf_part(pi, secs, 0, 0, gain=-3, rev=50); intro = lpf(intro, 1400)
    M.bus['intro'] = intro * .9
    mr = [(g(b), m, .5 * B, 104) for b, m in ((0, 74), (.5, 72), (1, 70), (2.5, 57))]
    mr += [(g(2.5) + .03, 62, 1.4 * B, 80), (g(2.5) + .06, 69, 1.4 * B, 80)]
    M.bus['mar'] = sf_part(mr, secs, 0, 12, gain=-2, rev=40)
    cl_ = [(g(4) + j * .01, m, 1.2 * B, 96) for j, m in enumerate((31, 32, 38))]
    M.bus['clus'] = sf_part(cl_, secs, 0, 0, gain=-2, rev=35)
    for i in range(0, int(6.5 * 4)):
        b = i / 4; M.add('perc', g(b) + (.01 if i % 2 else 0), hat(), .035 if i % 2 else .02, .3)
    for b in (4, 4.5, 5, 5.5, 6): M.add('perc', g(b), kick(.35, 44), .45); M.add('perc', g(b) + .14, kick(.3, 44), .25)
    # ---- amapiano ----
    for i in range(DROP, NB):
        b = float(i)
        if cut(b): continue
        lite = b >= END
        M.add('drums', g(b), kick(.32, 50), .5 if lite else .78); M.kicks.append(g(b))
        if i % 2 == 0 and not (13 <= b < 14): M.add('drums', g(b), clap(), .2 if lite else .34, .1)
        for q, v in ((.5, .07), (.25, .03), (.75, .04)):
            if not cut(b + q): M.add('drums', g(b + q) + (.012 if q != .5 else 0), hat(), v * (.6 if lite else 1), .3 if q == .25 else -.3)
        if not cut(b + .75): M.add('drums', g(b + .75), wood(), .3 if not lite else .18, -.4)
    for k in range(8): M.add('drums', g(13 + k * .125), snare(), .07 + k * .03, -.2 + k * .05)
    # log drum: syncopated pattern per 4 beats
    pat = ((0, 0), (.75, 0), (1.5, 7), (2.5, 0), (3, 12), (3.5, 10))
    for bar in range(DROP, NB, 4):
        for o, iv in pat:
            b = bar + o
            if cut(b) or (13.75 <= b < 14): continue
            M.add('log', g(b), logdrum(ch(b)[0] + iv, .42), .85 if b < END else .6)
    # piano chords: 0, 1.5 (anticipation), 2.75
    pn = []
    for bar in range(DROP, NB, 4):
        for o in (0, 1.5, 2.75):
            b = bar + o
            if cut(b) or b > END + 3: continue
            pn += [(g(b) + j * .008, m + 12, .7 * B, 88 if o == 0 else 76) for j, m in enumerate(ch(b)[1])]
    pn += [(g(14) + j * .006, m + 12, .5 * B, 110) for j, m in enumerate(ch(14)[1])]
    pn += [(g(END) + j * .01, m + 12, 2.2 * B, 104) for j, m in enumerate(ch(END)[1])]
    M.bus['piano'] = sf_part(pn, secs, 0, 0, gain=-2, rev=35)
    pd = [(g(bar), m, 4 * B, 58) for bar in range(DROP, NB, 4) for m in ch(bar)[1][:3]]
    M.bus['pad'] = sf_part(pd, secs, 0, 89, gain=-3, rev=60)
    bl = [(g(14.5), 86, .6, 100), (g(14.5) + .09, 91, .7, 96), (g(END), 82, 1.4, 90)]
    M.bus['bell'] = sf_part(bl, secs, 0, 11, gain=-3, rev=50)
    for b in (DROP, END): M.add('drums', g(b), crash(), .07, .2)
    M.bus['intro'] *= 1.4; M.bus['mar'] *= 2.4; M.bus['clus'] *= 1.4; M.bus['perc'] *= 1.0
    M.bus['drums'] *= .8; M.bus['log'] *= .9; M.bus['piano'] *= 2.6; M.bus['pad'] *= .6; M.bus['bell'] *= 1.2
    sc = M.sidechain(.4)
    for k in ('piano', 'pad', 'log'): M.bus[k] = M.bus[k] * (0.6 + 0.4 * sc)
    fx = [(0.0, 'whoosh', .1, 0, {'d': .3})] + [(g(b), 'pop', .18, .2) for b in (1, 2.5)] + [(g(4), 'marker', .2, -.3), (g(4.5), 'whoosh', .14, 0, {'d': .5}),
          (g(DROP), 'riser', .18, 0, {'d': 1.0}), (g(DROP), 'swoosh' if 'swoosh' in FX else 'whoosh', .2, 0), (g(9), 'whoosh', .14, .3, {'low': True, 'd': .4}),
          (g(12), 'whoosh', .18, 0, {'low': True, 'd': .6}), (g(14) - .03, 'tap', .7, 0), (g(14), 'haptic', .2, 0), (g(14.5), 'send', .36, .3),
          (g(END), 'impact', .33, 0), (g(END) + .45, 'digits', .24, 0)]
    if '--dump' in sys.argv:
        for k, v in M.bus.items(): print(k, round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), 1))
        return
    return mux(video, finish(M, out + '.wav', fx), out)


def brush(d=.18):
    t = T(d); return bpf(rng.standard_normal(len(t)), 1500, 7000) * (np.minimum(1, t / .04) * np.exp(-t * 14)) * .5


def reel63(video='../out/reel63_raw.mp4', out='../out/REEL2-2026-12-25.mp4'):
    """Speech therapists, POV 23:04. BEDROOM POP 92 bpm, D major (Dmaj9 | Bm9 | Gmaj9 | A6sus), one instrument per touch.
    0-2 night: soft felt piano arpeggio (GM 0, low velocity, low-passed) + warm pad (GM 89) + a quiet clock rim per beat.
    TAP 2 on the result = nylon guitar (GM 24) strums enter. LOAD 3 = site appears: brushes + soft kick + upright bass (GM 32).
    swipe 5 = glockenspiel hook (GM 9); swipe 7.5 = soft strings (GM 49). TAP 10 on WhatsApp = claps on 2&4 + snare brush roll;
    chat 11 = guitar run; SEND 13 = glock chord + 'send'; cut 16.5; END 17 = big piano chord + bell, lighter groove under the number."""
    B = 60 / 92; g = lambda b: b * B; END = 17; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (16.5 <= b < 17)
    prog = [(38, [62, 66, 69, 73, 76]), (35, [62, 66, 69, 73]), (31, [62, 66, 71, 74]), (33, [61, 64, 69, 71])]
    ch = lambda b: prog[int(b // 2) % 4]
    # felt piano arpeggio throughout (8ths), brighter after the load
    pn = []
    for i in range(0, NB * 2):
        b = i / 2
        if cut(b) or b > END + 3: continue
        c = ch(b)[1]; m = c[[0, 2, 1, 3, 2, 4 % len(c), 1, 3][i % 8] % len(c)] + 12
        pn.append((g(b), m, .9 * B, 56 if b < 3 else 66))
    pn += [(g(END) + j * .012, m + 12, 2.4 * B, 96) for j, m in enumerate(ch(END)[1])] + [(g(END), 38, 2.4 * B, 90)]
    piano = sf_part(pn, secs, 0, 0, gain=-2, rev=55); k = int(g(3) * SR); piano[:k] = lpf(piano[:k], 1800)
    M.bus['piano'] = piano
    pd = [(g(b), m, 2 * B, 52) for b in range(0, NB, 2) for m in ch(b)[1][:3]]
    M.bus['pad'] = sf_part(pd, secs, 0, 89, gain=-3, rev=60)
    for b in range(0, 3): M.add('perc', g(b), rim(), .06, .3)
    # nylon guitar from 2: strum on 0, 1.5 of every 2 beats (down/up)
    gt = []
    for bar in range(2, NB, 2):
        for o, v in ((0, 84), (1, 70), (1.5, 76)):
            b = bar + o
            if cut(b) or b > END + 3: continue
            gt += [(g(b) + j * .012, m, .9 * B, v) for j, m in enumerate([ch(b)[0] + 12] + ch(b)[1][:4])]
    gt += [(g(10.5) + j * B / 6, m, .3 * B, 92) for j, m in enumerate((69, 71, 73, 74, 76, 78))]
    M.bus['gtr'] = sf_part(gt, secs, 0, 24, gain=-2, rev=35)
    # brushes + soft kick + upright bass from 3
    bs = []
    for i in range(3, NB):
        b = float(i)
        if cut(b): continue
        lite = b >= END
        for q in (0, .5):
            if not cut(b + q): M.add('drums', g(b + q) + (.03 if q else 0), brush(), .14 if q else .1, -.2 if q else .2)
        if i % 2 == 1: M.add('drums', g(b), kick(.35, 46), .42 if lite else .6); M.kicks.append(g(b))
        if i % 2 == 0 and b >= 10 and not (11.5 <= b < 12): M.add('drums', g(b), clap(), .22 if lite else .32, .1)
        if i % 2 == 1: bs.append((g(b) + .01, ch(b)[0], .9 * B, 96))
        else: bs.append((g(b) + .01, ch(b)[0] + 7, .8 * B, 84))
    for k2 in range(8): M.add('drums', g(9 + k2 * .125), brush(.1), .06 + k2 * .025, -.2 + k2 * .05)
    M.bus['bass'] = sf_part(bs, secs, 0, 32, gain=-2, rev=15)
    # glockenspiel hook from 5, strings from 7.5
    hk = [(0, 81), (.5, 78), (1, 76), (1.5, 78), (2.5, 74), (3, 76)]
    gl = [(g(bar + o), m, .4 * B, 92) for bar in range(5, int(END) + 2, 4) for o, m in hk if not cut(bar + o) and bar + o < END + 2]
    gl += [(g(12) + j * .03, m, .8, 100) for j, m in enumerate((74, 78, 81, 86))]
    M.bus['glock'] = sf_part(gl, secs, 0, 9, gain=-3, rev=50)
    sr = [(g(b), m, 2 * B, 70) for b in range(8, int(END) + 3, 2) for m in ch(b)[1][:3] if not cut(b)]
    M.bus['str'] = sf_part(sr, secs, 0, 49, gain=-3, rev=55)
    M.add('drums', g(END), crash(), .06, .2)
    M.bus['piano'] *= 2.9; M.bus['pad'] *= .42; M.bus['gtr'] *= .85; M.bus['drums'] *= 1.0; M.bus['bass'] *= .63
    M.bus['glock'] *= 2.2; M.bus['str'] *= .8; M.bus['perc'] *= 6.0
    sc = M.sidechain(.25)
    for k2 in ('pad', 'str'): M.bus[k2] = M.bus[k2] * (0.7 + 0.3 * sc)
    fx = [(0.0, 'whoosh', .08, 0, {'d': .3}), (g(2) - .03, 'tap', .55, 0), (g(3), 'whoosh', .14, 0, {'d': .4}),
          (g(5), 'scroll', .14, .3), (g(7.5), 'scroll', .14, .3), (g(10) - .03, 'tap', .7, 0), (g(10), 'haptic', .2, 0),
          (g(10.5), 'whoosh', .14, -.3, {'d': .4}), (g(12) - .03, 'tap', .5, -.4), (g(12), 'send', .4, .3),
          (g(END), 'impact', .28, 0), (g(END) + .45, 'digits', .22, 0)]
    if '--dump' in sys.argv:
        for k2, v in M.bus.items(): print(k2, round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), 1))
        return
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('62', 'all'): print(reel62())
    if w in ('63', 'all') and 'reel63' in globals(): print(reel63())
