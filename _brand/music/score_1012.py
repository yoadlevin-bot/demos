"""Scores for the 10.12 reels (music3). python3 score_1012.py [44|45|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def ping(m, d=.9):
    """sonar ping: sine + soft 2nd partial, quick attack, long tail"""
    t = T(d); f = mtof(m)
    y = (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 5) * np.minimum(1, t / .003)
    return y * .5


def echo(x, dt, fb=.35, n=4, pan=.5):
    y = st(x) if x.ndim == 1 else x.copy(); out = np.zeros((len(y) + int(dt * SR * n), 2)); out[:len(y)] += y
    for k in range(1, n + 1):
        o = int(dt * SR * k); s = y * fb ** k
        if k % 2: s = np.stack([s[:, 0] * (1 - pan), s[:, 1]], 1)
        else: s = np.stack([s[:, 0], s[:, 1] * (1 - pan)], 1)
        out[o:o + len(y)] += lpf(s, 3500)
    return out


def reel44(video='../out/reel44_raw.mp4', out='../out/REEL-2026-12-10.mp4'):
    """Physiotherapists, 'הכפתור'. UK GARAGE 2-STEP 130 bpm, G minor (Gm9 | Ebmaj7 | Cm9 | D7sus4->D7).
    Beats 0-4 (macro on the WA button, sonar rings on every beat): heartbeat sub kick on each beat + a tuned sonar PING (G) with
    ping-pong echo per beat + a filtered organ pad. DROP on 4 = the camera pulls back: swung 2-step kick/snare, shuffled hats,
    organ stabs on the off-steps, sub bass. Push 12-14: snare roll + riser, half-beat stop 13.5, TAP on 14 (tap + organ stab),
    groove back lighter at 14.5 (chat), message on 15 = send + rising ping, new headline 16, half-beat cut 19.5, END card on 20."""
    B = 60 / 130; g = lambda b: b * B; END = 20; DROP = 4; TAP = 14; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    sw = lambda step: (step // 2) * .5 + (.29 if step % 2 else 0)  # swung 16ths: step -> beats within bar (16 steps = 4 beats)
    cut = lambda b: (13.5 <= b < 14) or (19.5 <= b < 20)
    prog = [(43, [58, 62, 65, 69]), (39, [55, 58, 62, 67]), (36, [55, 58, 62, 63]), (38, [57, 60, 62, 67])]
    ch = lambda b: prog[int((b - DROP) // 4) % 4] if b >= DROP else prog[0]
    # ---- intro: heartbeat + sonar ping + organ pad ----
    for b in range(0, DROP):
        M.add('drums', g(b), kick(.45, 44), .38); M.add('drums', g(b) + .16, kick(.3, 48), .2)
        M.add('ping', g(b), echo(ping(79 + (0, 0, 2, 5)[b]), B * .75, .38, 4), 1.3, 0)
    pad = [(0, m, g(DROP) - .05, 58) for m in (55, 58, 62, 65, 69)]
    M.bus['pad'] = lpf(sf_part(pad, secs, 0, 19, gain=-4, rev=60), 1400) * 1.2
    # ---- groove ----
    for bar in range(1, NB // 4 + 2):
        for step in range(16):
            b = bar * 4 + sw(step)
            if b < DROP or b >= secs / B or cut(b): continue
            lite = (14.5 <= b < 16) or b >= END
            if 12 <= b < 13.5 and step not in (0, 4, 8, 12): continue  # push: thinner
            if step in (0, 10): M.add('drums', g(b), kick(.4, 50), .6 if not lite else .4); M.kicks.append(g(b))
            if step in (4, 12): M.add('drums', g(b), clap(), .36 if not lite else .24, .05); M.add('drums', g(b), snare(), .16)
            if step % 2 == 0: M.add('perc', g(b), hat(step % 4 == 2), .22 if step % 4 == 2 else .15, .3)
            elif step in (3, 7, 11, 15): M.add('perc', g(b), hat(), .045, -.3)
    # organ stabs via soundfont
    stabs = []
    for bar in range(1, NB // 4 + 2):
        for step in (3, 6, 11):
            b = bar * 4 + sw(step)
            if b < DROP or cut(b) or (12 <= b < 14) or b >= secs / B - .5: continue
            v = 92 if b < END else 70
            stabs += [(g(b), m, .2 * B, v) for m in ch(b)[1]]
    stabs += [(g(TAP), m, .5 * B, 108) for m in (55, 58, 62, 65, 69)]
    stabs += [(g(END), m, 1.6 * B, 104) for m in (55, 58, 62, 65, 69, 74)]
    M.bus['organ'] = sf_part(stabs, secs, 0, 17, gain=-2, rev=35) * 2.6
    # sub bass: 2-step pattern on roots with octave skip
    for bar in range(1, NB // 4 + 2):
        for step, oc, dur in ((0, 0, .9), (7, 12, .3), (10, 0, .7)):
            b = bar * 4 + sw(step)
            if b < DROP or cut(b) or b >= secs / B or (12 <= b < 13.5 and step != 0): continue
            r = ch(b)[0] + oc; d = dur * B
            x = np.sin(2 * np.pi * mtof(r) * T(d)) * np.minimum(1, T(d) / .004) * np.exp(-T(d) * 2.5)
            x = np.tanh(x * 1.8) * .55; x[-300:] *= np.linspace(1, 0, 300)
            M.add('bass', g(b), x, .6 if b < END else .4)
    # push: snare roll + crash on drop / end
    for k in range(12): M.add('drums', g(12 + k * .125), snare(), .07 + k * .022, (-.3, .3)[k % 2])
    for b in (DROP, END): M.add('drums', g(b), crash(), .06, .15)
    # message: rising pings
    for k, m in enumerate((79, 83, 86)): M.add('ping', g(15) + k * .07, ping(m, .5), .8, .3)
    env = np.interp(np.arange(M.N) / SR, [0, g(DROP) - .02, g(DROP)], [.8, .85, 1.0])[:, None]
    for k in M.bus: M.bus[k] = M.bus[k] * env
    sc = M.sidechain(.45)
    for k in ('bass', 'organ'): M.bus[k] = M.bus[k] * (0.6 + 0.4 * sc)
    fx = [(g(DROP), 'riser', .2, 0, {'d': .8}), (g(DROP), 'whoosh', .32, 0, {'low': True, 'd': .6}),
          (g(12), 'whoosh', .2, 0, {'up': True, 'd': .5}), (g(TAP) - .03, 'tap', .7, 0), (g(TAP), 'haptic', .22, 0),
          (g(15), 'send', .42, .2), (g(END), 'impact', .36, 0), (g(END) + .45, 'digits', .26, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('44', 'all'): print(reel44())
    if w in ('45', 'all'): print(reel45())
