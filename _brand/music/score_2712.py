"""Scores for the 27.12 reels (music3). python3 score_2712.py [66|67|all] [--dump]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def dump(M):
    for k, v in M.bus.items(): print(k, round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), 1))


def reel66(video='../out/reel66_raw.mp4', out='../out/REEL-2026-12-27.mp4'):
    """Realtors, 3 mistakes -> fixed. 150 bpm. TENSION C# minor (0-10.5): string drone C#/G# (GM 49), half-time heartbeat sub-kick,
    8th ticks, a filtered pluck arp that climbs and opens; each mistake ring (2, 5, 8) = low piano cluster (C#+D+G#) + timpani-ish thud.
    Snare roll 9-10.5, half-beat silence, DROP 11 (wipe) = FUTURE BASS in A major (A | E | F#m | D, 4 beats each): half-time kick/clap,
    sidechained supersaw chords with 8th pumping, 16th hats, sub bass; each tick (12.5, 14, 15.5) = rising bell note (GM 9);
    scroll 16.5 = riser; TAP 18.5 = clap + chord stab; send 20 = celesta; cut 21.5, END 22 = big chord + crash, lighter groove."""
    B = 60 / 150; g = lambda b: b * B; END = 22; DROP = 11; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (10.5 <= b < 11) or (21.5 <= b < 22)
    # ---- tension ----
    dr = [(0, 49, g(10.5), 70), (0, 56, g(10.5), 64), (0, 61, g(10.5), 60)]
    M.bus['drone'] = sf_part(dr, secs, 0, 49, gain=-3, rev=50)
    for b in range(0, 11, 2):
        M.add('drums', g(b), kick(.4, 44), .5); M.add('drums', g(b) + .14, kick(.3, 44), .3)
    for i in range(0, 21):
        b = i / 2
        if b >= 10.5: break
        M.add('drums', g(b), hat(), .03 + .025 * (i % 2 == 0), -.2)
    arp = np.zeros((M.N, 2)); seq = [49, 56, 61, 64, 61, 56]
    for i in range(0, 42):
        b = i / 4
        if b >= 10.5: break
        x = pluck(seq[i % 6] + 12 + (12 if b >= 6 else 0), .3)
        x = lpf(x, 700 + 3200 * b / 10.5)
        o = int(g(b) * SR); n = min(len(x), M.N - o); arp[o:o + n] += st(x)[:n] * .9
    M.bus['arp'] = arp
    cl_ = []
    for b in (2, 5, 8): cl_ += [(g(b), 37, 1.2, 118), (g(b), 38, 1.2, 112), (g(b), 44, 1.2, 108), (g(b), 49, 1.2, 100)]
    M.bus['piano'] = sf_part(cl_, secs, 0, 0, gain=-2, rev=40)
    for k in range(12): M.add('drums', g(9 + k * .125), snare(), .05 + k * .03, -.2 + k * .04)
    # ---- drop: future bass ----
    prog = [(45, [57, 61, 64, 69]), (40, [56, 59, 64, 68]), (42, [57, 61, 66, 69]), (38, [57, 62, 66, 69])]
    ch = lambda b: prog[int((b - DROP) // 4) % 4]
    saws = np.zeros((M.N, 2))
    for i in range(0, NB * 2):
        b = i / 2
        if b < DROP or cut(b) or b > END + 6: continue
        lite = b >= END
        r, c = ch(b)
        if (b - DROP) % 4 == 0: M.add('drums', g(b), kick(.5, 46), .6 if lite else .95); M.kicks.append(g(b))
        if (b - DROP) % 4 == 2.5 and not lite: M.add('drums', g(b), kick(.4, 46), .7); M.kicks.append(g(b))
        if (b - DROP) % 4 == 2: M.add('drums', g(b), clap(), .55 if lite else .8, .05); M.add('drums', g(b), snare(), .3)
        M.add('drums', g(b), hat(), .06 if lite else .09, -.3); M.add('drums', g(b) + g(.25), hat(), .04, .3)
        x = supersaw(c, B * .48, cutoff=4500 if not lite else 2500)
        o = int(g(b) * SR); n = min(len(x), M.N - o); saws[o:o + n] += x[:n] * (.8 if lite else 1.0)
        if (b - DROP) % 4 == 0: M.add('sub', g(b), b808(r - 12 + 12, 4 * B * .95), .35 if lite else .45)
    M.bus['saw'] = saws
    for k in range(10): M.add('drums', g(18 + k * .05), snare(), .03 + k * .02)
    bell = [(g(12.5), 76, .8, 104), (g(14), 81, .8, 104), (g(15.5), 85, 1.0, 108), (g(20), 88, .6, 96), (g(20) + .1, 93, .8, 92)]
    bell += [(g(END) + j * .01, m, 1.6, 104) for j, m in enumerate((69, 73, 76, 81))]
    M.bus['bell'] = sf_part(bell, secs, 0, 9, gain=-3, rev=50)
    st_ = [(g(18.5) + j * .004, m, .4 * B, 118) for j, m in enumerate(ch(18.5)[1])]
    M.bus['stab'] = sf_part(st_, secs, 0, 61, gain=-2, rev=35)
    for b in (DROP, END): M.add('drums', g(b), crash(), .12, .2)
    M.add('drums', g(18.5), clap(), .5)
    G = dict(drone=1.1, drums=.85, arp=1.4, piano=1.8, saw=3.0, sub=.9, bell=3.0, stab=4.0)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.6)
    M.bus['saw'] = M.bus['saw'] * sc
    fx = [(0.0, 'whoosh', .12, 0, {'d': .4, 'low': True})] + [(g(b), 'impact', .18, 0) for b in (2, 5, 8)] + \
         [(g(DROP), 'riser', .16, 0, {'d': 1.0}), (g(DROP), 'impact', .3, 0), (g(16.5), 'whoosh', .12, -.2, {'d': .5}),
          (g(18.5) - .03, 'tap', .7, 0), (g(18.5), 'haptic', .2, 0), (g(20), 'send', .35, .3), (g(END), 'impact', .3, 0), (g(END) + .45, 'digits', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


def reel67(video='../out/reel67_raw.mp4', out='../out/REEL2-2026-12-27.mp4'):
    """Pilates studios, guess the profession. ORGANIC HOUSE 118 bpm, D dorian (Dm9 | Bbmaj7 | Gm9 | A7sus, 2 beats each).
    Clues 0 / 2 / 4: each giant word = a kalimba phrase (GM 108) and one more layer: 0 kalimba + warm pad (GM 89), 2 shaker + rim,
    4 heartbeat kick + finger bass. 6 question = rising unresolved marimba (GM 12) figure + riser; half-beat silence 7.5;
    DROP 8 (phone rises with the answer) = four-on-floor, clap 2&4, offbeat open hats, synth bass GM 38, kalimba riff + flute hook (GM 73);
    TAP 13 = kalimba chord + clap; send 14.25 = bell; cut 16.5; END 17 = Dm9 bloom, lighter groove."""
    B = 60 / 118; g = lambda b: b * B; END = 17; DROP = 8; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (7.5 <= b < 8) or (16.5 <= b < 17)
    prog = [(38, [62, 65, 69, 76]), (34, [62, 65, 69, 74]), (31, [62, 65, 70, 74]), (33, [62, 67, 69, 76])]
    ch = lambda b: prog[int(b // 2) % 4]
    pad = [(g(b), m, 2 * B, 64) for b in range(0, NB, 2) for m in ch(b)[1] if b < END + 3 and not cut(b)]
    M.bus['pad'] = sf_part(pad, secs, 0, 89, gain=-3, rev=60)
    kal = []
    phr = [[74, 77, 81, 76], [74, 72, 69, 74], [77, 76, 74, 81]]
    for k, b0 in enumerate((0, 2, 4)):
        kal += [(g(b0) + j * g(.25), m, .6, 100) for j, m in enumerate(phr[k])]
    riff = [74, 81, 77, 76, 74, 72, 69, 72]
    for i in range(0, NB * 2):
        b = i / 2
        if b < DROP or cut(b) or b > END + 6 or (13 <= b < 14): continue
        kal.append((g(b), riff[i % 8], .45, 86 if i % 2 == 0 else 70))
    kal += [(g(13) + j * .01, m, 1.0, 110) for j, m in enumerate((62, 69, 74, 77, 81))]
    kal += [(g(END) + j * .02, m, 1.8, 104) for j, m in enumerate((62, 65, 69, 72, 76))]
    M.bus['kal'] = sf_part(kal, secs, 0, 108, gain=-2, rev=45)
    mar = [(g(6) + j * g(.25), m, .5, 104) for j, m in enumerate((62, 65, 69, 72, 74, 76))]
    M.bus['mar'] = sf_part(mar, secs, 0, 12, gain=-2, rev=45)
    bs = []
    for i in range(0, NB * 2):
        b = i / 2
        if cut(b) or b > END + 6: continue
        lite = b >= END
        r = ch(b)[0]
        if b >= 2: M.add('drums', g(b) + g(.25), hat(), .03, .3); M.add('drums', g(b), hat(), .025, -.3)
        if 2 <= b < DROP and b % 2 == 1.5: M.add('drums', g(b), rim(), .25, .2)
        if 4 <= b < DROP and b % 1 == 0: M.add('drums', g(b), kick(.35, 48), .35); M.kicks.append(g(b))
        if b >= DROP:
            if b % 1 == 0: M.add('drums', g(b), kick(.45, 48), .6 if lite else .9); M.kicks.append(g(b))
            if b % 2 == 1: M.add('drums', g(b), clap(), .35 if lite else .55, .05)
            if b % 1 == .5: M.add('drums', g(b), hat(True), .05 if lite else .08, -.2)
        if b >= 4 and b % 1 == .5: bs.append((g(b), r + 12 if b >= DROP else r, .4 * B, 100 if b >= DROP else 80))
    M.bus['bass'] = sf_part(bs, secs, 0, 38, gain=-2, rev=15)
    fl = [(g(b), m, d * B, 96) for b, m, d in ((8, 81, 1), (9, 79, .5), (9.5, 77, .5), (10, 76, 1.5), (12, 74, 1), (14, 77, .5), (14.5, 76, .5), (15, 74, 1.5))]
    M.bus['flute'] = sf_part(fl, secs, 0, 73, gain=-2, rev=50)
    bell = [(g(14.25), 86, .6, 100), (g(14.25) + .1, 93, .8, 92)]
    M.bus['bell'] = sf_part(bell, secs, 0, 9, gain=-3, rev=50)
    for k in range(8): M.add('drums', g(6.5 + k * .125), snare(), .04 + k * .03, -.2 + k * .05)
    for b in (DROP, END): M.add('drums', g(b), crash(), .1, .2)
    M.add('drums', g(13), clap(), .5)
    G = dict(pad=.9, kal=3.0, mar=2.0, drums=.8, bass=.7, flute=.8, bell=4.0)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.35)
    for k in ('pad', 'bass'): M.bus[k] = M.bus[k] * (0.65 + 0.35 * sc)
    fx = [(g(b), 'whoosh', .12, 0, {'d': .3, 'low': True}) for b in (2, 4)] + \
         [(g(DROP), 'riser', .14, 0, {'d': .9}), (g(DROP), 'impact', .26, 0), (g(10), 'whoosh', .1, -.2, {'d': .5}),
          (g(13) - .03, 'tap', .7, 0), (g(13), 'haptic', .2, 0), (g(14.25), 'send', .35, .3), (g(END), 'impact', .28, 0), (g(END) + .45, 'digits', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('66', 'all'): print(reel66())
    if w in ('67', 'all') and 'reel67' in globals(): print(reel67())
