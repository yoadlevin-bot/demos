"""Scores for the 06.12 reels (music3). python3 score_0612.py [38|39|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *

def reel38(video='../out/reel38_raw.mp4', out='../out/REEL-2026-12-06.mp4'):
    """Dental clinics A/B, Hanukkah night 3. FUNK 104 bpm, E minor (Em7 | A7 two-chord vamp).
    The A/B duel is a call & response: clavinet + slap bass groove from frame 0; A lights (beat 2) = high brass stab 'A',
    B lights (beat 4) = lower brass answer 'B'; fast A/B (5, 5.5) = two quick stabs; beat 6 snare fill -> the question
    'A או B?' (6.5-8) = breakdown (drums out, clav question riff + rim); scroll (8) = whoosh + riser back in;
    taps on A (10) and B (11) = brass blips; half-beat cut, end card on beat 13 with crash + full groove + brass chord."""
    B = 60 / 104; g = lambda b: b * B; secs = 12.2; M = Mix(secs)
    end, brk0, brk1 = 13, 6.5, 8
    def silent(b): return (brk0 <= b < brk1) or (12.5 <= b < 13)
    # clavinet 16th funk riff, chord per 2 beats: Em7 / A7
    ch = {0: [64, 67, 71, 74], 1: [61, 64, 67, 69]}
    clav = []
    rhythm = [0, .5, .75, 1.25, 1.5]
    for bar in range(0, 21, 2):
        c = ch[(bar // 2) % 2]
        for r in rhythm:
            b = bar + r
            if b >= 21 or (12.5 <= b < 13): continue
            v = 92 if r in (0, 1.5) else 70
            if b >= end: v = int(v * .8)
            for j, m in enumerate(c[:3]): clav.append((g(b) + j * .006, m, .16 * B, v))
    # breakdown question riff (single notes, clav)
    for i, m in enumerate([76, 79, 81, 83, 81, 79]): clav.append((g(brk0 + i * .25), m, .2 * B, 96))
    M.bus['clav'] = sf_part([n for n in clav if not (brk0 <= n[0] / B < brk1) or n[1] >= 76], secs, 0, 7, gain=-2, rev=20) * .75
    # slap bass
    bl = []
    bpat = [(0, 0), (.75, 12), (1, 0), (1.5, 10), (1.75, 12)]
    for bar in range(0, 21, 2):
        root = 40 if (bar // 2) % 2 == 0 else 45
        for r, iv in bpat:
            b = bar + r
            if b >= 21 or silent(b): continue
            bl.append((g(b), root + iv, .22 * B, 100 if r == 0 else 82))
    M.bus['bass'] = sf_part(bl, secs, 0, 36, gain=-2, rev=5) * .85
    # brass call & response (GM 61 brass section)
    br = []
    for b, notes in ((2, [76, 79, 83]), (4, [71, 74, 79]), (5, [76, 79, 83]), (5.5, [71, 74, 79]),
                     (10, [79, 83, 86]), (11, [74, 79, 83]), (13, [64, 71, 74, 79, 83]), (15.5, [76, 79, 83]), (17, [74, 79, 83])):
        for m in notes: br.append((g(b), m, (.35 if b < 13 else .6) * B, 108 if b < 13 else 96))
    M.bus['brass'] = sf_part(br, secs, 0, 61, gain=-2, rev=35) * .7
    # drums
    for i in range(int(21 * 4)):
        b = i / 4
        if silent(b): continue
        if i % 4 == 0 or b in (1.75, 3.75, 9.75, 15.75):  # kick on beats + funk pickups
            M.add('drums', g(b), kick(.35, 55), .85 if b < end else .7); M.kicks.append(g(b))
        if i % 4 == 0 and int(b) % 2 == 1: M.add('drums', g(b), snare(), .5); M.add('drums', g(b), clap(), .3, .05)
        M.add('drums', g(b), hat(i % 4 == 2), .13 if i % 2 else .2, -.25)
    for k in range(4): M.add('drums', g(6 + k * .125), snare(), .25 + k * .08)  # fill into the question
    for k in range(6): M.add('drums', g(brk0 + k * .25), rim(), .35, .3 if k % 2 else -.3)  # question ticks
    M.add('drums', g(end), crash(), .7, -.15); M.add('drums', g(8), crash(), .3, .2)
    sc = M.sidechain(.35)
    for k in ('clav', 'bass'): M.bus[k] = M.bus[k] * (0.65 + 0.35 * sc)
    fx = [(0.0, 'whoosh', .2, 0, {'d': .3}), (g(6.5), 'flip', .3, 0), (g(8), 'whoosh', .35, 0, {'d': .6}),
          (g(10), 'riser', .25, 0, {'d': 1.0}), (g(10), 'tap', .7, .3), (g(10) + .02, 'haptic', .25, .3),
          (g(11), 'tap', .7, -.3), (g(11) + .02, 'haptic', .25, -.3), (g(13), 'impact', .45, 0), (g(13) + .45, 'digits', .3, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)

def reel39(video='../out/reel39_raw.mp4', out='../out/REEL2-2026-12-06.mp4'):
    """Renovation contractors, reservists offer. Warm SOUL BOOM-BAP 88 bpm, C minor (Cm9 | Abmaj7 | Ebmaj7 | Bb6).
    Frame 0: Rhodes chords + dusty boom-bap kick/snare + vinyl; the strike + 2,600 land at 0.2s. Beat 1 (2,600 pulses) = low piano + sub hit + crash.
    The checklist BUILDS the band, one instrument per tick: beat 3 upright bass, 4 shaker/hats, 5 strings pad (tap on WA = beat 5.5),
    6 French-horn line, 7 glockenspiel. Half-beat cut, end card on beat 10 with the full band, then lighter under the number."""
    B = 60 / 88; g = lambda b: b * B; secs = 10.3; M = Mix(secs)
    end = 10; cut = lambda b: 9.5 <= b < 10
    prog = [(0, 36, [51, 55, 58, 62, 63]), (2, 32, [48, 51, 55, 60]), (4, 39, [50, 55, 58, 62]), (6, 34, [50, 53, 55, 58, 62]),
            (8, 36, [51, 55, 58, 62, 63]), (10, 32, [48, 51, 55, 60]), (12, 39, [50, 55, 58, 62]), (14, 34, [50, 53, 55, 58, 62])]
    rh = []
    for b0, root, ch in prog:
        for hit, v in ((0, 84), (1.5, 62)):
            b = b0 + hit
            if b >= 16 or cut(b): continue
            for j, m in enumerate(ch): rh.append((g(b) + j * .018, m, 1.3 * B, v))
    M.bus['rhodes'] = sf_part(rh, secs, 0, 4, gain=-2, rev=45) * .95
    M.add('vin', 0, vinyl(secs), .5)
    # beat 1 slam
    M.bus['pno'] = sf_part([(g(1), 36, 1.5 * B, 120), (g(1), 48, 1.5 * B, 110), (g(1), 55, 1.5 * B, 96)], secs, 0, 0, gain=-2) * .7
    M.add('drums', g(1), b808(36, .8), .7); M.add('drums', g(1), crash(), .18, .2)
    # boom-bap drums (swung 16ths feel): kick 0, 1.75(ghost), 2.5 ; snare on 1 and 3 of each 4
    for bar in range(0, 16, 4):
        for kb, kv in ((0, .9), (1.75, .45), (2.5, .75)):
            b = bar + kb
            if b >= 16 or cut(b): continue
            M.add('drums', g(b), kick(.4, 52), kv); M.kicks.append(g(b))
        for sb in (1, 3):
            b = bar + sb
            if cut(b): continue
            M.add('drums', g(b), snare(), .55); M.add('drums', g(b), clap(), .25, .05)
    # 4: hats/shaker from beat 4 (swing)
    for i in range(int(16 * 4)):
        b = i / 4
        if b < 4 or cut(b): continue
        sw = .03 if i % 2 else 0
        M.add('perc', g(b) + sw, hat(), .2 if i % 2 == 0 else .12, .3)
    # 3: upright bass from beat 3
    bl = []
    for b0, root, ch in prog:
        for db, iv in ((0, 0), (1, 7), (1.5, 12)):
            b = b0 + db
            if b < 3 or cut(b) or b >= 16: continue
            bl.append((g(b), root + 12 + iv if iv < 12 else root + 12, .9 * B, 100))
    M.bus['bass'] = sf_part(bl, secs, 0, 32, gain=-2, rev=10) * .8
    # 5: strings pad from beat 5
    sp = [(g(max(b0, 5)), m, (b0 + 2 - max(b0, 5)) * B, 70) for b0, root, ch in prog if b0 + 2 > 5 and b0 < 16 for m in ch[:4]]
    M.bus['str'] = sf_part(sp, secs, 0, 48, gain=-4, rev=60) * .45
    # 6: French horn line
    hn = [(6, 67, 1), (7, 70, .5), (7.5, 72, 1.5), (10, 75, 1), (11, 74, .5), (11.5, 72, 1.5), (13, 70, 2)]
    M.bus['horn'] = sf_part([(g(b), m, d * B, 92) for b, m, d in hn], secs, 0, 60, gain=-3, rev=50) * .5
    # 7: glockenspiel sparkle
    gl = [(7, 84), (7.5, 87), (8, 91), (10, 87), (10.5, 91), (11, 94), (12.5, 87), (14, 91)]
    M.bus['glk'] = sf_part([(g(b), m, .5 * B, 80) for b, m in gl], secs, 0, 9, gain=-5) * .4
    M.add('drums', g(end), crash(), .2, -.2)
    sc = M.sidechain(.3)
    M.bus['rhodes'] = M.bus['rhodes'] * (0.7 + 0.3 * sc)
    fx = [(g(.0), 'whoosh', .18, -.2, {'d': .3}), (g(1), 'impact', .25, 0)] + [(g(b), 'pop', .22, .3) for b in (3, 4, 5, 6, 7)] + [
          (g(5.5), 'tap', .7, -.3), (g(5.5) + .02, 'haptic', .25, -.3), (g(end), 'impact', .4, 0), (g(end) + .45, 'digits', .3, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('38', 'all'): print(reel38())
    if w in ('39', 'all'): print(reel39())
