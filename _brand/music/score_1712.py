"""Scores for the 17.12 reels (music3). python3 score_1712.py [54|55|all]"""
import sys, os, numpy as np
sys.path.insert(0, '.')
from music3 import *


def dump(G, a, b):
    if os.environ.get('DUMP'):
        for k, v in G.bus.items():
            print(k, round(20 * np.log10(np.sqrt((v[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9), 1))


def reel54(video='../out/reel54_raw.mp4', out='../out/REEL-2026-12-17.mp4'):
    """Insurance agents x year-end 1,000. BUILD: the site arrives as 4 floating layers -> REGGAETON-POP 96 bpm, B minor (Bm G D A).
    0: warm pad + guiro scrape only (empty phone). Each layer adds ONE instrument on its beat: L1 (b1) kick 4-on-floor,
    L2 (b2) dembow rim/snare (.75/1.5), L3 (b3) marimba riff, L4 (b4) sub 808 bass. b5-6.5 snare roll + riser, half-beat stop,
    DROP on 7 = the stack collapses: full dembow, 808 glides, nylon-guitar plucks, pan-flute hook; tap 13 = marimba stab + clap,
    bubble 13.5 = bell; half-beat cut 15.5, END 16 = crash + big chord, lighter groove under the number."""
    B = 60 / 96; g = lambda b: b * B; END = 16; DROP = 7; TAP = 13; secs = g(END) + 3.2; M = Mix(secs); NB = int(secs / B) + 1
    prog = [(47, [59, 62, 66]), (43, [59, 62, 67]), (50, [57, 62, 66]), (45, [57, 61, 64])]  # Bm G D A
    ch = lambda b: prog[int(b // 2) % 4]
    cut = lambda b: (6.5 <= b < 7) or (15.5 <= b < 16)
    G = Mix(secs)
    # pad from frame 0 (strings GM 48), thin after the drop
    pad = []
    for b0 in range(0, NB, 2):
        pad += [(g(b0), m, 2 * B, 60 if b0 < DROP else 45) for m in ch(b0)[1]]
    G.bus['pad'] = sf_part(pad, secs, 0, 89, gain=-2, rev=60)
    # guiro (scrape) = filtered noise bursts on 8ths from frame 0
    for i in range(0, NB * 2):
        b = i / 2
        if cut(b): continue
        d = .12; t = T(d); y = bpf(rng.standard_normal(len(t)), 2500, 7000) * (1 + .8 * np.sin(2 * np.pi * 60 * t)) * np.minimum(1, t / .03) * np.exp(-t * 18)
        G.add('perc', g(b), y * .5, .35 if i % 2 else .2, .4)
    # kick: from layer 1
    for i in range(1, NB):
        if cut(i): continue
        if 4.5 <= i < DROP: continue
        G.add('dr', g(i), kick(.4, 50), .9 if i < END else .6); M.kicks.append(g(i))
    # dembow snare/rim: from layer 2
    for bar in range(2, NB, 2):
        for o in (.75, 1.5):
            b = bar + o
            if cut(b) or b >= NB or (4.5 <= b < DROP): continue
            if b < DROP: G.add('dr', g(b), rim(), .5, -.1)
            else: G.add('dr', g(b), snare(), .45 if b < END else .3, .05); G.add('dr', g(b), clap(), .18 if b < END else .1)
    # marimba riff: from layer 3
    rf = [0, 7, 12, 7, 10, 7, 12, 14]
    mar = []
    for i in range(3 * 2, NB * 2):
        b = i / 2
        if cut(b) or (4.5 <= b < DROP) or b >= END + 2: continue
        r = ch(b)[0] + 24 + (rf[i % 8] if b >= DROP else rf[i % 4] % 12)
        mar.append((g(b), r, .3 * B, 92))
    mar += [(g(TAP), m + 12, .6, 110) for m in ch(TAP)[1]]
    G.bus['mar'] = sf_part(mar, secs, 0, 12, gain=-2, rev=30)
    # 808 bass: from layer 4, glides after the drop
    for b0 in range(4, NB, 1):
        if cut(b0) or (5 <= b0 < DROP): continue
        root = ch(b0)[0] - 12
        G.add('bass', g(b0), b808(root, .8 * B, glide_from=(root + 5 if b0 % 4 == DROP % 4 and b0 >= DROP else None)), .75 if b0 < END else .5)
    # after the drop: nylon guitar plucks (GM 24) + pan-flute hook (GM 75)
    gt = []
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b) or (TAP - .5 <= b < TAP): continue
        if i % 2 == 1: gt += [(g(b) + j * .012, m, .35 * B, 80) for j, m in enumerate(ch(b)[1])]
    G.bus['gtr'] = sf_part(gt, secs, 0, 24, gain=-2, rev=25)
    hook = [(7, 74), (7.5, 73), (8, 71), (9, 69), (9.5, 71), (10, 74), (10.75, 76), (11, 74), (11.5, 71)]
    G.bus['flute'] = sf_part([(g(b), m, .45 * B, 96) for b, m in hook], secs, 0, 75, gain=-2, rev=45)
    # snare roll into the drop + crash; bell on the bubble; end chord
    for k in range(8): G.add('dr', g(5 + k * .18), snare(), .08 + k * .035, -.2 + k * .05)
    G.add('dr', g(DROP), crash(), .1, .2); G.add('dr', g(END), crash(), .08, -.2); G.add('dr', g(TAP), clap(), .45)
    G.bus['bell'] = sf_part([(g(13.5), 83, .8, 100), (g(13.5) + .1, 86, .9, 96), (g(END), 71, 2.0, 90), (g(END), 74, 2.0, 90), (g(END), 78, 2.0, 90)], secs, 0, 14, gain=-2, rev=55)
    for k, f in (('pad', 1.6), ('perc', 1.6), ('dr', .85), ('mar', 2.6), ('bass', .55), ('gtr', 2.6), ('flute', 1.2), ('bell', 1.4)):
        G.bus[k] = G.bus[k] * f
    dump(G, g(8), g(12))
    sc = M.sidechain(.35)
    for k in ('pad', 'gtr'): G.bus[k] = G.bus[k] * (0.65 + 0.35 * sc)
    for k, v in G.bus.items(): M.bus[k] = v
    fx = [(0.0, 'whoosh', .1, 0, {'d': .3}), (g(1), 'pop', .1, -.3), (g(2), 'pop', .1, -.3), (g(3), 'pop', .1, -.3), (g(4), 'pop', .1, -.3),
          (g(DROP), 'riser', .14, 0, {'d': 1.0}), (g(DROP), 'whoosh', .2, 0, {'up': True, 'd': .4}), (g(10), 'scroll', .06, 0),
          (g(TAP) - .03, 'tap', .6, 0), (g(TAP), 'haptic', .18, 0), (g(13.5), 'send', .26, .3), (g(END), 'impact', .24, 0), (g(END) + .45, 'digits', .2, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('54', 'all'): print(reel54())
    if w in ('55', 'all') and 'reel55' in globals(): print(reel55())
