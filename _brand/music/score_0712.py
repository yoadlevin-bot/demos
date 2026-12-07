"""Scores for the 07.12 reels (music3). python3 score_0712.py [40|41|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *

def sweep_lpf(x, t0, t1, f0, f1, secs_total):
    """time-varying low-pass: before t0 at f0, glides to f1 at t1, open after t1 (block processing)."""
    y = x.copy(); blk = 1024
    for i in range(0, min(int(t1 * SR), len(x)), blk):
        t = i / SR; k = 0 if t < t0 else (t - t0) / (t1 - t0)
        fc = f0 * (f1 / f0) ** min(1, k)
        lo = max(0, i - 4096); seg = lpf(x[lo:i + blk], fc, 2)
        y[i:i + blk] = seg[-len(x[i:i + blk]):]
    return y

def reel40(video='../out/reel40_raw.mp4', out='../out/REEL-2026-12-07.mp4'):
    """Personal trainers POV 21:40, Hanukkah night 4. ELECTRO-HOUSE 124 bpm, D minor (Dm | Bb | F | C).
    Frame 0: groove already running but MUFFLED (low-passed, 'late night, scrolling'): four-on-floor kick, offbeat bass, pluck arp.
    Beats 6-8 camera push = riser + snare roll, filter opens; half-beat cut 7.5; TAP on beat 8 = the DROP (supersaw chords,
    clap, open hats, full bass). Beat 9 message bubble = send; beat 11 notification card = chime + synth stab;
    beat 13 new headline; half-beat cut 16.5, END card on beat 17 (impact + crash), groove continues lighter under the number."""
    B = 60 / 124; g = lambda b: b * B; secs = g(17) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    DROP, END = 8, 17
    cut = lambda b: (7.5 <= b < 8) or (16.5 <= b < 17)
    prog = [(38, [62, 65, 69]), (34, [62, 65, 70]), (41, [60, 65, 69]), (36, [60, 64, 67])]  # Dm Bb F C (2 beats each)
    pre, post = {}, {}
    # --- kick + hats + clap
    for i in range(NB * 4):
        b = i / 4
        if cut(b): continue
        if i % 4 == 0:
            M.add('drums', g(b), kick(.4, 52), .95 if b >= DROP else .8); M.kicks.append(g(b))
        if i % 4 == 2: M.add('hats', g(b), hat(b >= DROP), .16 if b >= DROP else .14, .2)
        elif b >= DROP and i % 2 == 1: M.add('hats', g(b), hat(), .06, -.2)
        if b >= DROP and i % 8 == 4: M.add('drums', g(b), clap(), .55, .05)
    # --- offbeat bass (synth: saw through lpf) ; sub from the drop
    for i in range(NB * 2):
        b = i / 2
        if cut(b) or i % 2 == 0: continue
        root = prog[int(b // 2) % 4][0]
        d = .45 * B; x = lpf(saw(mtof(root), d), 900 if b < DROP else 1600) * np.exp(-T(d) * 5) * .55
        M.add('bass', g(b), x, 1.0)
        if b >= DROP: M.add('bass', g(b), np.sin(2 * np.pi * mtof(root - 12) * T(d)) * np.exp(-T(d) * 4) * .5, 1.0)
    # --- pluck arp 16ths (soundfont: GM 'Pizzicato'?? -> use synth pluck)
    arp_pat = [0, 1, 2, 1]
    for i in range(NB * 4):
        b = i / 4
        if cut(b): continue
        ch = prog[int(b // 2) % 4][1]; m = ch[arp_pat[i % 4]] + (12 if (i // 4) % 2 else 0)
        M.add('arp', g(b), pluck(m, .25), .32, .35 if i % 2 else -.35)
    # --- drop: supersaw stabs (offbeat 8ths) from the drop
    for i in range(NB * 2):
        b = i / 2
        if b < DROP or cut(b): continue
        ch = prog[int(b // 2) % 4][1]
        if i % 2 == 1 or b in (DROP, 11, END):
            M.add('saw', g(b), supersaw([m + 12 for m in ch], .32 * B if b not in (DROP, END) else 1.2 * B, 3800), .42 if b < END else .28)
    # snare roll + riser into the drop
    for k in range(8): M.add('drums', g(6 + k * .25), snare(), .18 + k * .05)
    for k in range(4): M.add('drums', g(7 + k * .125), snare(), .4)
    M.add('drums', g(DROP), crash(), .15, -.15); M.add('drums', g(END), crash(), .12, .15)
    # notification: soundfont bell motif (celesta 8) on beat 11
    M.bus['bell'] = sf_part([(g(11), 81, .5 * B, 100), (g(11.5), 86, .8 * B, 100), (g(13), 74, .5 * B, 70)], secs, 0, 8, gain=-4, rev=40) * .45
    # muffle everything musical before the drop (late-night scroll), sweep open during the push
    for k in ('bass', 'arp', 'hats'):
        M.bus[k] = sweep_lpf(M.bus[k], g(6), g(7.5), 700, 9000, secs)
    env = np.interp(np.arange(M.N) / SR, [0, g(6), g(7.5), g(8)], [.5, .55, .85, 1.0])[:, None]
    for k in M.bus: M.bus[k] = M.bus[k] * env
    sc = M.sidechain(.5)
    for k in ('bass', 'arp', 'saw'):
        if k in M.bus: M.bus[k] = M.bus[k] * (0.5 + 0.5 * sc)
    fx = [(0.0, 'whoosh', .18, -.2, {'d': .3}), (g(6), 'whoosh', .3, 0, {'d': .5}), (g(DROP), 'riser', .3, 0, {'d': 1.0}),
          (g(DROP) - .03, 'tap', .7, -.3), (g(DROP), 'haptic', .25, -.3), (g(9), 'send', .45, -.3), (g(11), 'notify', .35, .4),
          (g(13), 'line', .25, .3), (g(END), 'impact', .4, 0), (g(END) + .45, 'digits', .28, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)

if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('40', 'all'): print(reel40())
    if w in ('41', 'all'): print(reel41())
