"""Scores for the 24.12 reels (music3). python3 score_2412.py [60|61|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def shutter():
    """Mechanical camera shutter: two short clicks + a little spring noise."""
    d = .16; t = T(d); y = np.zeros(len(t))
    for o, a in ((0, 1.0), (.055, .7)):
        n = int(o * SR); k = T(.03)
        c = bpf(rng.standard_normal(len(k)), 1800, 9000) * np.exp(-k * 260) + np.sin(2 * np.pi * 2600 * k) * np.exp(-k * 300) * .4
        y[n:n + len(k)] += c[:len(y) - n] * a
    y += bpf(rng.standard_normal(len(t)), 3000, 7000) * np.exp(-t * 60) * .15
    return y * 1.2


def reel60(video='../out/reel60_raw.mp4', out='../out/REEL-2026-12-24.mp4'):
    """Family photographers old->new, giant year 2012 -> 2027. 118 bpm.
    OLD (0-5.5): dusty LO-FI F# minor (muffled mono Rhodes F#m9 | Dmaj7, lazy boom-bap, vinyl); callout 1 (1.5) and 2 (3) = low Rhodes
    clunk. TAPE-STOP 5.5->6 while the shutter closes. DROP 6 = SHUTTER click + flash, NU-DISCO (F#m9 | Dmaj7 | Bm7 | C#7):
    four-on-floor, claps 2&4, offbeat open hats, octave disco bass (GM 33), 16th muted funk guitar (GM 28), string stabs + a rising
    string run on the drop (GM 48), Rhodes chords (GM 4); WA button 7 = guitar lick; gallery scrolls 8/9 = filtered whoosh;
    push 10 whoosh; snare roll 11, TAP 12 = string stab + clap, bubble 12.5 = vibes; half-beat cut 17.5; END 18 = big chord + crash."""
    B = 60 / 118; g = lambda b: b * B; END = 18; DROP = 6; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (17.5 <= b < 18)
    # ---------- OLD: lo-fi ----------
    lo = Mix(secs); rh = []
    for b, ch in ((0, [42, 49, 52, 57, 61, 68]), (2, [38, 45, 49, 54, 57, 61]), (4, [42, 49, 52, 57, 61, 68])):
        rh += [(g(b) + j * .025, m, 1.9 * B, 72) for j, m in enumerate(ch)]
    rh += [(g(b), m, .5 * B, 88) for b in (1.5, 3) for m in (30, 37)]
    lo.bus['rh'] = sf_part(rh, secs, 0, 4, gain=-3, rev=25) * .85
    for b in (0, 1.75, 2.5, 4, 5.25): lo.add('dr', g(b), kick(.4, 48), .8)
    for b in (1, 3, 5): lo.add('dr', g(b), snare(), .38)
    for i in range(0, 22): lo.add('dr', g(i * .5) + (.04 if i % 2 else 0), hat(), .05)
    y = sum(lo.bus.values()); y = lpf(y, 1100, 2); y = np.repeat(y.mean(1, keepdims=True), 2, 1)
    tt = np.arange(len(y)) / SR
    y = y * (1 + .005 * np.sin(2 * np.pi * .55 * tt))[:, None]
    y[int(g(DROP) * SR):] = 0; y = tape_stop(y, g(5.5), g(DROP)); nd = int(g(DROP) * SR)
    M.bus['lofi'] = y * .95 + vinyl(secs) * np.r_[np.ones(nd), np.zeros(M.N - nd)][:, None]
    # ---------- NEW: nu-disco ----------
    prog = [(42, [61, 64, 68, 69]), (38, [61, 66, 69, 73]), (35, [62, 66, 69, 73]), (37, [61, 65, 68, 71])]
    ch = lambda b: prog[int((b - DROP) // 2) % 4]
    for i in range(DROP, NB):
        b = float(i)
        if cut(b): continue
        lite = b >= END
        M.add('drums', g(b), kick(.38, 52), .6 if lite else .92); M.kicks.append(g(b))
        if i % 2 == 1 and not (11 <= b < 12): M.add('drums', g(b), clap(), .24 if lite else .42)
        if not cut(b + .5): M.add('drums', g(b + .5), hat(open_=True), .045 if lite else .075, .3)
        for q in (.25, .75):
            if not cut(b + q): M.add('drums', g(b + q), hat(), .028, -.3)
    for k in range(8): M.add('drums', g(11 + k * .125), snare(), .08 + k * .035, -.2 + k * .05)
    # octave disco bass, 8ths
    bs = []
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b) or (11.75 <= b < 12): continue
        r = ch(b)[0]; m = r if i % 2 == 0 else r + 12
        bs.append((g(b) + .008, m, .42 * B, 110 if b < END else 86))
    M.bus['bass'] = sf_part(bs, secs, 0, 33, gain=-1, rev=8)
    # muted funk guitar 16ths (accent on off-16ths)
    gt = []
    for i in range(DROP * 4, NB * 4):
        b = i / 4
        if cut(b) or b > END + 2.5 or (11.5 <= b < 12): continue
        if i % 4 in (1, 3) or (i % 8 == 6):
            v = 96 if i % 4 == 3 else 78
            for j, m in enumerate(ch(b)[1][:3]): gt.append((g(b) + j * .004, m, .1 * B, v))
    lick = [(7, 66), (7.25, 68), (7.5, 69), (7.75, 73)]
    gt += [(g(b), m, .2 * B, 108) for b, m in lick]
    M.bus['gtr'] = sf_part(gt, secs, 0, 28, gain=-2, rev=20)
    # strings: rising run into the drop, stabs on 6 / 6.75 / 10 / 12, long chord on END
    sr = [(g(5.5) + k * B / 8, m, .12, 80 + k * 4) for k, m in enumerate((61, 64, 66, 68))]
    for b0, d in ((6, .5), (6.75, .4), (8, .4), (10, .5), (12, .5), (END, 1.6)):
        for m in ch(b0)[1]: sr.append((g(b0), m + 12, d * B, 108))
    M.bus['str'] = sf_part(sr, secs, 0, 48, gain=-2, rev=40)
    # rhodes chords on 1 and the and-of-2
    rd = []
    for bar in range(DROP, NB, 2):
        for o in (0, 1.5):
            b = bar + o
            if cut(b) or b > END + 2.5: continue
            rd += [(g(b) + j * .01, m, .9 * B, 84) for j, m in enumerate(ch(bar)[1])]
    M.bus['rhodes'] = sf_part(rd, secs, 0, 4, gain=-2, rev=30)
    bl = [(g(12.5), 85, .6, 100), (g(12.5) + .09, 90, .7, 96), (g(END), 81, 1.4, 90)]
    M.bus['bell'] = sf_part(bl, secs, 0, 11, gain=-3, rev=50)
    for b in (DROP, END): M.add('drums', g(b), crash(), .08, .2)
    M.add('drums', g(DROP) - .01, shutter(), .9, 0)
    M.bus['bass'] *= 1.3; M.bus['gtr'] *= 3.4; M.bus['str'] *= 2.1; M.bus['rhodes'] *= 1.5; M.bus['bell'] *= .9; M.bus['drums'] *= .72
    sc = M.sidechain(.42)
    for k in ('bass', 'gtr', 'rhodes', 'str'): M.bus[k] = M.bus[k] * (0.6 + 0.4 * sc)
    fx = [(0.0, 'whoosh', .1, 0, {'d': .3}), (g(1.5), 'marker', .16, .3), (g(3), 'marker', .16, -.4),
          (g(DROP), 'riser', .16, 0, {'d': .9}), (g(8), 'whoosh', .14, .3, {'low': True, 'd': .4}), (g(9), 'whoosh', .12, -.3, {'low': True, 'd': .4}),
          (g(10), 'whoosh', .18, 0, {'low': True, 'd': .6}), (g(12) - .03, 'tap', .7, 0), (g(12), 'haptic', .2, 0), (g(12.5), 'send', .36, .3),
          (g(END), 'impact', .33, 0), (g(END) + .45, 'digits', .24, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def reel61(video='../out/reel61_raw.mp4', out='../out/REEL2-2026-12-24.mp4'):
    """Personal trainers, 'what you get for 1,000'. TRAP-POP 140 bpm (half-time), C# minor (C#m | A | E | B).
    0-2: muffled dark piano motif + warm pad. One instrument per checklist tick: 2 = 808 (glide), 4 = trap hats, 6 = half-time clap,
    8 = pluck lead hook, 10 = hat triplet rolls; every tick also rings a rising 'check' bell (C# pentatonic).
    11.5 half-beat stop; DROP 12 (price stamp slams) = full trap: kick + 808 pattern, clap on 3, 16th hats with rolls, supersaw chords,
    brass stab (GM 61); scroll 14 / push 16 whooshes; snare roll 17, TAP 18 = brass stab + clap, bubble 18.5 = bell; cut 23.5; END 24."""
    B = 60 / 140; g = lambda b: b * B; END = 24; DROP = 12; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (11.5 <= b < 12) or (23.5 <= b < 24)
    prog = [(49, [61, 64, 68]), (45, [61, 64, 69]), (52, [59, 64, 68]), (47, [59, 63, 66])]
    ch = lambda b: prog[int(b // 4) % 4]
    # intro piano motif (muffled until DROP) + pad
    mot = [(0, 73), (.5, 76), (1, 80), (1.75, 78), (2.5, 76), (3, 73)]
    pn = []
    for bar in range(0, NB, 4):
        if bar > END: break
        for o, m in mot:
            b = bar + o
            if cut(b) or (16 <= b < 18): continue
            pn.append((g(b), m, .45 * B, 84 if b < DROP else 72))
    piano = sf_part(pn, secs, 0, 0, gain=-2, rev=45)
    k = int(g(DROP) * SR); piano[:k] = lpf(piano[:k], 1600)
    M.bus['piano'] = piano
    pd = [(0, m, g(DROP), 66) for m in (49, 56, 61, 64)] + [(g(DROP), m, g(12), 60) for m in (49, 56, 64)]
    M.bus['pad'] = sf_part(pd, secs, 0, 89, gain=-2, rev=55)
    # check bells on the ticks
    bl = [(g(b), m, .4, 104) for b, m in zip((2, 4, 6, 8, 10), (73, 75, 78, 80, 85))]
    bl += [(g(18.5), 85, .6, 100), (g(18.5) + .09, 90, .6, 96), (g(END), 85, 1.4, 92)]
    M.bus['bell'] = sf_part(bl, secs, 0, 9, gain=-3, rev=45)
    # 808 from 2
    for bar in range(2, NB, 4):
        r = ch(bar)[0] - 12
        pat = ((0, 1.2, None), (1.5, .5, None), (2.75, .9, r + 7)) if bar < DROP else ((0, 1.2, None), (.75, .4, None), (1.5, .9, None), (2.75, 1.0, r + 7), (3.5, .4, None))
        for o, d, gl in pat:
            b = bar + o
            if cut(b) or (bar < 4 and o > 0 and False): continue
            M.add('b808', g(b), b808(r if gl is None else r + 12, d * B * 1.6, glide_from=gl), .9 if b < END else .6)
            if b >= DROP: M.add('drums', g(b), kick(.3, 50), .7 if b < END else .45); M.kicks.append(g(b))
    # hats from 4
    for i in range(4 * 4, NB * 4):
        b = i / 4
        if cut(b): continue
        if b < DROP and i % 2: continue
        v = .05 if i % 2 == 0 else .035
        if b >= END: v *= .6
        M.add('drums', g(b), hat(), v, .25 if i % 4 < 2 else -.25)
    for r0 in (10.5, 15.5, 19.5, 21.5):  # triplet rolls
        for k2 in range(6): M.add('drums', g(r0 + k2 / 6), hat(), .045, .4 - k2 * .12)
    # half-time clap from 6 (beat 3 of every 4)
    for bar in range(4, NB, 4):
        b = bar + 2
        if b < 6 or cut(b) or (17 <= b < 18): continue
        M.add('drums', g(b), clap(), .5 if b < END else .3); M.add('drums', g(b), snare(), .2)
    for k2 in range(8): M.add('drums', g(17 + k2 * .125), snare(), .08 + k2 * .035, -.2 + k2 * .05)
    # pluck hook from 8
    hook = [(0, 80), (.5, 78), (.75, 76), (1.5, 73), (2, 76), (2.5, 78), (3, 80), (3.5, 85)]
    for bar in range(8, NB, 4):
        if bar > END: break
        for o, m in hook:
            b = bar + o
            if cut(b) or (16 <= b < 18) or b > END + 2: continue
            M.add('pluck', g(b), pluck(m, .35), .8, .2 if int(o * 2) % 2 else -.2)
    # supersaw chords after the drop
    for bar in range(DROP, NB, 4):
        if bar >= END + 4: break
        M.add('saw', g(bar), supersaw(ch(bar)[1], 4 * B * .98, 2600), 1.0)
    br = []
    for b0 in (DROP, 18, END):
        br += [(g(b0), m, (1.2 if b0 == END else .5) * B, 112) for m in ch(b0)[1]]
    M.bus['brass'] = sf_part(br, secs, 0, 61, gain=-2, rev=35)
    for b in (DROP, END): M.add('drums', g(b), crash(), .08, .2)
    M.bus['piano'] *= 1.1; M.bus['pad'] *= 1.2; M.bus['bell'] *= 2.2; M.bus['b808'] *= .42; M.bus['drums'] *= .85
    M.bus['pluck'] *= 1.6; M.bus['saw'] *= 1.9; M.bus['brass'] *= 4.0
    sc = M.sidechain(.4)
    for k2 in ('saw', 'pad', 'piano'): M.bus[k2] = M.bus[k2] * (0.6 + 0.4 * sc)
    fx = [(0.0, 'whoosh', .1, 0, {'d': .3})] + [(g(b), 'tick', .3, .2) for b in (2, 4, 6, 8, 10)] + [
          (g(DROP), 'riser', .2, 0, {'d': 1.1}), (g(DROP), 'impact', .3, 0), (g(14), 'whoosh', .14, .3, {'low': True, 'd': .4}),
          (g(16), 'whoosh', .18, 0, {'low': True, 'd': .6}), (g(18) - .03, 'tap', .7, 0), (g(18), 'haptic', .2, 0), (g(18.5), 'send', .36, .3),
          (g(END), 'impact', .33, 0), (g(END) + .45, 'digits', .24, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('60', 'all'): print(reel60())
    if w in ('61', 'all') and 'reel61' in globals(): print(reel61())
