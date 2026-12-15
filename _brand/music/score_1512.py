"""Scores for the 15.12 reels (music3). python3 score_1512.py [50|51|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def sweep_lpf(x, t0, t1, f0, f1):
    """time-varying low-pass: before t0 at f0, glides to f1 at t1, open after t1."""
    y = x.copy(); blk = 1024
    for i in range(0, min(int(t1 * SR), len(x)), blk):
        t = i / SR; k = 0 if t < t0 else (t - t0) / (t1 - t0)
        fc = f0 * (f1 / f0) ** min(1, k)
        lo = max(0, i - 4096); seg = lpf(x[lo:i + blk], fc, 2)
        y[i:i + blk] = seg[-len(x[i:i + blk]):]
    return y


def reel50(video='../out/reel50_raw.mp4', out='../out/REEL-2026-12-15.mp4'):
    """Interior designers, before/after SLIDER. FRENCH HOUSE 120 bpm, G major (Gmaj9 | Em9 | Cmaj9 | D6sus).
    Story = 'same studio, same content, only the site was renovated' -> SAME SONG, renovated sound:
    OLD (beats 0-7): the whole disco-house loop plays dusty: low-pass 650 Hz, mono, tape wow, vinyl; each numbered ring (2/4/6) = a low muted piano 'clunk'.
    TAPE-STOP 7->8 (the handle appears). DROP on 8 = the finger starts dragging: the filter OPENS with the slider (1.2k -> 16k over beats 8-10),
    crash + upward whoosh. Scroll 1 (beat 11) adds disco strings; scroll 2 (beat 14) adds muted 16th funk guitar.
    Push 16-18 = snare roll + riser; half-beat cut 17.5; TAP on 18 = brass/strings stab + clap; bubble 18.5 = vibes chime.
    Half-beat cut 21.5, END card on 22 = big Gmaj9 + crash, then a lighter groove under the number."""
    B = 60 / 120; g = lambda b: b * B; END = 22; DROP = 8; TAP = 18; secs = g(END) + 3.2; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (21.5 <= b < 22) or (17.5 <= b < 18)
    prog = [(43, [59, 62, 66, 69]), (40, [55, 59, 62, 66]), (36, [55, 59, 62, 64]), (38, [57, 59, 62, 66])]
    ch = lambda b: prog[int(b // 4) % 4]
    G = Mix(secs)  # the groove (processed as one song)
    # four-on-floor kick, clap 2&4, offbeat open hats, 16th closed hats
    for i in range(0, NB):
        b = float(i)
        if cut(b): continue
        lite = b >= END
        G.add('dr', g(b), kick(.45, 50), .62 if lite else .92); M.kicks.append(g(b))
        if i % 2 == 1 and not (16 <= b < 18): G.add('dr', g(b), clap(), .26 if lite else .4, .05)
        if not cut(b + .5): G.add('dr', g(b + .5), hat(open_=True), .09 if lite else .13, -.25)
    for i in range(0, NB * 4):
        b = i / 4
        if cut(b) or i % 4 == 2: continue
        G.add('dr', g(b) + (.012 if i % 2 else 0), hat(), .05 if i % 2 else .035, .3)
    # disco octave bass (8ths) - synth saw + sine body
    for i in range(0, NB * 2):
        b = i / 2
        if cut(b) or (TAP - .5 <= b < TAP): continue
        r = ch(b)[0] + (12 if i % 2 else 0); d = .42 * B
        x = lpf(saw(mtof(r), d), 1100 if b < END else 700) * np.exp(-T(d) * 6) * .5 + np.sin(2 * np.pi * mtof(r) * T(d)) * np.exp(-T(d) * 5) * .45
        G.add('bass', g(b), x, .85 if b < END else .6)
    # chopped piano chord stabs: offbeat 8ths + a 'push' on the 'and' of 4 (French-house chop)
    pn = []
    for i in range(0, NB):
        for o in (.5,) + ((.75,) if i % 4 == 3 else ()):
            b = i + o
            if cut(b) or b >= END + 2.5: continue
            for j, m in enumerate(ch(b)[1]): pn.append((g(b) + j * .006, m + 12 if b >= DROP else m, .26 * B, 88 if b < END else 72))
    for j, m in enumerate([55, 59, 62, 66, 69, 74]): pn.append((g(END) + j * .012, m, 2.6 * B, 100))
    G.bus['piano'] = sf_part(pn, secs, 0, 1, gain=-2, rev=30)
    # disco strings from scroll 1 (beat 11): sustained chords + octave run into the tap
    stn = []
    for b0 in range(11, END, 2):
        if b0 >= 17.5: break
        d = min(2, 17.5 - b0) * B
        stn += [(g(b0), m + 12, d, 80) for m in ch(b0)[1][:3]]
    for k, m in enumerate([74, 76, 78, 79, 81, 83, 86, 88]): stn.append((g(16 + k * .19), m, .2 * B, 70 + k * 3))
    stn += [(g(TAP), m, .4 * B, 104) for m in (67, 71, 74, 78)] + [(g(END), m, 2.6 * B, 92) for m in (67, 71, 74, 79)]
    G.bus['str'] = sf_part(stn, secs, 0, 48, gain=-2, rev=50)
    # muted funk guitar 16ths from scroll 2 (beat 14)
    gt = []
    for i in range(14 * 4, int((END + 2) * 4)):
        b = i / 4
        if cut(b) or (16 <= b < TAP): continue
        if i % 4 in (1, 3) or i % 8 == 6:
            m = ch(b)[1][1 + (i % 2)] + 12
            gt.append((g(b) + (.01 if i % 2 else 0), m, .12 * B, 90 if i % 4 == 2 else 78))
    G.bus['gtr'] = sf_part(gt, secs, 0, 28, gain=-2, rev=20)
    # brass stab on the tap
    G.bus['brass'] = sf_part([(g(TAP), m, .45 * B, 108) for m in (62, 67, 71, 74)] + [(g(END), m, 1.6 * B, 96) for m in (62, 67, 71)], secs, 0, 61, gain=-2, rev=40)
    # snare roll + clap on tap
    for k in range(8): G.add('dr', g(16 + k * .19), snare(), .08 + k * .035, -.2 + k * .05)
    G.add('dr', g(TAP), clap(), .45); G.add('dr', g(TAP), crash(), .05, .2)
    for b in (DROP, END): G.add('dr', g(b), crash(), .06, -.2)
    G.bus['vib'] = sf_part([(g(18.5), 79, .8, 100), (g(18.5) + .09, 83, .8, 96), (g(18.5) + .18, 86, 1.1, 96)], secs, 0, 11, gain=-2, rev=50) * 1.2
    # levels
    G.bus['piano'] *= 3.0; G.bus['str'] *= 1.8; G.bus['gtr'] *= 5.5; G.bus['brass'] *= 4.5; G.bus['bass'] *= 2.6; G.bus['dr'] *= .8
    sc = M.sidechain(.45)
    for k in ('bass', 'piano', 'str'): G.bus[k] = G.bus[k] * (0.55 + 0.45 * sc)
    import os
    if os.environ.get('DUMP'):
        for k, v in G.bus.items(): print(k, round(20 * np.log10(np.sqrt((v[int(g(10) * SR):int(g(20) * SR)] ** 2).mean()) + 1e-9), 1))
    y = sum(G.bus.values())
    # OLD treatment before the drop: mono, dusty, wow; the 'clunks' on the rings
    nd = int(g(DROP) * SR)
    old = y[:nd].copy(); old = np.repeat(old.mean(1, keepdims=True), 2, 1)
    tt = np.arange(len(old)) / SR; old = old * (1 + .006 * np.sin(2 * np.pi * .6 * tt))[:, None]
    new = y.copy(); new[:nd] = old
    new = sweep_lpf(new, g(DROP), g(10), 650, 16000)
    new[:nd] = lpf(new[:nd], 900, 2) * .75
    new = tape_stop(new, g(7), g(DROP) - .01)
    M.bus['song'] = new
    nv = int(g(DROP) * SR); M.bus['vin'] = vinyl(secs) * np.r_[np.ones(nv), np.zeros(M.N - nv)][:, None] * 1.4
    cl = [(g(b), m, .5 * B, 96) for b in (2, 4, 6) for m in (31, 38, 43)]
    M.bus['clunk'] = lpf(sf_part(cl, secs, 0, 0, gain=-3, rev=20), 1400) * .5
    fx = [(0.0, 'whoosh', .1, 0, {'d': .3}), (g(2), 'marker', .14, .35), (g(4), 'marker', .14, -.35), (g(6), 'marker', .14, .35),
          (g(DROP), 'whoosh', .26, -.4, {'up': True, 'd': .5}), (g(11), 'scroll', .07, -.3), (g(14), 'scroll', .07, .3),
          (g(TAP), 'riser', .16, 0, {'d': .9}), (g(TAP) - .03, 'tap', .6, 0), (g(TAP), 'haptic', .18, 0), (g(18.5), 'send', .3, .3),
          (g(END), 'impact', .28, 0), (g(END) + .45, 'digits', .22, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def stomp():
    """stomp: low thud on a wooden floor (body + boxy click)"""
    d = .35; t = T(d); y = np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 30)) / SR) * np.exp(-t * 9)
    y += bpf(rng.standard_normal(len(t)), 150, 1200) * np.exp(-t * 35) * .6
    return np.tanh(y * 1.8) * .9


def reel51(video='../out/reel51_raw.mp4', out='../out/REEL2-2026-12-15.mp4'):
    """Pilates/yoga reservists RECEIPT. INDIE-FOLK STOMP & CLAP 92 bpm, A major (A | F#m | D | E, 2 beats each).
    Frame 0: steel-string guitar strums alone. Each receipt line (beats 2-7) prints with a soft printer tick and ADDS one instrument:
    stomps, hand claps, upright bass, glockenspiel hook, tambourine, piano. Totals (8-10): band thins to guitar + stomps, strike = scratch,
    half-beat stop 10.5, DROP on 11 ('2,600'): full band + choir 'aah' + crash. Free sketch (12) = glock sparkle; STAMP 13 = big stomp + low piano.
    Half-beat cut 15.5, END on 16 = ringing A chord, lighter groove under the number."""
    B = 60 / 92; g = lambda b: b * B; END = 16; DROP = 11; STAMP = 13; secs = g(END) + 3.2; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (15.5 <= b < 16) or (10.5 <= b < 11)
    thin = lambda b: 8 <= b < 11
    prog = [(45, [57, 61, 64, 69]), (42, [54, 57, 61, 66]), (38, [57, 62, 66, 69]), (40, [56, 59, 64, 68])]
    ch = lambda b: prog[int(b // 2) % 4]
    # guitar strums from frame 0: D DU UDU pattern in 8ths/16ths
    gt = []
    for i in range(0, NB * 4):
        b = i / 4
        if cut(b) or b >= END + 3: continue
        pos = i % 8
        if pos in (0, 2, 3, 5, 6, 7) or (pos == 4):
            down = pos in (0, 2, 4, 6); v = (96 if pos == 0 else 80 if down else 66) - (14 if b >= END else 0)
            notes = ch(b)[1] if down else ch(b)[1][1:]
            for j, m in enumerate(notes if down else notes[::-1]): gt.append((g(b) + j * .009, m - 12 + 12, .4 * B, v))
    M.bus['gtr'] = sf_part(gt, secs, 0, 25, gain=-2, rev=25)
    # stomps from item 1 (beat 2): on every beat (1-2-3-4 stomp feel), claps from item 2 (beat 3) on 2&4
    for i in range(2, NB):
        b = float(i)
        if cut(b): continue
        M.add('dr', g(b), stomp(), .5 if b >= END else .8); M.kicks.append(g(b))
        if i >= 3 and i % 2 == 1 and not thin(b): M.add('dr', g(b), clap(), .3 if b >= END else .42, .1)
    # tambourine from item 5 (beat 6): 8ths with accent on offbeats
    for i in range(6 * 2, NB * 2):
        b = i / 2
        if cut(b) or thin(b): continue
        M.add('dr', g(b), hat(open_=bool(i % 2)), .06 if i % 2 else .04, -.35)
    # upright bass from item 3 (beat 4)
    bs = []
    for i in range(4, NB):
        b = float(i)
        if cut(b) or (thin(b) and i % 2): continue
        r = ch(b)[0]; m = r if i % 2 == 0 else r + 7
        bs.append((g(b), m, .8 * B, 100 if b < END else 80))
    M.bus['bass'] = sf_part(bs, secs, 0, 32, gain=-1, rev=10)
    # glockenspiel hook from item 4 (beat 5), sparkle on the free line, end
    hook = [(0, 76), (.5, 78), (1, 81), (1.5, 78), (2, 76), (2.5, 73), (3, 74), (3.5, 76)]
    gl = []
    for start in (5, 11, 13):
        for o, m in hook:
            b = start + o
            if cut(b) or thin(b) or b >= 15.5: continue
            gl.append((g(b), m, .5 * B, 92))
    gl += [(g(12) + k * .06, m, .5, 90) for k, m in enumerate((81, 85, 88, 93))]
    gl += [(g(END), 81, 1.4, 90), (g(END) + .08, 85, 1.4, 86)]
    M.bus['glk'] = sf_part(gl, secs, 0, 9, gain=-2, rev=40)
    # piano offbeat chords from item 6 (beat 7)
    pn = []
    for i in range(7, NB):
        b = i + .5
        if cut(b) or thin(b) or b >= END + 2: continue
        pn += [(g(b), m, .3 * B, 78) for m in ch(b)[1]]
    pn += [(g(STAMP), m, 1.4 * B, 108) for m in (33, 45, 52)] + [(g(END), m, 2.5 * B, 96) for m in (57, 61, 64, 69, 73)]
    M.bus['pno'] = sf_part(pn, secs, 0, 0, gain=-2, rev=35)
    # choir aah from the drop
    chs = []
    for b0 in range(DROP, END, 2):
        d = min(2, 15.5 - b0) * B
        if d > 0: chs += [(g(b0), m, d, 84) for m in ch(b0)[1][:3]]
    chs += [(g(END), m, 2.6 * B, 80) for m in (57, 61, 64)]
    M.bus['choir'] = sf_part(chs, secs, 0, 52, gain=-2, rev=60)
    M.add('dr', g(DROP), crash(), .06, .2); M.add('dr', g(END), crash(), .05, -.2)
    M.add('dr', g(STAMP), stomp(), 1.0); M.add('dr', g(STAMP) + .01, kick(.5, 45), .6)
    import os
    for k, f in (('gtr', 2.0), ('bass', .9), ('glk', 2.8), ('pno', 1.0), ('choir', 1.3), ('dr', .8)): M.bus[k] = M.bus[k] * f
    if os.environ.get('DUMP'):
        for k, v in M.bus.items(): print(k, round(20 * np.log10(np.sqrt((v[int(g(11) * SR):int(g(15) * SR)] ** 2).mean()) + 1e-9), 1))
    sc = M.sidechain(.25)
    for k in ('gtr', 'bass'): M.bus[k] = M.bus[k] * (0.75 + 0.25 * sc)
    fx = [(0.0, 'tick', .1, 0)] + [(g(b), 'tick', .12, (-.3, .3)[b % 2]) for b in range(2, 8)] + [
          (g(8), 'tick', .12, 0), (g(9), 'marker', .16, -.3), (g(10), 'tick', .12, .3), (g(DROP), 'whoosh', .2, 0, {'up': True, 'd': .4}),
          (g(12), 'tick', .1, 0), (g(STAMP), 'impact', .25, 0), (g(END), 'impact', .22, 0), (g(END) + .45, 'digits', .22, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('50', 'all'): print(reel50())
    if w in ('51', 'all') and 'reel51' in globals(): print(reel51())
