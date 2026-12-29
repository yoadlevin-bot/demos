"""Scores for the 29.12 reels (music3). python3 score_2912.py [70|71|all] [--dump]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def dump(M):
    for k, v in M.bus.items(): print(k, round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), 1))


def reel70(video='../out/reel70_raw.mp4', out='../out/REEL-2026-12-29.mp4'):
    """Interior designers, old→new on a laptop, phone flies in on the drop. 172 bpm, B minor (Bm9 | Gmaj7 | Em9 | F#7, 4 beats each).
    OLD 0–9.5 = dusty lo-fi in HALF-TIME (86 feel): muffled mono Rhodes 9ths, lazy boom-bap, vinyl; each callout (2, 5) = low Rhodes clunk.
    TAPE-STOP 9.5→11 on the laptop wobble; riser; DROP 11 (screen wipe + phone flies in) = LIQUID DRUM & BASS: two-step kick (0, 2.5),
    snare 1 & 3, rolling 16th hats, reese-ish sub, clean Rhodes stabs, string pad, felt-piano hook. Scroll 15/17 = whoosh; PUSH 18 = filter
    swell on the pad; TAP 21 = piano chord + clap; bubble 22 = bell; offer 23 = crash; half-beat cut 31.5; END 32 = Bm9 bloom, lighter roll."""
    B = 60 / 172; g = lambda b: b * B; END = 32; DROP = 11; STOP = 9.5; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (31.5 <= b < 32)
    prog = [(35, [59, 62, 66, 69, 73]), (31, [55, 59, 62, 66, 69]), (28, [55, 59, 62, 64, 66]), (30, [58, 61, 64, 66, 70])]
    ch = lambda b: prog[int(b // 4) % 4]
    # --- OLD: muffled lo-fi rhodes, half-time
    rh = []
    for b0 in range(0, 10, 4):
        r, c = ch(b0)
        for j, m in enumerate(c): rh.append((g(b0) + j * .025, m - 12 + 12, 3.6 * B, 70))
        for j, m in enumerate(c[1:4]): rh.append((g(b0 + 2.5) + j * .02, m, 1.2 * B, 52))
    for kb in (2, 5): rh += [(g(kb), 35, 1.4, 96), (g(kb) + .01, 36, 1.4, 80), (g(kb) + .02, 42, 1.4, 76)]
    old = sf_part(rh, secs, 0, 4, gain=-2, rev=25)
    old = lpf(old, 1300); old = np.stack([old.mean(1)] * 2, 1)
    M.bus['old'] = old
    od = np.zeros((M.N, 2))
    for b in np.arange(0, 10, .5):
        hb = b % 8  # one half-time bar = 8 beats
        if hb in (0, 5): x = st(kick(.45, 48)) * .9
        elif hb in (2, 6): x = st(snare()) * .6
        else: x = None
        o = int(g(b) * SR)
        if x is not None: n = min(len(x), M.N - o); od[o:o + n] += x[:n]
        if b % 1 == 0:
            hh = st(hat()) * (.22 if b % 2 else .14); o2 = int((g(b) + (.06 if b % 2 else 0)) * SR); n = min(len(hh), M.N - o2); od[o2:o2 + n] += hh[:n]
    M.bus['oldd'] = lpf(od, 3500) * 1.0
    vn = vinyl(secs); vn[int(g(DROP) * SR):] = 0; M.bus['vinyl'] = vn * 1.6
    for k in ('old', 'oldd', 'vinyl'):
        M.bus[k][int(g(DROP) * SR):] = 0
        M.bus[k] = tape_stop(M.bus[k], g(STOP), g(DROP))
    # --- DROP: liquid DnB drums
    for i in range(int(DROP * 4), int((END + 6) * 4)):
        b = i / 4; bb = b % 4
        if cut(b): continue
        lite = b >= END
        if bb in (0, 2.5): M.add('drums', g(b), kick(.4, 50), .6 if lite else .95); M.kicks.append(g(b))
        if bb in (1, 3): M.add('drums', g(b), snare(), .45 if lite else .8, .05); M.add('drums', g(b), clap(), .12 if lite else .25)
        if bb in (1.75, 3.75) and not lite: M.add('drums', g(b), snare(), .12, -.1)  # ghost
        M.add('drums', g(b), hat(), (.05 if lite else .09) * (1.3 if bb % 1 == .5 else 1), .3)
    # sub bass (sine-ish 808 without glide), one note per half-bar
    for b in np.arange(DROP, END + 6, 2):
        if cut(b) or b >= END + 6: continue
        r = ch(b)[0]; M.add('sub', g(b), b808(r + 12, 2 * B * .95), .55 if b >= END else .8)
    # clean rhodes stabs on the off-beats
    rs = []
    for b in np.arange(DROP, END + 6, 1):
        if cut(b): continue
        r, c = ch(b)
        if b % 2 == 1.0 or b % 4 == 2.5:
            for j, m in enumerate(c[1:]): rs.append((g(b + .5) + j * .01, m, .45 * B, 74 if b < END else 60))
    M.bus['rhodes'] = sf_part(rs, secs, 0, 4, gain=-2, rev=35)
    # strings pad from the drop, swell on the push
    pd = []
    for b0 in range(DROP - DROP % 4, END + 8, 4):
        if b0 < DROP - 1: continue
        r, c = ch(b0)
        for m in c[:3]: pd.append((g(max(b0, DROP)), m, 4 * B, 70))
    M.bus['pad'] = sf_part(pd, secs, 0, 49, gain=-2, rev=55)
    env = np.ones(M.N); a, z = int(g(18) * SR), int(g(20.5) * SR); env[a:z] = 1 + np.linspace(0, .8, z - a); o3 = int(g(23) * SR); env[z:o3] = np.linspace(1.8, 1.0, o3 - z)
    env[int(g(23) * SR):] = 1.0
    M.bus['pad'] = M.bus['pad'] * env[:, None]
    # felt piano hook (B minor pentatonic), answers in the 2nd half
    hk = [(12, 78, .5), (12.5, 76, .5), (13, 74, 1), (14, 71, .5), (14.5, 74, 1.5), (16, 78, .5), (16.5, 81, .5), (17, 78, 1), (18, 76, 2),
          (24, 78, .5), (24.5, 76, .5), (25, 74, 1), (26, 71, .5), (26.5, 69, 1.5), (28, 71, .5), (28.5, 74, .5), (29, 76, 1), (30, 78, 1.5)]
    pn = [(g(b), m, d * B, 92) for b, m, d in hk]
    pn += [(g(21) + j * .012, m, 1.4, 112) for j, m in enumerate((59, 62, 66, 69, 74))]
    pn += [(g(END) + j * .03, m, 2.6, 100) for j, m in enumerate((47, 59, 62, 66, 69, 73))]
    M.bus['piano'] = sf_part(pn, secs, 0, 0, gain=-2, rev=45)
    bl = [(g(22), 90, 1.2, 100), (g(22) + .12, 93, 1.2, 90)]
    M.bus['bell'] = sf_part(bl, secs, 0, 14, gain=-3, rev=50)
    for b in (DROP, 23, END): M.add('drums', g(b), crash(), .12, .2)
    M.add('drums', g(21), clap(), .45)
    G = dict(old=1.9, oldd=1.2, vinyl=1.4, drums=1.3, sub=.8, rhodes=2.4, pad=1.1, piano=2.7, bell=3.2)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.35)
    for k in ('sub', 'rhodes', 'pad'): M.bus[k] = M.bus[k] * (0.65 + 0.35 * sc)
    fx = [(g(DROP), 'riser', .16, 0, {'d': 1.1}), (g(DROP), 'impact', .22, 0), (g(DROP) + .02, 'laser', .14, -.3),
          (g(15), 'whoosh', .09, -.2, {'d': .4}), (g(17), 'whoosh', .08, .2, {'d': .35}), (g(18), 'whoosh', .1, 0, {'d': .6, 'low': True}),
          (g(21) - .03, 'tap', .7, 0), (g(21), 'haptic', .2, 0), (g(22), 'send', .3, .3), (g(END), 'impact', .26, 0), (g(END) + .45, 'digits', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


def reel71(video='../out/reel71_raw.mp4', out='../out/REEL2-2026-12-29.mp4'):
    """Labor-law lawyers, wrong belief, price odometer 10,000 → 6,500 → 2,900 → 1,000. REGGAETON / DEMBOW-POP 96 bpm, A minor (Am F C G, 4 beats each).
    Intro 0–5.5 = dembow kit LOW-PASSED (800 Hz, opening to 6 kHz from 3 to 5.5) + muted pluck arp; strike 1 = low piano hit; each price roll (2, 3)
    = descending marimba run; tag 3.5 = vibraphone ding; half-beat silence 5.5; DROP 6 on 1,000 = full dembow (kick 4/4, snare 3-6-11-14),
    808 sub, steel-guitar off-beat chops, saw-lead hook; ticks 7/8/9 = rising marimba notes; tap 11.5 = pluck chord + clap; bubble 12 = bell;
    cut 16.5; END 17 = Am bloom + crash, lighter groove."""
    B = 60 / 96; g = lambda b: b * B; END = 17; DROP = 6; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (5.5 <= b < 6) or (16.5 <= b < 17)
    prog = [(33, [57, 60, 64]), (29, [57, 60, 65]), (36, [55, 60, 64]), (31, [55, 59, 62])]
    ch = lambda b: prog[int(b // 4) % 4]
    pre = np.zeros((M.N, 2))
    def put(buf, t, x, gn):
        x = st(x) if x.ndim == 1 else x; o = int(t * SR); n = min(len(x), M.N - o)
        if n > 0: buf[o:o + n] += x[:n] * gn
    for i in range(0, int((END + 6) * 4)):
        b = i / 4; step = i % 16
        if cut(b): continue
        lite = b >= END
        dst = pre if b < DROP else None
        if step % 4 == 0:
            if dst is not None: put(pre, g(b), kick(.4, 50), .8)
            else: M.add('drums', g(b), kick(.4, 50), .6 if lite else .95); M.kicks.append(g(b))
        if step in (3, 6, 11, 14):
            if dst is not None: put(pre, g(b), rim(), .7); put(pre, g(b), snare(), .25)
            else: M.add('drums', g(b), snare(), .4 if lite else .7, .05); M.add('drums', g(b), rim(), .3, -.2)
        if step % 2 == 0 and b >= DROP: M.add('drums', g(b), hat(), .05 if lite else .09, .3)
    # filter on the intro: 800 Hz, opening 3 → 5.5
    lo = lpf(pre, 800); hi = lpf(pre, 6000); a, z = int(g(3) * SR), int(g(5.5) * SR)
    mixv = np.zeros(M.N); mixv[a:z] = np.linspace(0, 1, z - a) ** 2; mixv[z:] = 1
    M.bus['pre'] = lo * (1 - mixv[:, None]) + hi * mixv[:, None]
    # muted pluck arp intro
    ar = []
    for i in range(0, int(DROP * 2)):
        b = i / 2
        if cut(b): continue
        r, c = ch(b); ar.append((g(b), (c + [c[0] + 12])[i % 4] + 12, .3 * B, 70))
    M.bus['arp'] = lpf(sf_part(ar, secs, 0, 25, gain=-2, rev=30), 2500)
    # piano hit on the strike, vibraphone ding on the tag
    M.bus['hit'] = sf_part([(g(1) + j * .01, m, 1.4, 110) for j, m in enumerate((33, 45, 48, 52))], secs, 0, 0, gain=-2, rev=40)
    # marimba: rolls (descending), ticks (rising), tap chord
    mr = []
    for b0 in (2,): mr += [(g(b0) + j * g(.125), m, .3, 104) for j, m in enumerate((84, 81, 79, 76))]
    for j, b0 in enumerate((7, 8, 9)): mr += [(g(b0), (76, 79, 84)[j], .5, 112), (g(b0) + .01, (72, 76, 79)[j], .5, 90)]
    mr += [(g(3.5), 88, .9, 100)]
    M.bus['marimba'] = sf_part(mr, secs, 0, 12, gain=-2, rev=40)
    # 808 sub after the drop (dembow bass: 0, 1.5, 2 ... per bar)
    for b0 in range(DROP, END + 6, 4):
        r = ch(b0)[0]
        for off, d in ((0, 1.4), (1.5, .5), (2, 1.4), (3.5, .5)):
            b = b0 + off
            if cut(b) or b > END + 6: continue
            M.add('sub', g(b), b808(r + 12, d * B * .95, glide_from=r + 17 if off == 0 else None), .55 if b >= END else .85)
    # steel guitar off-beat chops
    gt = []
    for i in range(DROP * 2, (END + 6) * 2):
        b = i / 2
        if cut(b) or b % 1 == 0: continue
        r, c = ch(b)
        for j, m in enumerate(c + [c[0] + 12]): gt.append((g(b) + j * .008, m, .18 * B, 88 if b < END else 70))
    gt += [(g(11.5) + j * .012, m, 1.2, 112) for j, m in enumerate((57, 60, 64, 69))]
    gt += [(g(END) + j * .02, m, 2.4, 100) for j, m in enumerate((45, 57, 60, 64, 69))]
    M.bus['gtr'] = sf_part(gt, secs, 0, 25, gain=-2, rev=30)
    # saw lead hook
    hk = [(6, 76, .75), (6.75, 74, .75), (7.5, 72, .5), (8, 71, 1), (9, 72, .5), (9.5, 74, .5), (10, 76, 1.5),
          (12.5, 79, .5), (13, 76, .75), (13.75, 74, .75), (14.5, 72, .5), (15, 71, .5), (15.5, 69, 1)]
    M.bus['lead'] = sf_part([(g(b), m, d * B * .92, 96) for b, m, d in hk], secs, 0, 81, gain=-2, rev=35)
    M.bus['bell'] = sf_part([(g(12), 93, 1.2, 100), (g(12) + .12, 96, 1.2, 90)], secs, 0, 14, gain=-3, rev=50)
    for b in (DROP, END): M.add('drums', g(b), crash(), .12, .2)
    M.add('drums', g(11.5), clap(), .5)
    for k in range(8): M.add('drums', g(4.5 + k * .125), snare(), .03 + k * .025, -.2 + k * .05)
    G = dict(pre=1.0, arp=2.2, hit=1.4, marimba=2.6, drums=1.2, sub=.8, gtr=2.6, lead=1.7, bell=3.0)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.3)
    for k in ('sub', 'gtr', 'lead'): M.bus[k] = M.bus[k] * (0.7 + 0.3 * sc)
    fx = [(g(1), 'laser', .16, .2), (g(2), 'flip', .2, 0), (g(DROP), 'riser', .14, 0, {'d': 1.0}), (g(DROP), 'impact', .24, 0),
          (g(9.5), 'whoosh', .09, -.2, {'d': .4}), (g(11.5) - .03, 'tap', .7, 0), (g(11.5), 'haptic', .2, 0), (g(12), 'send', .3, .3),
          (g(END), 'impact', .26, 0), (g(END) + .45, 'digits', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('70', 'all'): print(reel70())
    if w in ('71', 'all') and 'reel71' in globals(): print(reel71())
