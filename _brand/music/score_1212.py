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


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('46', 'all'): print(reel46())
    if w in ('47', 'all'): print(reel47())
