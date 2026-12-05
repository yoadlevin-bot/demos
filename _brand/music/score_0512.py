"""Scores for the 05.12 reels (music3). python3 score_0512.py [36|37|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *

def reel36(video='../out/reel36_raw.mp4', out='../out/REEL-2026-12-05.mp4'):
    """Interior designers, guess-the-profession. 112 bpm, A minor -> C major nu-disco.
    Mystery (beats 0-10): marimba question motif per clue panel (beats 0/2/4), clock-like rim 8ths, muted bass pulse, filtered;
    snare roll + riser, half-beat drum cut, then the DROP on the reveal (beat 10 = 5.36s): four-on-floor, offbeat open hats,
    funk octave bass, Rhodes chords. Tap on beat 15, end card lands on beat 17 after half a beat of silence."""
    B = 60 / 112; g = lambda b: b * B; secs = 12.5; M = Mix(secs)
    # ---- MYSTERY
    mot = [(0, [69, 72, 76]), (2, [69, 72, 77]), (4, [69, 74, 79])]  # rising question per clue
    mar = []
    for b0, ns in mot:
        for i, m in enumerate(ns): mar.append((g(b0 + i * .5), m, .5, 92))
    for i, m in enumerate([81, 79, 76, 74, 72, 71]): mar.append((g(6 + i * .5), m, .4, 70 - i * 4))  # "write in comments" descending
    M.bus['mar'] = sf_part(mar, secs, 0, 12, gain=-2) * .8
    for i in range(int(9.5 * 2)): M.add('tick', g(i * .5), rim(), .28 if i % 2 else .38, .3 if i % 2 else -.3)
    for b in range(0, 10): M.add('mbass', g(b), b808(45 if b < 6 else 41, .3 * B), .5)
    M.bus['mbass'] = lpf(M.bus['mbass'], 400)
    pad0 = supersaw([57, 60, 64], g(10) - .02, 900); M.add('pad0', 0, pad0, .35)
    for k in range(8): M.add('roll', g(8 + k * .25 * (1 if k < 6 else 1)), snare(), .15 + k * .05)
    # ---- DROP: nu-disco groove (beats 10 -> end), Am7 | Fmaj7 | C | G, end card on 17
    prog = [(10, 45, [57, 60, 64, 67]), (12, 41, [57, 60, 64, 65]), (14, 48, [55, 60, 64, 67]), (16, 43, [55, 59, 62, 67]),
            (18, 45, [57, 60, 64, 67]), (20, 41, [57, 60, 64, 65]), (22, 48, [55, 60, 64, 67])]
    ep = []
    for b0, root, ch in prog:
        for hit in (0, 1.5, 2.5) if b0 < 17 else (0, 1.5):
            if 16.5 <= b0 + hit < 17: continue
            for j, m in enumerate(ch): ep.append((g(b0 + hit) + j * .012, m, .7 * B, 84 if b0 < 17 else 66))
        for i in range(4):  # octave funk bass on 8ths
            for h, dm in ((0, 0), (.5, 12)):
                bb = b0 + i * .5 + h
                if 16.5 <= bb < 17: continue
                M.add('bass', g(bb), b808(root + dm - 12 + 12, .22 * B * 2), .5 if dm == 0 else .3)
    M.bus['ep'] = sf_part(ep, secs, 0, 4, gain=-3) * .7
    for b in np.arange(10, 23.5, 1):
        if 16.5 <= b < 17: continue
        M.add('drums', g(b), kick(.45, 50), .9 if b < 17 else .6); M.kicks.append(g(b))
        if b % 2 == 1: M.add('drums', g(b), clap(), .6 if b < 17 else .35, .05)
        M.add('drums', g(b + .5), hat(True), .16 if b < 17 else .1, -.2)
        M.add('drums', g(b + .25), hat(), .14, .3); M.add('drums', g(b + .75), hat(), .14, .3)
    M.add('drums', g(10), crash(), .8, -.2); M.add('drums', g(17), crash(), .55, .2)
    lead = [(10.5, 76), (11, 79), (11.5, 81), (12.5, 79), (13, 76), (14.5, 76), (15, 79), (15.5, 84)]
    for b, m in lead: M.add('lead', g(b), pluck(m, .32), .38, .2)
    M.add('stab', g(17), supersaw([60, 64, 67, 72, 76], .55, 4200), .6)
    sc = M.sidechain(.5)
    for k in ('ep', 'bass'): M.bus[k] = M.bus[k] * (0.45 + 0.55 * sc)
    fx = [(0.0, 'whoosh', .25, 0, {'d': .35}), (g(2), 'pop', .3, 0), (g(4), 'pop', .3, 0),
          (g(6), 'flip', .3, .3), (g(10), 'riser', .45, 0, {'d': 1.3}), (g(10), 'impact', .55, 0),
          (g(15), 'tap', .7, -.2), (g(15) + .02, 'haptic', .25, -.2), (g(15) + .2, 'send', .35, .1), (g(15) + .38, 'notify', .4, .1),
          (g(17), 'impact', .45, 0), (g(17) + .45, 'digits', .3, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)

def reel37(video='../out/reel37_raw.mp4', out='../out/REEL2-2026-12-05.mp4'):
    """Photographers, Hanukkah night 2. 98 bpm, G major, warm acoustic pop: nylon-guitar strums, shaker, soft claps,
    glockenspiel 'candle' twinkles. Beats 0-3.5 gentle groove (gallery pan); camera push (3.5-6) = riser + guitar swells, drums thin out;
    TAP on beat 6 = one-beat stop; CUT to chat on beat 7 = full groove + bass enters; bubbles on 7.5 and 10;
    half-beat drum cut, end card on beat 13."""
    B = 60 / 98; g = lambda b: b * B; secs = 11.6; M = Mix(secs)
    prog = [(0, 43, [55, 59, 62, 67, 71]), (2, 40, [52, 55, 59, 64, 67]), (4, 36, [48, 55, 60, 64, 67]), (6, 38, [50, 54, 57, 62, 66]),
            (7, 43, [55, 59, 62, 67, 71]), (9, 40, [52, 55, 59, 64, 67]), (11, 36, [48, 55, 60, 64, 67]), (13, 43, [55, 59, 62, 67, 71]),
            (15, 38, [50, 54, 57, 62, 66]), (17, 43, [55, 59, 62, 67, 71])]
    gt = []
    pat = [(0, 1, 96), (.5, -1, 70), (1, 1, 84), (1.25, -1, 60), (1.5, 1, 80)]  # down/up strums
    for b0, root, ch in prog:
        span = 1 if b0 == 6 else 2
        for db, d, v in pat:
            b = b0 + db
            if b >= b0 + span or (5.95 < b < 7) or (12.5 <= b < 13): continue
            if 3.5 <= b < 6: v = int(v * .8)
            notes = ch if d > 0 else ch[::-1][:3]
            for j, m in enumerate(notes): gt.append((g(b) + j * .014, m, .55 * B, v))
    for j, m in enumerate([50, 54, 57, 62, 66]): gt.append((g(6) + j * .03, m, 1.0 * B, 100))  # tap chord, let ring
    M.bus['gtr'] = sf_part(gt, secs, 0, 24, gain=-2) * .85
    tw = [(g(0.5), 83, .6, 70), (g(1.5), 86, .6, 60), (g(7.5), 86, .5, 80), (g(7.75), 83, .5, 70), (g(10), 88, .5, 80), (g(10.25), 86, .5, 70),
          (g(13), 91, .9, 90), (g(13), 86, .9, 70), (g(14.5), 83, .6, 55), (g(16.5), 86, .6, 55)]
    M.bus['glk'] = sf_part(tw, secs, 0, 9, gain=-5) * .55
    for i in range(int(17.5 * 4)):
        b = i / 4
        if 6 <= b < 7 or 12.5 <= b < 13: continue
        M.add('perc', g(b), hat() * (1.0 if i % 2 else .5), .22 if b < 3.5 or b >= 7 else .12, .35)  # shaker-ish
    for b in np.arange(0, 17.5, 1):
        if 6 <= b < 7 or 12.5 <= b < 13: continue
        if b < 3.5 or b >= 7:
            M.add('drums', g(b), kick(.4, 58), .7 if b >= 7 else .5); M.kicks.append(g(b))
        if b % 2 == 1 and (b < 3.5 or b >= 7): M.add('drums', g(b), clap(), .45, .05); M.add('drums', g(b), snare(), .15)
    for b0, root, ch in prog:
        if b0 < 7: continue
        for db in (0, 1, 1.5):
            b = b0 + db
            if 12.5 <= b < 13 or b >= b0 + 2: continue
            M.add('bass', g(b), b808(root, .5 * B), .5)
    M.bus['bass'] = lpf(M.bus['bass'], 900)
    M.add('drums', g(7), crash(), .4, .3); M.add('drums', g(13), crash(), .55, -.2)
    M.add('stab', g(13), supersaw([55, 59, 62, 67, 71], .5, 3000), .4)
    sc = M.sidechain(.3)
    M.bus['gtr'] = M.bus['gtr'] * (0.7 + 0.3 * sc)
    fx = [(g(3.5), 'whoosh', .3, 0, {'d': .5}), (g(6), 'riser', .3, 0, {'d': 1.2}), (g(6), 'tap', .75, 0), (g(6) + .02, 'haptic', .25, 0),
          (g(7.5), 'send', .35, .2), (g(10), 'notify', .45, -.2), (g(13), 'impact', .4, 0), (g(13) + .45, 'digits', .3, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('36', 'all'): print(reel36())
    if w in ('37', 'all'): print(reel37())
