"""Scores for the 02.01.2027 reels (music3). python3 score_0201.py [76|77] [--dump]"""
import sys, numpy as np
sys.path.insert(0, '/home/claude/demos/_brand/music')
from music3 import *

OUT = '/home/claude/demos/out'


def dump(M):
    for k, v in M.bus.items(): print(k, round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), 1))


def reel76(video=OUT + '/reel76_raw.mp4', out=OUT + '/REEL-2027-01-02.mp4'):
    """Realtors, dark map: 3 competitor pins drop, our grey pin, push in, pin label morphs into the phone.
    DEEP / MELODIC HOUSE 122 bpm, C# minor (C#m9 | Amaj7 | E | B, 2 beats each).
    PRE 0–7.5 = night-drive intro: warm pad (GM 89) low-passed, soft rim 8ths, shaker 16ths; typing = key ticks;
    each competitor pin (0.25, 0.75, 1.25) = one bright pluck note (rising G#–B–C#), OUR pin (1.75) = a low, muted D (out of the chord, 'something is off');
    push 4–7.5 = pad filter opens + kick heartbeat on 1/3 + riser; half-beat silence 7.5; DROP 8 (morph) = four-on-floor, offbeat open hats,
    clap 2&4, rolling sub bass in 16ths-off, pluck arp (C# minor 8ths), marimba (GM 12) hook; scroll 10–11.5 = filter shimmer;
    TAP 13 = pluck chord + clap; message 13.75 = marimba high C#; cut 16.5; END 17 = big C#m9 pad + bell."""
    B = 60 / 122; g = lambda b: b * B; END = 17; DROP = 8; secs = g(END) + 3.3; M = Mix(secs)
    cut = lambda b: (7.5 <= b < 8) or (16.5 <= b < 17)
    P = [(37, [56, 59, 63, 64, 68]), (33, [57, 61, 64, 68]), (40, [56, 59, 64, 68]), (35, [54, 59, 63, 66])]
    ch = lambda b: P[int(b // 2) % 4]
    top = END + 6
    # pad
    pd = []
    for b0 in range(0, top, 2):
        r, c = ch(b0)
        if cut(b0): continue
        pd += [(g(b0), m, 2 * B * .98, 70 if b0 < DROP else 80) for m in c]
    pad = sf_part(pd, secs, 0, 89, gain=-2, rev=60)
    n = M.N; t = np.arange(n) / SR
    fc = np.where(t < g(4), 900, np.where(t < g(7.5), 900 + 9000 * ((t - g(4)) / (g(7.5) - g(4))) ** 2, 16000))
    pl = np.zeros_like(pad)
    for i in range(0, n, 2048):
        seg = pad[max(0, i - 4096):i + 2048]; pl[i:i + 2048] = lpf(seg, float(fc[i]))[-len(pad[i:i + 2048]):]
    M.bus['pad'] = pl
    # drums
    for i in range(0, int(top * 4)):
        b = i / 4; bb = b % 4
        if cut(b): continue
        lite = b >= END
        if b < 4:
            if b % .5 == 0: M.add('drums', g(b), rim(), .1 if b % 1 else .16, .3 if b % 1 else -.2)
            M.add('drums', g(b), hat(), .025, .4)
        elif b < DROP:
            if bb in (0, 2): M.add('drums', g(b), kick(.4, 48), .55); M.kicks.append(g(b))
            if b % .5 == 0: M.add('drums', g(b), rim(), .12, .3)
            M.add('drums', g(b), hat(), .03, .4)
        else:
            if b % 1 == 0: M.add('drums', g(b), kick(.45, 46), .7 if lite else .95); M.kicks.append(g(b))
            if b % 1 == .5: M.add('drums', g(b), hat(True), .05 if lite else .09, .25)
            if bb in (1, 3): M.add('drums', g(b), clap(), .3 if lite else .55)
            M.add('drums', g(b), hat(), .025 if lite else .045, -.35)
    for k in range(8): M.add('drums', g(6.5 + k * .125), snare(), .04 + k * .035, -.2 + k * .06)
    for b in (DROP, 12, END): M.add('drums', g(b), crash(), .09, .2)
    # sub bass (offbeat 8ths after the drop)
    bs = []
    for b in np.arange(DROP, top, .5):
        if cut(b) or b % 1 == 0: continue
        r, c = ch(b); bs.append((g(b), r + 12, .22, 104 if b < END else 80))
    M.bus['bass'] = sf_part(bs, secs, 0, 38, gain=-2, rev=10)
    # plucks: pins + arp after the drop
    pk = [(g(.25), 68, .5, 100), (g(.75), 71, .5, 100), (g(1.25), 73, .6, 104), (g(1.75), 62, .9, 90)]
    arp_i = [0, 2, 3, 1, 4, 2, 3, 1]
    for j, b in enumerate(np.arange(DROP, top, .5)):
        if cut(b): continue
        r, c = ch(b); m = c[arp_i[j % 8] % len(c)] + 12
        pk.append((g(b), m, .25, 86 if b < END else 64))
    for m in ch(13)[1]: pk.append((g(13), m + 12, .5, 110))
    M.bus['pluck'] = sf_part(pk, secs, 0, 5, gain=-2, rev=45)
    hk = [(8, 80, .5), (9, 78, .5), (9.5, 76, .5), (10, 75, 1), (12, 80, .5), (12.5, 83, .5), (13.75, 85, .8), (14, 80, .5), (15, 78, .5), (15.5, 76, .5), (16, 75, .45)]
    hk += [(END, 80, 1), (END + .25, 85, 1.2)]
    M.bus['mar'] = sf_part([(g(b), m, d * B * 1.2, 104) for b, m, d in hk], secs, 0, 12, gain=-2, rev=45)
    M.bus['bell'] = sf_part([(g(END), 85, 1.6, 96), (g(END) + .1, 92, 1.4, 86)], secs, 0, 14, gain=-3, rev=60)
    G = dict(pad=1.1, drums=1.05, bass=1.3, pluck=3.2, mar=1.7, bell=1.6)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.45)
    for k in ('bass', 'pad', 'pluck'): M.bus[k] = M.bus[k] * (0.7 + 0.3 * sc)
    fx = [(g(.25), 'tick', .12, .3), (g(.75), 'tick', .12, -.3), (g(1.25), 'tick', .12, .3), (g(1.75), 'pop', .2, 0),
          (g(7.5), 'riser', .16, 0), (g(DROP), 'whoosh', .12, 0, {'d': .45}), (g(DROP), 'impact', .15, 0),
          (g(13) - .03, 'tap', .7, 0), (g(13), 'haptic', .2, 0), (g(13.75), 'send', .3, .3), (g(END), 'impact', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


def reel77(video=OUT + '/reel77_raw.mp4', out=OUT + '/REEL2-2027-01-02.mp4'):
    """Dental clinics, one phone FLIPS from the 2013 site to the new one. 100 bpm.
    OLD 0–4.5 = dusty LO-FI in B minor (Bm9 | Gmaj7): mono muffled Rhodes (GM 4) through LPF 800 + wow, lazy boom-bap, vinyl crackle;
    each mistake callout (beats .35, 1, 1.75) = a low muted Rhodes 'clunk' (B1+C2 rub) + tick; TAPE-STOP 4.5→5.5, half-beat silence 5.5;
    DROP 6 on the FLIP = FUTURE BASS in D major (D | A | Bm | G): half-time drums (kick 1 & 2.75, big clap+snare on 3), pumping supersaw chords
    (sidechain .6), sub 808 roots, 'vocal chop' hook on GM 54 (synth voice) + glockenspiel sparkle when the glare passes (7);
    scroll 8–9.5 = snare 16ths build; TAP 11 = supersaw stab + clap; message 11.75 = glock; cut 13.5; END 14 = big D add9 chord + bell."""
    B = 60 / 100; g = lambda b: b * B; END = 14; DROP = 6; secs = g(END) + 3.3; M = Mix(secs)
    cut = lambda b: (5.5 <= b < 6) or (13.5 <= b < 14)
    top = END + 6
    # ---- OLD lo-fi
    rh = []
    for b0 in (0, 2, 4):
        c = [47, 57, 62, 64, 69] if (b0 // 2) % 2 == 0 else [43, 54, 59, 62, 66]
        rh += [(g(b0) + k * .02, m, 2 * B * .95, 78) for k, m in enumerate(c)]
    for b in (.35, 1, 1.75): rh += [(g(b), 35, .5, 112), (g(b) + .01, 36, .5, 100)]
    old = sf_part(rh, secs, 0, 4, gain=-2, rev=30)
    old = lpf(old, 800); old = np.repeat(old.mean(1, keepdims=True), 2, 1)
    wob = 1 + .004 * np.sin(2 * np.pi * .8 * np.arange(M.N) / SR)
    idx = np.clip(np.cumsum(wob) - 1, 0, M.N - 1); old = np.stack([np.interp(idx, np.arange(M.N), old[:, c]) for c in (0, 1)], 1)
    M.bus['old'] = old
    for i in range(0, int(5.5 * 4)):
        b = i / 4; bb = b % 4
        if bb in (0, 2.5): M.add('olddr', g(b), kick(.35, 55), .5)
        if bb in (1, 3): M.add('olddr', g(b) + .02, snare(), .3)
        if b % .5 == 0: M.add('olddr', g(b), hat(), .03)
    M.bus['olddr'] = lpf(M.bus['olddr'], 3000)
    M.add('vin', 0, vinyl(g(5.5)), 1.0)
    for k in ('old', 'olddr', 'vin'): M.bus[k] = tape_stop(M.bus[k], g(4.5), g(5.5)); M.bus[k][int(g(5.5) * SR):] = 0
    # ---- NEW future bass
    P = [(38, [62, 66, 69, 74]), (33, [61, 64, 69, 73]), (35, [62, 66, 71, 74]), (31, [62, 67, 71, 74])]
    ch = lambda b: P[int((b - DROP) // 2) % 4]
    for b0 in np.arange(DROP, top, 2):
        if cut(b0): continue
        r, c = ch(b0); lite = b0 >= END
        M.add('saw', g(b0), supersaw(c, 2 * B * .97, 2600 if lite else 5200), .5 if lite else .9)
        M.add('sub', g(b0), b808(r + 12, 2 * B * .95), .55 if lite else .85)
    for b in np.arange(DROP, top, .25):
        if cut(b): continue
        bb = (b - DROP) % 4; lite = b >= END
        if bb in (0, 1.75, 2.5): M.add('drums', g(b), kick(.45, 47), .7 if lite else 1.0); M.kicks.append(g(b))
        if bb == 2: M.add('drums', g(b), clap(), .45 if lite else .8); M.add('drums', g(b), snare(), .25 if lite else .45)
        if b % .5 == 0: M.add('drums', g(b), hat(), .03 if lite else .06, .35 if b % 1 else -.35)
    for k in range(12): M.add('drums', g(8 + k * .125), snare(), .04 + k * .022, -.2 + k * .03)
    for b in (DROP, 10, END): M.add('drums', g(b), crash(), .09, .2)
    vc = [(6, 78, .5), (6.5, 81, .5), (7, 83, .75), (8, 81, .5), (8.5, 78, .5), (9, 76, 1), (10, 78, .5), (10.5, 81, .5), (11, 85, .75), (12, 83, .5), (12.5, 81, .5), (13, 78, .45)]
    M.bus['vox'] = sf_part([(g(b), m, d * B, 104) for b, m, d in vc], secs, 0, 54, gain=-2, rev=45)
    M.bus['glock'] = sf_part([(g(7), 90, .6, 96), (g(7) + .1, 93, .6, 90), (g(7) + .2, 98, .8, 86), (g(11.75), 93, .8, 100), (g(END), 86, 1.6, 100), (g(END) + .12, 93, 1.4, 90)], secs, 0, 9, gain=-3, rev=55)
    M.add('saw', g(11), supersaw([74, 78, 81, 86], .35, 7000), .7)
    M.add('saw', g(END), supersaw([62, 66, 69, 74, 76], 2.2, 6000), .9)
    G = dict(old=1.5, olddr=2.6, vin=7.0, saw=3.0, sub=.7, drums=1.0, vox=1.5, glock=2.4)
    for k, v in G.items():
        if k in M.bus: M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.6, .25)
    for k in ('saw', 'sub', 'vox'): M.bus[k] = M.bus[k] * (0.45 + 0.55 * sc)
    fx = [(g(.35), 'tick', .14, -.3), (g(1), 'tick', .14, .3), (g(1.75), 'tick', .14, -.3), (g(5.9), 'riser', .14, 0),
          (g(DROP), 'whoosh', .16, 0, {'d': .5}), (g(DROP), 'impact', .16, 0), (g(7), 'sparkle', .12, .3),
          (g(11) - .03, 'tap', .7, 0), (g(11), 'haptic', .2, 0), (g(11.75), 'send', .3, .3), (g(END), 'impact', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('76', 'all'): print(reel76())
    if w in ('77', 'all') and 'reel77' in globals(): print(reel77())
