"""Scores for the 01.01.2027 reels (music3). python3 score_0101.py [74|75] [--dump]"""
import sys, numpy as np
sys.path.insert(0, '/home/claude/demos/_brand/music')
from music3 import *

OUT = '/home/claude/demos/out'


def dump(M):
    for k, v in M.bus.items(): print(k, round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), 1))


def strum(t, notes, vel, gap=.014, dur=.6, down=True):
    ns = notes if down else notes[::-1]
    return [(t + i * gap, m, dur, vel - i * 2) for i, m in enumerate(ns)]


def reel74(video=OUT + '/reel74_raw.mp4', out=OUT + '/REEL-2027-01-01.mp4'):
    """Photographers, 3 mistakes in focus → aperture opens. 104 bpm, A phrygian (Am | G | F | E, 2 beats each).
    PRE 0–7.5 = FLAMENCO: low-passed nylon-guitar arpeggio + soft palmas on the off-8ths + cajón (soft kick 1/3.5, slap 2/4);
    each focus bracket (beats 2, 4, 6) = a RASGUEADO strum of the chord (6 = E, the dominant, highest tension) + lens 'focus' fx.
    Half-beat cut 7.5; DROP 8 (iris opens) = RUMBA-POP: kick 1 / 2& / 3, claps 2&4, shaker 16ths, tumbao bass (GM 33), rumba strum 8ths,
    violin hook (GM 40); gallery stops 10/12 = rasgueado accents; TAP 14 = falling guitar run; bubble 14.5 = glockenspiel; cut 19.5; END 20 = Am."""
    B = 60 / 104; g = lambda b: b * B; END = 20; DROP = 8; secs = g(END) + 3.3; M = Mix(secs)
    cut = lambda b: (7.5 <= b < 8) or (19.5 <= b < 20)
    V = {'Am': [45, 52, 57, 60, 64], 'G': [43, 47, 50, 55, 59, 62], 'F': [41, 48, 53, 57, 60, 65], 'E': [40, 47, 52, 56, 59, 64]}
    prog = ['Am', 'G', 'F', 'E']
    ch = lambda b: V[prog[int(b // 2) % 4]]
    # --- guitar: pre = arpeggio (low-passed), drop = rumba strum
    arp, gt = [], []
    for i in range(0, int(DROP * 4)):
        b = i / 4
        if cut(b): continue
        c = ch(b); m = c[[0, 2, 3, 4, 3, 2, 1, 2][i % 8]]
        arp.append((g(b), m, .45, 74))
    for b0 in (2, 4, 6):
        gt += strum(g(b0), ch(b0), 112, gap=.012, dur=1.0)
        gt += strum(g(b0) + .09, ch(b0)[2:], 96, gap=.01, dur=.8, down=False)
    pat = [(0, 1, 110), (.5, 0, 80), (1, 1, 96), (1.5, 0, 90), (2, 1, 108), (2.5, 0, 80), (3, 1, 96), (3.5, 0, 92)]  # (beat, down?, vel)
    for b0 in np.arange(DROP, END + 6, 4):
        for off, dn, v in pat:
            b = b0 + off
            if cut(b) or b >= END + 5: continue
            lite = b >= END
            gt += strum(g(b), ch(b), int(v * (.75 if lite else 1)), gap=.01, dur=.35, down=bool(dn))
    for b0 in (10, 12):
        gt += strum(g(b0), ch(b0), 120, gap=.008, dur=.9) + strum(g(b0) + .06, ch(b0), 104, gap=.008, dur=.7, down=False)
    run = [76, 74, 72, 71, 69, 68, 65, 64]
    gt += [(g(14) + j * .045, m, .3, 104) for j, m in enumerate(run)]
    gt += strum(g(END), V['Am'] + [69], 122, gap=.012, dur=2.2) + strum(g(END) + .1, V['Am'], 100, gap=.01, dur=1.8, down=False)
    M.bus['arp'] = lpf(sf_part(arp, secs, 0, 24, gain=-2, rev=45), 2200)
    M.bus['gtr'] = sf_part(gt, secs, 0, 24, gain=-2, rev=30)
    # --- drums / percussion
    for i in range(0, int((END + 6) * 4)):
        b = i / 4; bb = b % 4
        if cut(b): continue
        lite = b >= END
        if b < DROP:
            if bb in (0, 2.5): M.add('drums', g(b), kick(.35, 58), .45)
            if bb in (1, 3): M.add('drums', g(b), rim(), .35, .15)
            if b % 1 == .5: M.add('drums', g(b), clap(), .16, -.3 + .6 * ((i // 2) % 2))
        else:
            if bb in (0, 1.5, 2): M.add('drums', g(b), kick(.4, 50), .6 if lite else .9); M.kicks.append(g(b))
            if bb in (1, 3): M.add('drums', g(b), clap(), .35 if lite else .6); M.add('drums', g(b), snare(), .2 if lite else .35, .05)
            M.add('drums', g(b), hat(), (.03 if lite else .06) * (1.4 if b % .5 == 0 else .8), .35)
            if b % 1 == .5 and not lite: M.add('drums', g(b), clap(), .14, -.4)
    for k in range(6): M.add('drums', g(6.75 + k * .125), rim(), .12 + k * .05, -.3 + k * .1)   # cajón roll into the cut
    for b in (DROP, 12, END): M.add('drums', g(b), crash(), .1, .2)
    # --- tumbao bass after the drop
    bs = []
    for b0 in np.arange(DROP, END + 6, 2):
        r = ch(b0)[0] - 12 + 12
        for off, d, iv in ((0, .45, 0), (.75, .4, 7), (1.5, .45, 12)):
            b = b0 + off
            if cut(b): continue
            bs.append((g(b), r + iv - 12 if r > 45 else r + iv, d * B * 1.6, 100 if b < END else 76))
    M.bus['bass'] = sf_part(bs, secs, 0, 33, gain=-2, rev=15)
    # --- violin hook
    hk = [(8, 76, .5), (8.5, 77, .5), (9, 76, .5), (9.5, 74, .5), (10, 72, 1), (11, 71, .5), (11.5, 72, .5), (12, 69, 1), (13, 68, 1),
          (16, 76, .5), (16.5, 77, .5), (17, 79, .5), (17.5, 77, .5), (18, 76, 1), (19, 68, .45)]
    M.bus['vln'] = sf_part([(g(b), m, d * B * .95, 100) for b, m, d in hk] + [(g(END), 81, 2.4, 100)], secs, 0, 40, gain=-2, rev=40)
    M.bus['glock'] = sf_part([(g(14.5), 88, 1.0, 100), (g(14.5) + .12, 93, 1.0, 92)], secs, 0, 9, gain=-3, rev=50)
    G = dict(arp=1.5, gtr=2.2, drums=1.15, bass=1.5, vln=1.25, glock=2.6)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.25)
    for k in ('bass', 'gtr'): M.bus[k] = M.bus[k] * (0.8 + 0.2 * sc)
    env = np.ones(M.N); d0 = int(g(DROP) * SR); env[:d0] = .55; env = env[:, None]
    for k in M.bus: M.bus[k] = M.bus[k] * (np.where(env < 1, .8, 1) if k == 'gtr' else env)
    fx = [(g(2), 'focus', .35, .3, {'d': .4}), (g(4), 'focus', .35, .3, {'d': .4}), (g(6), 'focus', .35, .3, {'d': .4}),
          (g(DROP), 'whoosh', .12, 0, {'d': .45}), (g(DROP), 'impact', .16, 0),
          (g(14) - .03, 'tap', .7, 0), (g(14), 'haptic', .2, 0), (g(14.5), 'send', .3, .3), (g(END), 'impact', .24, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


def reel75(video=OUT + '/reel75_raw.mp4', out=OUT + '/REEL2-2027-01-01.mp4'):
    """Criminal lawyers, 'what you get for 2,900 ₪' checklist with a macro lens on the real Kremer concept. MOTOWN SOUL-POP 116 bpm,
    Bb major (Bb | Gm | Eb | F, 2 beats each). The band is assembled one instrument per checklist tick:
    0 = picked bass riff (GM 33) + kick + finger snaps; tick 2 = tambourine 8ths + the Motown snare on every beat; tick 4 = piano stabs (GM 0);
    tick 6 = horn stabs (GM 61); tick 8 DROP (lens pulls back) = strings (GM 48) + vibes + full groove + horn hook; tick 10 = 'ooh' choir (GM 52);
    price 12 = horn fanfare + crash; cut 16.5; END 17 = big Bb6/9 with horns, lighter groove under the number."""
    B = 60 / 116; g = lambda b: b * B; END = 17; DROP = 8; secs = g(END) + 3.3; M = Mix(secs)
    cut = lambda b: (16.5 <= b < 17)
    P = [(46, [58, 62, 65, 70]), (43, [55, 58, 62, 67]), (39, [55, 58, 63, 67]), (41, [57, 60, 65, 69])]
    ch = lambda b: P[int(b // 2) % 4]
    top = END + 6
    for i in range(0, int(top * 4)):
        b = i / 4; bb = b % 4
        if cut(b): continue
        lite = b >= END
        if bb in (0, 2) or (b >= DROP and bb in (1.5, 3.5) and not lite):
            M.add('drums', g(b), kick(.4, 52), .6 if lite else (.75 if b < DROP else .95)); M.kicks.append(g(b))
        if b < 2 and b % 1 == 0 and bb in (1, 3): M.add('drums', g(b), clap(), .25, .3)      # snaps
        if b >= 2 and b % 1 == 0: M.add('drums', g(b), snare(), (.25 if lite else (.3 if b < DROP else .45)), .05)
        if b >= 2 and b % .5 == 0: M.add('drums', g(b), hat(), (.04 if lite else .08), -.45 if b % 1 else .45)   # tambourine-ish
        if b >= DROP and bb in (1, 3) and not lite: M.add('drums', g(b), clap(), .35)
    for k in range(6): M.add('drums', g(7.25 + k * .125), snare(), .05 + k * .04, -.2 + k * .08)
    for b in (DROP, 12, END): M.add('drums', g(b), crash(), .1, .2)
    bs = []
    for b0 in range(0, top, 2):
        r, c = ch(b0)
        for off, iv, d in ((0, 0, .4), (.75, 0, .2), (1, 7, .4), (1.5, 12, .35)):
            b = b0 + off
            if cut(b): continue
            bs.append((g(b), r + iv, d, 104 if b < END else 80))
    M.bus['bass'] = sf_part(bs, secs, 0, 33, gain=-2, rev=15)
    pn = []
    for b in np.arange(4, top, .5):
        if cut(b) or b % 1 == 0: continue
        r, c = ch(b); pn += [(g(b), m, .2, 88 if b < END else 66) for m in c]
    M.bus['piano'] = sf_part(pn, secs, 0, 0, gain=-2, rev=25)
    hn = []
    for b0 in (6, 6.5):
        r, c = ch(b0); hn += [(g(b0), m + 12, .25, 112) for m in c[1:]]
    hook = [(8, 74, .5), (8.5, 77, .5), (9, 79, 1), (10, 77, .5), (10.5, 74, .5), (11, 72, 1), (13, 74, .5), (13.5, 77, .5), (14, 82, 1), (15, 81, .5), (15.5, 79, .5), (16, 77, .45)]
    hn += [(g(b), m, d * B * .9, 104) for b, m, d in hook]
    for m in (70, 74, 77, 82): hn.append((g(12), m, .9, 118))
    for m in (58, 65, 70, 74, 79): hn.append((g(END), m + 12, 1.6, 118))
    M.bus['horns'] = sf_part(hn, secs, 0, 61, gain=-2, rev=30)
    stx = []
    for b0 in range(DROP, top, 2):
        if cut(b0): continue
        r, c = ch(b0); stx += [(g(b0), m + 12, 2 * B, 70 if b0 < END else 56) for m in c[:3]]
    M.bus['str'] = sf_part(stx, secs, 0, 48, gain=-2, rev=45)
    cho = []
    for b0 in range(10, top, 2):
        if cut(b0): continue
        r, c = ch(b0); cho += [(g(b0), m, 2 * B, 72 if b0 < END else 58) for m in c[1:3]]
    M.bus['choir'] = sf_part(cho, secs, 0, 52, gain=-2, rev=50)
    M.bus['vib'] = sf_part([(g(b), m, .6, 92) for b, m in ((DROP, 82), (DROP + .25, 86), (DROP + .5, 89), (12, 94), (END, 94), (END + .1, 98))], secs, 0, 11, gain=-3, rev=50)
    G = dict(drums=1.0, bass=1.15, piano=1.5, horns=4.2, str=1.6, choir=1.8, vib=2.2)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.2)
    for k in ('bass', 'piano', 'str'): M.bus[k] = M.bus[k] * (0.8 + 0.2 * sc)
    fx = [(g(2) - .15, 'whoosh', .06, .2, {'d': .3}), (g(4) - .15, 'whoosh', .06, -.2, {'d': .3}), (g(6) - .15, 'whoosh', .06, .2, {'d': .3}),
          (g(DROP), 'whoosh', .1, 0, {'d': .45}), (g(12), 'impact', .16, 0), (g(END), 'impact', .24, 0), (g(END) + .45, 'digits', .2, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('74', 'all'): print(reel74())
    if w in ('75', 'all') and 'reel75' in globals(): print(reel75())
