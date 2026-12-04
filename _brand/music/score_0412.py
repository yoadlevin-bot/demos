"""Scores for the 04.12 reels (music3). python3 score_0412.py [34|35|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *

def reel34(video='../out/reel34_raw.mp4', out='../out/REEL-2026-12-04.mp4'):
    """Vets old→new. 94.1 bpm, F minor / Ab. Old part = dusty lo-fi; tape-stop; DROP into trap-pop exactly on the wipe (5.1s)."""
    B = 60 / 94.1; g = lambda b: 5.1 + (b - 8) * B; secs = 12.6; M = Mix(secs)
    # ---- OLD (beats 0-8): lo-fi EP + boom-bap, muffled + vinyl
    ep = []
    for b0, ch in [(0, [53, 56, 60, 63]), (2.5, [53, 56, 60, 63]), (4, [49, 53, 56, 60]), (6.5, [49, 53, 56, 61])]:
        for i, m in enumerate(ch): ep.append((g(b0) + i * .018, m, 1.4 * B if b0 % 4 else 2.4 * B, 70))
    old = np.zeros((M.N, 2)); E = sf_part(ep, secs, 0, 4, gain=-2); old += E * .9
    tmp = Mix(secs)
    for b in [0, 1.75, 2.5, 4, 5.75, 6.5]: tmp.add('d', g(b), kick(.4, 52), .8)
    for b in [1, 3, 5, 7]: tmp.add('d', g(b), snare(), .55)
    for i in range(16): tmp.add('d', g(i * .5 + (.08 if i % 2 else 0)), hat(), .35 + .1 * (i % 2 == 0))
    old += tmp.bus['d']; old = lpf(old, 1700); old = (old + old[:, ::-1]) / 2 * 1.2  # muffled + mono
    old[int(g(8) * SR):] = 0; old = tape_stop(old, g(7.1), g(8) - .02)
    M.bus['old'] = old * .9; M.add('vinyl', 0, vinyl(5.1), 1.0)
    # ---- NEW (beats 8-19.8): crisp trap-pop
    chords = [(8, 44, [56, 60, 63, 68]), (12, 39, [55, 58, 63, 67]), (16, 41, [56, 60, 65, 68])]
    for b0, root, ch in chords:
        M.add('pad', g(b0), supersaw(ch, 4 * B, 2600 if b0 < 14 else 1300), .55)
        M.add('808', g(b0), b808(root, 1.4 * B, glide_from=root + 12 if b0 == 8 else None), .8)
        M.add('808', g(b0 + 2.5), b808(root, .9 * B), .65)
        if b0 == 12: M.add('808', g(b0 + 3.5), b808(root + 2, .45 * B), .5)
    for b in [8, 10.5, 12, 14.5 if False else 14.75, 16, 18.5]:
        if 13.5 <= b < 14: continue
        M.add('drums', g(b), kick(), .9); M.kicks.append(g(b))
    for b in [9, 11, 15, 17, 19]: M.add('drums', g(b), clap(), .7, .05)
    for b in [13]: M.add('drums', g(b), clap(), .7, .05); M.add('drums', g(b), snare(), .35)
    for i in range(int((13.5 - 8) * 4)):  # 16th hats with a triplet roll before the end card
        b = 8 + i / 4; M.add('drums', g(b), hat(), .32 + .12 * (i % 2 == 0), .25)
    for k in range(6): M.add('drums', g(12.75) + k * B / 6, hat(), .35, .25)
    for i in range(int((19.5 - 14) * 2)): M.add('drums', g(14 + i / 2 + .5), hat(), .22, .25)  # calmer under CTA
    M.add('drums', g(8), crash(), .8, -.2); M.add('drums', g(14), crash(), .6, .2)
    mel = [(0, 75), (.5, 72), (1, 75), (1.5, 77), (2, 79), (3, 77), (3.5, 75)]
    for b0, last in [(8, 75), (12, 74)]:
        for db, m in mel[:-1] + [(3.5, last)]: M.add('lead', g(b0 + db), pluck(m, .35), .45, .15)
    glk = sf_part([(g(8 + db), m + 12, .3, 60) for db, m in mel] + [(g(12 + db), m + 12, .3, 55) for db, m in mel], secs, 0, 9, gain=-6)
    M.bus['glk'] = glk * .5
    M.add('stab', g(14), supersaw([56, 60, 63, 68, 72], .5, 4000), .7)
    sc = M.sidechain(.6)
    for k in ('pad', 'glk'): M.bus[k] = M.bus[k] * sc
    M.bus['lead'] = M.bus['lead'] * (0.6 + 0.4 * sc)
    fx = [(0.72, 'marker', .35, 0), (1.05, 'error', .28, 0), (2.25, 'whoosh', .3, 0, {'d': .45}),
          (2.92, 'marker', .35, 0), (3.25, 'error', .28, 0), (4.42, 'whoosh', .45, 0, {'d': .65, 'low': True}),
          (5.1, 'riser', .4, 0, {'d': 1.0}), (5.1, 'impact', .55, 0), (5.12, 'laser', .25, 0),
          (7.38, 'tap', .7, -.25), (7.4, 'haptic', .3, -.25), (7.62, 'send', .35, .15), (7.8, 'notify', .45, .15),
          (8.92, 'impact', .45, 0), (9.5, 'digits', .3, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)

def reel35(video='../out/reel35_raw.mp4', out='../out/REEL2-2026-12-04.mp4'):
    """Pilates Hanukkah. 120 bpm, D major, festive bells. The groove is BUILT one instrument per site layer (8ths from 0.05s),
    drums cut for half a beat before the end card, which lands on beat 16 (8.05s)."""
    B = .5; g = lambda b: .05 + b * B; secs = 12.4; M = Mix(secs)
    prog = [(0, 38, [62, 66, 69, 74]), (4, 35, [62, 66, 71, 74]), (8, 43, [62, 67, 71, 74]), (12, 45, [61, 64, 69, 73]),
            (16, 38, [62, 66, 69, 74]), (20, 43, [62, 67, 71, 74])]
    # build: layer 1 bells arpeggio (0.05), 2 kick (0.3), 3 bass (0.55), 4 chords (0.8), 5 clap+hats (1.05)
    arp = []
    for b0, root, ch in prog:
        for i in range(8):
            if b0 >= 16 and i % 2: continue
            arp.append((g(b0 + i * .5), ch[[0, 1, 2, 3, 2, 1, 2, 3][i]] + 12, .4, 62 if b0 < 16 else 48))
    M.bus['cel'] = sf_part(arp, secs, 0, 8, gain=-3) * .75  # celesta
    mel = [(0, 78), (1, 81), (1.5, 79), (2, 78), (3, 76), (4, 74), (5, 76), (6, 78), (6.5, 81), (7, 83)]
    bells = [(g(8 + db), m, .5, 70) for db, m in mel] + [(g(1.0), 81, .8, 70)]
    M.bus['glk'] = sf_part(bells, secs, 0, 9, gain=-5) * .55
    for b in np.arange(0.5, 31, 1):
        bb = float(b)
        if 15.5 <= bb < 16: continue
        if g(bb) > secs: break
        if bb >= 1 or bb == .5: M.add('drums', g(bb) - .0, kick(.35, 55), .75 if bb < 16 else .5); M.kicks.append(g(bb))
    for b0, root, ch in prog:
        for i in range(8):
            bb = b0 + i * .5 + .5
            if bb < 1 or 15.5 <= bb < 16: continue
            if i % 2 == 0: M.add('bass', g(bb), b808(root + 12, .22), .45)
        M.add('pad', g(max(b0, 1.0)), supersaw(ch, 4 * B - (max(b0, 1.0) - b0) * B, 2200 if b0 < 16 else 1100), .38)
    for b in np.arange(3, 31, 2):
        if 15 <= b < 16 or g(b) > secs: continue
        M.add('drums', g(b), clap(), .5 if b < 16 else .3, .05)
    for i in range(4, 62):
        b = i / 2
        if 15.5 <= b < 16 or g(b) > secs: continue
        M.add('drums', g(b + .25), hat(), .25 if b < 16 else .15, -.25)
    for k in range(4): M.add('drums', g(5.0 + k * .25), snare(), .25 + k * .08)  # fill into headline 2 (beat 6)
    M.add('drums', g(16), crash(), .6, .2); M.add('stab', g(16), supersaw([62, 66, 69, 74, 78], .6, 4000), .6)
    sc = M.sidechain(.45)
    for k in ('pad', 'cel'): M.bus[k] = M.bus[k] * sc
    fx = [(0.0, 'ignite', .5, .75), (0.05, 'scan', .25, 0), (1.3, 'sparkle', .25, 0),
          (5.53, 'tap', .7, -.2), (5.55, 'haptic', .3, -.2), (5.78, 'send', .35, .15), (5.95, 'notify', .45, .15),
          (7.85, 'whoosh', .35, 0, {'d': .4}), (8.05, 'riser', .35, 0, {'d': .9}), (8.05, 'impact', .45, 0), (8.55, 'digits', .3, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('34', 'all'): print(reel34())
    if w in ('35', 'all'): print(reel35())
