"""Scores for the 12.12 reels (music3). python3 score_1212.py [46|47|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def gated_snare():
    """80s gated-reverb snare: body + noise tail held ~170 ms then chopped."""
    d = .26; t = T(d); s = np.zeros(len(t)); b = snare(); s[:len(b)] += b[:len(t)]
    tail = bpf(rng.standard_normal(len(t)), 900, 7000) * .55
    gate = np.where(t < .17, 1.0, np.exp(-(t - .17) * 90)) * np.minimum(1, t / .004)
    return st(s + tail * gate, .009)


def reel46(video='../out/reel46_raw.mp4', out='../out/REEL-2026-12-12.mp4'):
    """Realtors old->new. 100 bpm. OLD (beats 0-5.5): dusty LO-FI in A minor - muffled mono Rhodes (Am9 | Fmaj7), lazy boom-bap,
    vinyl; a soft 'pinch' wobble at 0-0.85 s; each ring (1.5 / 2.75 / 4) = low Rhodes clunk. TAPE-STOP 5.5->6.
    DROP on 6 (2nd phone slides in, split) = SYNTHWAVE (Am | F | C | G): four-on-floor, gated-reverb snare on 2&4, 16th octave-bounce
    saw bass, supersaw pad, arpeggiated plucks; dolly 8-9.25 = synth-brass lead hook enters; snare roll 9-10, TAP 10 = stab,
    bubble 10.5 = bright bell; half-beat cut 14.5, END card on 15 = big pad chord + crash, then lighter groove under the number."""
    B = 60 / 100; g = lambda b: b * B; END = 15; DROP = 6; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (14.5 <= b < 15)
    # ---------- OLD: lo-fi ----------
    lo = Mix(secs)
    rh = []
    for b, ch in ((0, [45, 52, 55, 59, 60, 64]), (2, [41, 48, 52, 55, 57, 64]), (4, [45, 52, 55, 59, 60, 64])):
        rh += [(g(b) + j * .025, m, 1.9 * B, 72) for j, m in enumerate(ch)]
    rh += [(g(b), m, .5 * B, 84) for b in (1.5, 2.75, 4) for m in (33, 40)]
    lo.bus['rh'] = sf_part(rh, secs, 0, 4, gain=-3, rev=25) * .85
    for b in (0, 1.75, 2.5, 4, 5.25): lo.add('dr', g(b), kick(.4, 48), .8)
    for b in (1, 3, 5): lo.add('dr', g(b), snare(), .38)
    for i in range(0, 22): lo.add('dr', g(i * .5) + (.035 if i % 2 else 0), hat(), .05)
    y = sum(lo.bus.values()); y = lpf(y, 1200, 2); y = np.repeat(y.mean(1, keepdims=True), 2, 1)
    tt = np.arange(len(y)) / SR
    y = y * (1 + .005 * np.sin(2 * np.pi * .55 * tt))[:, None]
    y = y * (1 - .25 * np.exp(-((tt - .45) / .2) ** 2))[:, None]  # pinch-zoom 'squeeze'
    y[int(g(DROP) * SR):] = 0; y = tape_stop(y, g(5.5), g(DROP))
    nd = int(g(DROP) * SR)
    M.bus['lofi'] = y * .95 + vinyl(secs) * np.r_[np.ones(nd), np.zeros(M.N - nd)][:, None]
    # ---------- NEW: synthwave ----------
    prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]
    ch = lambda b: prog[int((b - DROP) // 2) % 4]
    for i in range(DROP, NB):
        b = float(i)
        if cut(b): continue
        lite = b >= END
        M.add('drums', g(b), kick(.4, 52), .62 if lite else .9); M.kicks.append(g(b))
        if i % 2 == 1 and not (9 <= b < 10): M.add('drums', g(b), gated_snare(), .3 if lite else .48)
    for i in range(DROP * 4, NB * 4):
        b = i / 4
        if cut(b) or (b >= END and i % 2): continue
        M.add('drums', g(b), hat(), .07 if i % 2 else .045, .35)
    for k in range(8): M.add('drums', g(9 + k * .125), snare(), .1 + k * .04, -.2 + k * .05)
    # bass: 16th octave bounce
    for i in range(DROP * 4, NB * 4):
        b = i / 4
        if cut(b) or (10 <= b < 10.5): continue
        r = ch(b)[0] + (12 if i % 2 else 0); d = .23 * B
        x = lpf(saw(mtof(r), d), 900 if b < END else 600) * np.exp(-T(d) * 7) * .55 + np.sin(2 * np.pi * mtof(ch(b)[0]) * T(d)) * .35 * np.exp(-T(d) * 4)
        M.add('bass', g(b), x, .8 if b < END else .55)
    # supersaw pad per chord
    for b in range(DROP, NB, 2):
        if b >= END + 2: break
        d = (2 if b + 2 <= 14.5 else 14.5 - b) * B if b < END else 3.2 * B
        if d <= 0: continue
        M.add('pad', g(b), supersaw([m + 12 for m in ch(b)[1]], d, 2600 if b < END else 1800), .32 if b < END else .4)
    if True:
        M.add('pad', g(END), supersaw([69, 72, 76, 81], 3.2 * B, 2200), .42)
    # arpeggio plucks (8ths) after the drop
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b) or b >= END + 1: continue
        notes = ch(b)[1]; m = notes[i % 3] + 24
        M.add('arp', g(b), pluck(m, .35), .2, (-.45, .45)[i % 2])
    # synth-brass lead hook (GM 62) from the dolly
    hook = [(0, 76, .5), (.5, 74, .5), (1, 72, .5), (1.5, 74, 1.5), (3, 72, .5), (3.5, 71, .5), (4, 69, 1.5)]
    ld = [(g(8 + o), m, d * B, 92) for o, m, d in hook if not (9.75 <= 8 + o < 10.25)]
    ld += [(g(11 + o), m, d * B, 88) for o, m, d in hook if 11 + o < 14.5]
    M.bus['lead'] = sf_part(ld, secs, 0, 62, gain=-3, rev=55) * .5
    # bell on the bubble + celesta glints on the end card
    bl = [(g(10.5), 81, .6, 100), (g(10.5) + .09, 84, .6, 96), (g(10.5) + .18, 88, .9, 96), (g(END), 81, 1.2, 90), (g(END), 88, 1.2, 84)]
    M.bus['bell'] = sf_part(bl, secs, 0, 14, gain=-3, rev=50) * .5
    for b in (DROP, END): M.add('drums', g(b), crash(), .07, .2)
    M.bus['pad'] *= 4.0; M.bus['arp'] *= 4.5; M.bus['lead'] *= 1.8; M.bus['bell'] *= 1.6; M.bus['drums'] *= .8
    sc = M.sidechain(.5)
    for k in ('bass', 'pad', 'arp'): M.bus[k] = M.bus[k] * (0.5 + 0.5 * sc)
    fx = [(0.0, 'whoosh', .12, 0, {'d': .3}), (g(1.5), 'marker', .16, .3), (g(2.75), 'marker', .16, -.4), (g(4), 'marker', .16, .3),
          (g(DROP), 'whoosh', .3, -.5, {'up': True, 'd': .45}), (g(DROP), 'riser', .2, 0, {'d': .9}),
          (g(8), 'whoosh', .2, 0, {'low': True, 'd': .6}), (g(10) - .03, 'tap', .7, 0), (g(10), 'haptic', .2, 0), (g(10.5), 'send', .38, .3),
          (g(END), 'impact', .35, 0), (g(END) + .45, 'digits', .26, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def reel47(video='../out/reel47_raw.mp4', out='../out/REEL2-2026-12-12.mp4'):
    """Psychologists A/B. BOSSA NOVA 96 bpm, D major (Dmaj7 | Bm7 | Em7 | A7). Beats 0-6: intimate: nylon-guitar comping (GM 24)
    + rim clave + soft shaker, no bass. A lights on 2 = vibraphone (GM 11) rising motif; B lights on 4 = flute (GM 73) falling answer.
    Half-beat breath 5.5. DROP on 6 (both phones + 'A או B'): full bossa: soft kick (1, 2&), upright bass (GM 32) root-fifth,
    brush hats, guitar, vibes+flute play the question together; synced scroll 8-9.4; TAP on 10 = guitar stop chord + tap;
    bubble 10.5 = vibes bell; half-beat cut 14.5; END 15 = ringing Dmaj9 + soft cymbal, lighter groove under the number."""
    B = 60 / 96; g = lambda b: b * B; END = 15; DROP = 6; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (14.5 <= b < 15) or (5.5 <= b < 6) or (9.75 <= b < 10)
    prog = [(38, [54, 57, 61, 64]), (35, [50, 54, 57, 62]), (40, [50, 55, 59, 62]), (33, [49, 55, 57, 61])]
    ch = lambda b: prog[int(b // 2) % 4]
    # guitar comping: bossa pattern (offsets within 2 beats)
    pat = [0, .75, 1.5]
    gt = []
    for bar in range(0, NB, 2):
        for o in pat:
            b = bar + o
            if cut(b) or b > END + 2.5: continue
            if END < b < END + 1: continue
            d = (1.0 if b == END else .55) * B
            for j, m in enumerate(ch(b)[1]): gt.append((g(b) + j * .012, m, d, 78 if b < DROP else 86))
    M.bus['gtr'] = sf_part(gt, secs, 0, 24, gain=-2, rev=35) * 1.0
    # rim clave (3-2 bossa) and shaker throughout
    clave = [0, .75, 1.5, 2.5, 3]
    for bar in range(0, NB, 4):
        for o in clave:
            b = bar + o
            if not cut(b): M.add('perc', g(b), rim(), .16, .3)
    for i in range(NB * 4):
        b = i / 4
        if cut(b): continue
        M.add('perc', g(b) + (.012 if i % 2 else 0), hat(), (.03 if i % 2 else .045) * (1.4 if b >= DROP else 1), -.3)
    # after the drop: soft kick, upright bass, brush
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b): continue
        lite = b >= END
        if b % 2 in (0, 1.5): M.add('drums', g(b), kick(.35, 56), .45 if lite else .62); M.kicks.append(g(b))
    bs = []
    for bar in range(DROP, NB, 2):
        r = ch(bar)[0]
        for o, m in ((0, r), (1, r + 7), (1.5, r + 7)):
            b = bar + o
            if not cut(b): bs.append((g(b), m, .9 * B, 100 if b < END else 80))
    M.bus['bass'] = sf_part(bs, secs, 0, 32, gain=-1, rev=15) * 1.0
    for k in range(6): M.add('drums', g(9 + k * .125), snare(), .04 + k * .015, .2)
    # A motif (vibes, rising) / B answer (flute, falling)
    vib = [(g(2) + k * .5 * B, m, .7 * B, 96) for k, m in enumerate([69, 73, 76, 78])]
    vib += [(g(DROP) + k * .5 * B, m, .6 * B, 90) for k, m in enumerate([69, 73, 76, 78])]
    vib += [(g(10.5), 81, 1.0, 100), (g(10.5) + .1, 85, 1.0, 96), (g(END), 78, 1.6, 90), (g(END), 81, 1.6, 86), (g(END), 85, 1.6, 86)]
    vib += [(g(12 + k * .5), m, .45 * B, 80) for k, m in enumerate([78, 76, 73, 76, 78, 81])]
    M.bus['vib'] = sf_part(vib, secs, 0, 11, gain=-2, rev=45)
    fl = [(g(4) + k * .5 * B, m, .8 * B, 92) for k, m in enumerate([81, 78, 76, 73])]
    fl += [(g(DROP + 2) + k * .5 * B, m, .7 * B, 88) for k, m in enumerate([81, 78, 76, 73])]
    M.bus['flute'] = sf_part(fl, secs, 0, 73, gain=-2, rev=50)
    M.add('drums', g(END), crash(), .04, .2)
    M.bus['gtr'] *= .9; M.bus['perc'] *= 3.0; M.bus['drums'] *= .6; M.bus['vib'] *= .7; M.bus['flute'] *= .55; M.bus['bass'] *= .9
    sc = M.sidechain(.2)
    M.bus['bass'] = M.bus['bass'] * (0.8 + 0.2 * sc)
    fx = [(0.0, 'whoosh', .1, 0, {'d': .3}), (g(2), 'pop', .14, -.4), (g(4), 'pop', .14, .4), (g(DROP), 'whoosh', .16, 0, {'up': True, 'd': .4}),
          (g(8), 'scroll', .1, 0), (g(10) - .03, 'tap', .6, -.3), (g(10), 'haptic', .18, -.3), (g(10.5), 'send', .32, .2),
          (g(END), 'impact', .22, 0), (g(END) + .45, 'digits', .2, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('46', 'all'): print(reel46())
    if w in ('47', 'all'): print(reel47())
