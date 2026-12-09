"""Scores for the 09.12 reels (music3). python3 score_0912.py [42|43|all]"""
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


def reel42(video='../out/reel42_raw.mp4', out='../out/REEL-2026-12-09.mp4'):
    """Cosmeticians, 'אינסטגרם זה לא אתר'. TROPICAL HOUSE 104 bpm, F major (F | Dm | Bb | C).
    Beats 0-5.5 (profile grid + 3 questions): sparse, filtered: shaker 16ths, half-time soft kick, muted offbeat pluck chords;
    each question bubble (beats 1/2/3) = a RISING 3-note steel-drum figure (a question). Half-beat stop 5.5.
    DROP on 6 = the phone flips to the site: four-on-floor, claps, offbeat bass, bright plucks, pan-flute hook;
    answers (6.5/7/7.5) = the same steel-drum figure FALLING (answered). Snare roll 9-10 into the TAP on 10 (send on 10.5),
    groove thins during 11-12 (release), back full on 12 (new headline). Half-beat cut 14.5, END card on 15 (impact, crash)."""
    B = 60 / 104; g = lambda b: b * B; END = 15; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    DROP = 6; cut = lambda b: (5.5 <= b < 6) or (14.5 <= b < 15)
    prog = [(41, [65, 69, 72]), (38, [62, 65, 69]), (34, [62, 65, 70]), (36, [64, 67, 72])]
    ch = lambda b: prog[int(b // 2) % 4]
    # shaker 16ths throughout
    for i in range(NB * 4):
        b = i / 4
        if cut(b): continue
        M.add('perc', g(b) + (.01 if i % 2 else 0), hat(), (.055 if i % 2 else .03) * (1 if b >= DROP else .9), .35)
    # kick: half-time before drop, four-on-floor after (lighter during release 11-12)
    for i in range(NB):
        b = float(i)
        if cut(b): continue
        if b < DROP and i % 2: continue
        gk = .55 if b < DROP else (.62 if 11 <= b < 12 else .92)
        if b >= END: gk = .7
        M.add('drums', g(b), kick(.38, 54), gk); M.kicks.append(g(b))
    # clap on 2 & 4 after the drop
    for i in range(DROP, NB):
        if i % 2 == 1 and not cut(i) and not (11 <= i < 12): M.add('drums', g(i), clap(), .3 if i < END else .22, .05)
    # offbeat bass after the drop (sub + saw body)
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b) or i % 2 == 0: continue
        r = ch(b)[0]; d = .42 * B
        x = lpf(saw(mtof(r + 12), d), 1100) * np.exp(-T(d) * 5) * .4 + np.sin(2 * np.pi * mtof(r) * T(d)) * np.exp(-T(d) * 3) * .55
        M.add('bass', g(b), x, .9 if b < END else .65)
    # plucked chords on offbeats: muted before the drop, bright after
    for i in range(NB * 2):
        b = i / 2
        if cut(b) or i % 2 == 0: continue
        for j, m in enumerate(ch(b)[1]): M.add('pluck', g(b) + j * .006, pluck(m + 12, .3), .2, (-.4, 0, .4)[j])
    M.bus['pluck'] = sweep_lpf(M.bus['pluck'], g(5), g(6), 900, 6500)
    M.bus['perc'] = lpf(M.bus['perc'], 10000)
    # steel drum: question figures (rising) on 1/2/3, answers (falling) on 6.5/7/7.5, small fills after
    sd = []
    for qb, base in ((1, 72), (2, 74), (3, 77)):
        sd += [(g(qb), base, .25 * B, 92), (g(qb + .25), base + 2, .25 * B, 96), (g(qb + .5), base + 5, .6 * B, 104)]
    for ab, base in ((6.5, 84), (7, 81), (7.5, 79)):
        sd += [(g(ab), base, .22 * B, 100), (g(ab + .17), base - 3, .22 * B, 96), (g(ab + .34), base - 5, .4 * B, 92)]
    sd += [(g(12 + k * .5), m, .3 * B, 86) for k, m in enumerate([77, 79, 81, 84, 81, 79])]
    sd += [(g(END), 77, 1.2 * B, 96), (g(END), 81, 1.2 * B, 90), (g(END), 84, 1.2 * B, 90)]
    M.bus['steel'] = sf_part(sd, secs, 0, 114, gain=-2, rev=45) * .7
    # pan-flute hook after the drop (beats 8-14), answered lightly under the end card
    hook = [(0, 77, .5), (.5, 76, .5), (1, 74, 1), (2, 72, .5), (2.5, 74, .5), (3, 77, 1.4)]
    fl = []
    for start in (8, 12):
        for o, m, d in hook:
            b = start + o
            if not cut(b) and b < END - .5: fl.append((g(b), m, d * B, 84))
    fl += [(g(END + 1 + o), m, d * B, 60) for o, m, d in hook[:3]]
    M.bus['flute'] = sf_part(fl, secs, 0, 75, gain=-3, rev=50) * .45
    # snare roll into the tap, riser into the drop
    for k in range(8): M.add('drums', g(9 + k * .125), snare(), .1 + k * .035)
    M.add('drums', g(DROP), crash(), .06, -.2); M.add('drums', g(END), crash(), .06, .15)
    # before the drop: everything a bit quieter
    env = np.interp(np.arange(M.N) / SR, [0, g(5.4), g(6)], [.62, .7, 1.0])[:, None]
    for k in M.bus: M.bus[k] = M.bus[k] * env
    sc = M.sidechain(.45)
    for k in ('bass', 'pluck', 'flute'): M.bus[k] = M.bus[k] * (0.55 + 0.45 * sc)
    fx = [(0.0, 'whoosh', .15, 0, {'d': .3}), (g(1), 'pop', .2, .5), (g(2), 'pop', .2, -.5), (g(3), 'pop', .2, .5),
          (g(DROP), 'riser', .22, 0, {'d': .9}), (g(DROP), 'whoosh', .32, 0, {'up': True, 'd': .45}),
          (g(8), 'whoosh', .2, 0, {'d': .5}), (g(10) - .03, 'tap', .7, -.1), (g(10), 'haptic', .22, -.1), (g(10.5), 'send', .42, 0),
          (g(12), 'line', .22, .3), (g(END), 'impact', .38, 0), (g(END) + .45, 'digits', .26, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def guitar_chord(notes, d, drive=4.0, cutoff=3200):
    """overdriven power chord (synth: detuned saws -> tanh -> cab lpf)"""
    t = T(d); x = np.zeros(len(t))
    for m in notes:
        for det in (-.06, .06): x += saw(mtof(m) * 2 ** (det / 12), d)
    x = np.tanh(x * drive) * .5
    x = lpf(hpf(x, 90), cutoff, 4) * np.minimum(1, t / .004) * np.exp(-t * .9)
    x[-300:] *= np.linspace(1, 0, 300); return st(x, .012)


def reel43(video='../out/reel43_raw.mp4', out='../out/REEL2-2026-12-09.mp4'):
    """Garages old->new, Hanukkah night 6. 112 bpm. OLD (beats 0-5.5): dusty LO-FI in E minor - muffled mono Rhodes 9th chords,
    lazy half-time boom-bap, vinyl crackle; each ring (2/3/4) = a dull detuned Rhodes 'clunk'. TAPE-STOP 5.5->6.
    DROP on 6 (laser wipe, phone rises) = garage ROCK: overdriven power chords in 8ths (Em | C | G | D), live kit (kick/snare/hats),
    picked bass; dolly 8-9.25 = guitars ring out over a tom fill; TAP on 10 = full stop stab + tap, bubble 10.5 = send, groove back;
    new headline 11.5 = crash; half-beat cut 14.5, END card on 15 = big ringing chord + crash, then palm-muted 8ths under the number."""
    B = 60 / 112; g = lambda b: b * B; END = 15; DROP = 6; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (14.5 <= b < 15) or (9.75 <= b < 10)
    # ---------- OLD: lo-fi ----------
    lo = Mix(secs)
    rh = []
    for b, ch in ((0, [52, 55, 59, 62, 66]), (2, [48, 52, 55, 59, 62]), (4, [52, 55, 59, 62, 66])):
        rh += [(g(b) + j * .02, m, 1.9 * B, 70) for j, m in enumerate(ch)]
    rh += [(g(b), m, .4 * B, 82) for b in (2, 3, 4) for m in (40, 47)]  # ring 'clunks'
    lo.bus['rh'] = sf_part(rh, secs, 0, 4, gain=-3, rev=25) * .8
    for b in (0, 1.75, 2.5, 4, 5.25):
        lo.add('dr', g(b), kick(.4, 48), .75)
    for b in (1, 3, 5): lo.add('dr', g(b), snare(), .35)
    for i in range(0, 22): lo.add('dr', g(i * .5) + (.03 if i % 2 else 0), hat(), .05)
    y = sum(lo.bus.values()); y = lpf(y, 1300, 2); y = np.repeat(y.mean(1, keepdims=True), 2, 1)
    wob = 1 + .004 * np.sin(2 * np.pi * .6 * np.arange(len(y)) / SR)  # tape wow (amplitude proxy)
    y = y * wob[:, None]; y[int(g(DROP) * SR):] = 0
    y = tape_stop(y, g(5.5), g(DROP))
    M.bus['lofi'] = y * .9 + vinyl(secs) * np.r_[np.ones(int(g(DROP) * SR)), np.zeros(M.N - int(g(DROP) * SR))][:, None]
    # ---------- NEW: rock ----------
    prog = [(40, [40, 47, 52]), (36, [36, 43, 48]), (43, [43, 50, 55]), (38, [38, 45, 50])]
    ch = lambda b: prog[int((b - DROP) // 2) % 4]
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b) or (8.75 <= b < 9.75) and i % 2: continue
        if b >= END:
            if b == END: M.add('gtr', g(b), guitar_chord([m + 12 for m in ch(b)[1]], 3.2 * B), .5, 0); continue
            M.add('gtr', g(b), guitar_chord([m + 12 for m in ch(b)[1][:2]], .3 * B, 3.0, 1800), .22, (-.5, .5)[i % 2]); continue
        ring = b in (8, 8.5) or b == 10
        d = (1.9 if ring else .45) * B
        M.add('gtr', g(b), guitar_chord([m + 12 for m in ch(b)[1]], d), .34, -.45)
        M.add('gtr', g(b) + .012, guitar_chord([m + 12 for m in ch(b)[1]], d, 3.6, 2800), .3, .45)
    # kit
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b): continue
        lite = b >= END
        if (b % 2 == 0) or (b % 2 == 1.5): M.add('drums', g(b), kick(.4, 50), .8 if not lite else .55); M.kicks.append(g(b))
        if b % 2 == 1 and not (8.75 <= b < 9.75): M.add('drums', g(b), snare(), .5 if not lite else .32)
        M.add('drums', g(b), hat(b % 1 == .5 and not lite), .09, .3)
    for k in range(6): M.add('drums', g(8.75 + k * .17), snare(), .2 + k * .05, -.3 + k * .12)  # fill during the dolly
    for b in (DROP, 11.5, END): M.add('drums', g(b), crash(), .07, .2)
    # bass: picked 8ths on roots
    for i in range(DROP * 2, NB * 2):
        b = i / 2
        if cut(b): continue
        r = ch(b)[0]; d = .44 * B
        x = lpf(saw(mtof(r), d), 700) * np.exp(-T(d) * 3) * .5 + np.sin(2 * np.pi * mtof(r) * T(d)) * np.exp(-T(d) * 3) * .4
        M.add('bass', g(b), x, .85 if b < END else .55)
    sc = M.sidechain(.25)
    M.bus['gtr'] = M.bus['gtr'] * (0.75 + 0.25 * sc)
    fx = [(0.0, 'whoosh', .12, 0, {'d': .3}), (g(2), 'marker', .16, .2), (g(3), 'marker', .16, -.2), (g(4), 'marker', .16, 0),
          (g(DROP), 'laser', .3, 0, {'d': .45}), (g(DROP) + .1, 'whoosh', .25, -.4, {'up': True, 'd': .4}),
          (g(8), 'whoosh', .2, 0, {'low': True, 'd': .6}), (g(10) - .03, 'tap', .7, 0), (g(10), 'haptic', .2, 0), (g(10.5), 'send', .42, 0),
          (g(END), 'impact', .35, 0), (g(END) + .45, 'digits', .26, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('42', 'all'): print(reel42())
    if w in ('43', 'all'): print(reel43())
