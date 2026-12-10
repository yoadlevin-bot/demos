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


def dum(d=.35):
    t = T(d); f = 70 + 60 * np.exp(-t * 25); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    y[:200] += rng.standard_normal(200) * np.linspace(.3, 0, 200); return y * .9
def tek():
    d = .08; t = T(d); return (bpf(rng.standard_normal(len(t)), 2500, 7000) * .8 + np.sin(2 * np.pi * 900 * t) * .4) * np.exp(-t * 70) * .6


def reel45(video='../out/reel45_raw.mp4', out='../out/REEL2-2026-12-10.mp4'):
    """Mortgage advisors, Hanukkah night 7, hanukkiah of glass strips. KLEZMER-POP 116 bpm, D freygish (D Eb F# G A Bb C).
    Beat 0: shamash already lit = solo clarinet pickup over a soft frame-drum heartbeat.
    Candles 1..7 light on beats 1..7: each candle plays the NEXT NOTE of the freygish scale (celesta + clarinet, rising D..C)
    and adds ONE instrument: 1 doumbek, 2 pizzicato bass, 3 accordion off-beats, 4 tambourine, 5 clarinet answer, 6 claps, 7 violin.
    Beat 8: the dashed 8th candle = a held high D 'question', snare roll 8.5-9.5, half-beat stop 9.5, DROP on 10 (strips merge):
    four-on-floor + oom-pah accordion + pizz bass + clarinet hook (D | Gm | Cm | D). Click on 14 = stop stab, chat card 14.5 = send +
    clarinet trill, new headline 15, half-beat cut 17.5, END card on 18: D major chord + crash, groove lighter under the number."""
    B = 60 / 116; g = lambda b: b * B; END = 18; DROP = 10; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (9.5 <= b < 10) or (17.5 <= b < 18) or (13.75 <= b < 14)
    scale = [62, 63, 66, 67, 69, 70, 72]  # D Eb F# G A Bb C
    # heartbeat frame drum 0..DROP (quiet)
    for b in range(0, DROP):
        if cut(b): continue
        M.add('perc', g(b), dum(), .55 if b < 8 else .4, 0)
    # candle notes (celesta GM 8) + clarinet doubling
    cel = [(g(c), scale[c - 1] + 12, 1.0 * B, 100) for c in range(1, 8)] + [(g(8), 86, 2.0 * B, 92)]
    cel += [(g(END), m, 2 * B, 96) for m in (74, 78, 81, 86)]
    M.bus['cel'] = sf_part(cel, secs, 0, 8, gain=-2, rev=55) * 2.0
    cl_notes = [(0, 57, .25), (.25, 62, .25), (.5, 63, .5)]  # pickup at frame 0
    cla = [(g(b), m, d * B, 96) for b, m, d in cl_notes]
    cla += [(g(c), scale[c - 1], .9 * B, 84) for c in range(5, 8)]  # 5: clarinet answers on its own candles
    hook = [(0, 74, .5), (.5, 75, .25), (.75, 74, .25), (1, 72, .5), (1.5, 70, .5), (2, 69, 1), (3, 70, .5), (3.5, 69, .5),
            (4, 67, .5), (4.5, 66, .5), (5, 63, .5), (5.5, 66, .5), (6, 62, 1.5)]
    for o, m, d in hook:
        b = DROP + o
        if not cut(b): cla.append((g(b), m, d * B * .95, 100))
    for o, m, d in hook[:9]:
        b = 15 + o * .5
        if b < END - .5 and not cut(b): cla.append((g(b), m + 12 if m < 70 else m, d * B * .5, 90))
    cla += [(g(14.5) + k * .06, (74, 75)[k % 2], .06, 92) for k in range(8)]  # trill on the chat card
    M.bus['clar'] = sf_part(cla, secs, 0, 71, gain=-2, rev=40) * 1.2
    # chord per beat-pair after drop: D | Gm | Cm | D
    prog = [(38, [62, 66, 69]), (43, [62, 67, 70]), (36, [60, 63, 67]), (38, [62, 66, 69])]
    pre = (38, [62, 66, 69])
    ch = lambda b: prog[int((b - DROP) // 2) % 4] if b >= DROP else pre
    # 1 doumbek pattern from candle 1 (dum on beat, tek on offbeats)
    for i in range(2, NB * 2):
        b = i / 2
        if cut(b) or b >= secs / B: continue
        lite = b >= END
        if b % 1 == .5: M.add('perc', g(b), tek(), .5 if not lite else .3, .25)
        elif b >= DROP: pass
    # 2 pizzicato bass (GM 45) from candle 2
    pz = []
    for i in range(4, NB * 2):
        b = i / 2
        if cut(b): continue
        if b < DROP and b % 1: continue
        r = ch(b)[0]; m = r if (b % 1 == 0) else r + 7
        pz.append((g(b), m, .4 * B, 100 if b < END else 80))
    M.bus['pizz'] = sf_part(pz, secs, 0, 45, gain=-2, rev=30) * .75
    # 3 accordion off-beats (GM 21) from candle 3; after drop oom-pah
    ac = []
    for i in range(6, NB * 2):
        b = i / 2
        if cut(b) or b % 1 == 0: continue
        ac += [(g(b), m, .35 * B, 84 if b < DROP else 96) for m in ch(b)[1]]
    ac += [(g(14), m, .9 * B, 110) for m in (62, 66, 69, 74)]
    M.bus['acc'] = sf_part(ac, secs, 0, 21, gain=-3, rev=35) * 2.2
    # 4 tambourine 8ths from candle 4
    for i in range(8, NB * 2):
        b = i / 2
        if cut(b): continue
        M.add('perc', g(b) + (.012 if b % 1 else 0), hat(b % 1 == .5), .14 if b < END else .08, -.35)
    # 6 claps on 2 and 4 from candle 6
    for i in range(6, NB):
        if i % 2 == 0 and not cut(i): M.add('drums', g(i), clap(), .32 if i < END else .2, .05)
    # 7 violin pad from candle 7 (GM 40 / 48 strings)
    vi = [(g(7), m, 3 * B, 70) for m in (62, 69, 74)] + [(g(DROP + k * 2), m, 2 * B, 74) for k in range(4) for m in [x + 12 for x in prog[k][1]]]
    M.bus['vio'] = sf_part(vi, secs, 0, 48, gain=-4, rev=60) * .9
    # drop: four-on-floor kick
    for i in range(DROP, NB):
        if cut(i): continue
        M.add('drums', g(i), kick(.4, 52), .7 if i < END else .45); M.kicks.append(g(i))
    for k in range(8): M.add('drums', g(8.5 + k * .125), snare(), .08 + k * .03, (-.3, .3)[k % 2])
    for b in (DROP, END): M.add('drums', g(b), crash(), .06, .15)
    sc = M.sidechain(.35)
    for k in ('pizz', 'acc', 'vio'): M.bus[k] = M.bus[k] * (0.65 + 0.35 * sc)
    fx = [(g(DROP), 'riser', .2, 0, {'d': .8}), (g(DROP), 'whoosh', .28, 0, {'up': True, 'd': .45}),
          (g(12), 'whoosh', .14, .3, {'d': .4}), (g(14) - .02, 'tap', .6, .3), (g(14.5), 'send', .4, -.3),
          (g(END), 'impact', .34, 0), (g(END) + .45, 'digits', .26, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('44', 'all'): print(reel44())
    if w in ('45', 'all'): print(reel45())
