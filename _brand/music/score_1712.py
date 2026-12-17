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


def reel55(video='../out/reel55_raw.mp4', out='../out/REEL2-2026-12-17.mp4'):
    """Home-inspection engineers & appraisers, satisfying scroll through a site. CITY POP 112 bpm, E major (Emaj9 C#m9 Amaj9 B11).
    0-4: Rhodes + slap bass + shaker (hero, slow push in). Each scroll STOP (beats 4, 8, 11, 15) lands with a small fill + whoosh:
    4 = full drums (kick, snare 2&4, 16th hats) + muted funk guitar; 8 = synth-brass hook (GM 62); 11 = string pad.
    Report ticks (12, 12.5, 13, 13.5) = 4 rising glockenspiel notes. Snare drag into the TAP (18) = brass stab + clap;
    bubble 18.5 = vibes; half-beat cut 21.5, END 22 = Emaj9 hit + crash, lighter groove under the number."""
    B = 60 / 112; g = lambda b: b * B; END = 22; TAP = 18; secs = g(END) + 3.2; M = Mix(secs); NB = int(secs / B) + 1
    prog = [(40, [56, 59, 63, 66]), (37, [56, 59, 63, 64]), (45, [56, 61, 64, 68]), (47, [57, 61, 64, 66])]
    ch = lambda b: prog[int(b // 4) % 4]
    cut = lambda b: (21.5 <= b < 22) or (TAP - .5 <= b < TAP)
    G = Mix(secs)
    rh = []
    for b0 in range(0, NB):
        if cut(b0): continue
        for o in ((0, 1.5) if b0 % 2 == 0 else (1,)):
            b = b0 + o
            if b >= NB or cut(b) or (b0 % 2 == 1 and o == 1): continue
        if b0 % 2 == 0:
            rh += [(g(b0) + j * .015, m, .9 * B, 74) for j, m in enumerate(ch(b0)[1])]
            rh += [(g(b0 + 1.5) + j * .015, m, .4 * B, 66) for j, m in enumerate(ch(b0)[1])]
    G.bus['rh'] = sf_part(rh, secs, 0, 4, gain=-2, rev=35)
    bs = []
    for b0 in range(0, NB):
        for o, iv in ((0, 0), (.75, 12), (1.5, 0) if b0 % 2 else (.5, 7)):
            b = b0 + o
            if cut(b) or b >= NB: continue
            bs.append((g(b), ch(b)[0] + iv, .3 * B, 100 if b < END else 80))
    G.bus['bass'] = sf_part(bs, secs, 0, 36, gain=-1, rev=8)
    for i in range(0, NB * 4):
        b = i / 4
        if cut(b): continue
        if b < 4:
            if i % 2 == 0: G.add('perc', g(b) + (.02 if i % 4 else 0), hat(), .05, .3)
            continue
        G.add('dr', g(b) + (.012 if i % 2 else 0), hat(open_=(i % 8 == 6)), (.06 if i % 2 else .045) * (.7 if b >= END else 1), .3)
        if i % 4 == 0:
            bb = int(b)
            if bb % 2 == 0: G.add('dr', g(b), kick(.4, 52), .9 if b < END else .6); M.kicks.append(g(b))
            else: G.add('dr', g(b), snare(), .45 if b < END else .3, .05); G.add('dr', g(b), clap(), .15)
        if i % 8 == 5 and b >= 4: G.add('dr', g(b), kick(.35, 52), .5); M.kicks.append(g(b))
    # fills into each stop
    for st in (4, 8, 11, 15):
        for k in range(4): G.add('dr', g(st - .5 + k * .125), snare(), .1 + k * .05, -.2 + k * .1)
        G.add('dr', g(st), crash(), .06, .2 if st % 2 else -.2)
    gt = []
    for i in range(16, NB * 4):
        b = i / 4
        if cut(b) or b >= END + 2: continue
        if i % 4 in (1, 3): gt.append((g(b), ch(b)[1][2] + 12 * (i % 8 == 3), .12, 84))
    G.bus['gtr'] = sf_part(gt, secs, 0, 28, gain=-2, rev=20)
    hook = [(8, 71), (8.5, 73), (9, 75), (9.75, 78), (10.5, 75), (15, 76), (15.5, 75), (16, 73), (16.5, 71), (17, 73)]
    br = [(g(b), m, .45 * B, 100) for b, m in hook] + [(g(TAP), m, .5 * B, 115) for m in (64, 68, 71, 75)] + [(g(END), m, 2.2 * B, 105) for m in (52, 64, 68, 71, 75, 78)]
    G.bus['brass'] = sf_part(br, secs, 0, 62, gain=-2, rev=40)
    G.bus['str'] = sf_part([(g(b0), m, 4 * B, 58) for b0 in range(11, int(END), 4) for m in ch(b0)[1]], secs, 0, 48, gain=-2, rev=60)
    gl = [(g(b), m, .6, 100) for b, m in ((12, 76), (12.5, 80), (13, 83), (13.5, 88))] + [(g(18.5), 83, .8, 96), (g(18.5) + .09, 88, .9, 94)]
    G.bus['glk'] = sf_part(gl, secs, 0, 9, gain=-2, rev=50)
    for k in range(6): G.add('dr', g(16.5 + k * .2), snare(), .08 + k * .04, -.2 + k * .06)
    G.add('dr', g(TAP), clap(), .45); G.add('dr', g(END), crash(), .08, -.2)
    for k, f in (('rh', 1.0), ('bass', 2.8), ('perc', 1.5), ('dr', .85), ('gtr', 2.4), ('brass', 3.6), ('str', 1.0), ('glk', 1.4)):
        G.bus[k] = G.bus[k] * f
    dump(G, g(9), g(14))
    sc = M.sidechain(.3)
    for k in ('rh', 'str', 'gtr'): G.bus[k] = G.bus[k] * (0.7 + 0.3 * sc)
    for k, v in G.bus.items(): M.bus[k] = v
    fx = [(0.0, 'whoosh', .1, 0, {'d': .3})] + [(g(st) - .3, 'whoosh', .12, (-.3 if st % 2 else .3), {'d': .35}) for st in (4, 8, 11, 15)] + \
         [(g(TAP) - .03, 'tap', .6, 0), (g(TAP), 'haptic', .18, 0), (g(18.5), 'send', .26, .3), (g(END), 'impact', .24, 0), (g(END) + .45, 'digits', .2, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('54', 'all'): print(reel54())
    if w in ('55', 'all') and 'reel55' in globals(): print(reel55())
