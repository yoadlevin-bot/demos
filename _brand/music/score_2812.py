"""Scores for the 28.12 reels (music3). python3 score_2812.py [68|69|all] [--dump]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def dump(M):
    for k, v in M.bus.items(): print(k, round(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12), 1))


def reel68(video='../out/reel68_raw.mp4', out='../out/REEL-2026-12-28.mp4'):
    """Nutritionists, build from zero under a spotlight. UKULELE INDIE-POP 108 bpm, C major (C | Am | F | G, 2 beats each).
    One instrument per layer: 0 logo = nylon 'ukulele' strums high (GM 24) + finger snaps; 2 hero = handclaps + soft kick;
    4 services = picked bass (GM 33); 6 WhatsApp = whistle hook (GM 78) + glockenspiel. Snare roll 6.5-7.5, half-beat silence,
    DROP 8 (camera pulls back, spotlight opens) = full band: four-on-floor-ish kick, claps 2&4, tambourine 8ths, uke strums wide,
    bass octaves, whistle hook. Scroll 10 = whoosh; TAP 13 = glock chord + clap; send 13.75 = bell; cut 16.5; END 17 = C bloom."""
    B = 60 / 108; g = lambda b: b * B; END = 17; DROP = 8; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (7.5 <= b < 8) or (16.5 <= b < 17)
    prog = [(36, [72, 76, 79]), (33, [72, 76, 81]), (29, [72, 77, 81]), (31, [71, 74, 79])]
    ch = lambda b: prog[int(b // 2) % 4]
    uke = []
    pat = [(0, 1), (.5, .7), (.75, .6), (1.25, .7), (1.5, .8)]  # island strum
    for b0 in range(0, NB):
        for off, a in pat:
            b = b0 + off
            if cut(b) or b > END + 6 or (13 <= b < 13.5): continue
            r, c = ch(b)
            lite = b >= END
            v = int((96 if b >= DROP else 82) * a * (.8 if lite else 1))
            for j, m in enumerate(c + [c[0] + 12]): uke.append((g(b) + j * .012, m, .3 * B, v))
    M.bus['uke'] = sf_part(uke, secs, 0, 24, gain=-2, rev=30)
    # snaps from 0 until the drop, then claps
    for i in range(0, NB * 2):
        b = i / 2
        if cut(b) or b > END + 6: continue
        lite = b >= END
        if b < DROP and b % 2 == 1: M.add('drums', g(b), snap() if 'snap' in globals() else rim(), .35, .2)
        if 2 <= b < DROP and b % 2 == 1: M.add('drums', g(b), clap(), .4, -.05)
        if 2 <= b < DROP and b % 2 == 0: M.add('drums', g(b), kick(.35, 52), .4); M.kicks.append(g(b))
        if b >= DROP:
            if b % 1 == 0: M.add('drums', g(b), kick(.4, 52), .55 if lite else .85); M.kicks.append(g(b))
            if b % 2 == 1: M.add('drums', g(b), clap(), .4 if lite else .65, .05); M.add('drums', g(b), snare(), .2)
            M.add('drums', g(b), hat(), .07 if lite else .1, .35)  # tambourine-ish 8ths
            M.add('drums', g(b) + g(.25), hat(), .03, -.3)
    bs = []
    for i in range(0, NB * 2):
        b = i / 2
        if b < 4 or cut(b) or b > END + 6: continue
        r = ch(b)[0]
        if b < DROP:
            if b % 1 == 0: bs.append((g(b), r + 12, .45 * B, 90))
        else:
            bs.append((g(b), r + 12 + (12 if b % 1 == .5 else 0), .4 * B, 100))
    M.bus['bass'] = sf_part(bs, secs, 0, 33, gain=-2, rev=10)
    hook = [(6, 79, .5), (6.5, 81, .5), (7, 84, 1.0)] + \
           [(b + 8 * k, m, d) for k in (0, 1) for b, m, d in ((8, 84, .5), (8.5, 83, .5), (9, 81, .5), (9.5, 79, 1.5), (11, 76, .5), (11.5, 77, .5), (12, 79, 1.0))] + \
           [(18, 84, .5), (18.5, 81, .5), (19, 79, 1)]
    hook = [(g(b), m, d * B * .95, 100) for b, m, d in hook if not (13 <= b < 14)]
    M.bus['whistle'] = sf_part(hook, secs, 0, 78, gain=-2, rev=45)
    gl = [(g(6) + j * g(.25), m, .4, 96) for j, m in enumerate((84, 88, 91, 96))]
    gl += [(g(13) + j * .01, m, 1.0, 110) for j, m in enumerate((84, 88, 91))]
    gl += [(g(13.75), 96, .6, 100), (g(13.75) + .1, 100, .8, 92)]
    gl += [(g(END) + j * .02, m, 1.8, 104) for j, m in enumerate((72, 76, 79, 84))]
    M.bus['glock'] = sf_part(gl, secs, 0, 9, gain=-3, rev=50)
    for k in range(8): M.add('drums', g(6.5 + k * .125), snare(), .04 + k * .03, -.2 + k * .05)
    for b in (DROP, END): M.add('drums', g(b), crash(), .1, .2)
    M.add('drums', g(13), clap(), .5)
    G = dict(uke=1.6, drums=.8, bass=.8, whistle=.9, glock=3.4)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.3)
    for k in ('uke', 'bass'): M.bus[k] = M.bus[k] * (0.7 + 0.3 * sc)
    fx = [(g(b), 'whoosh', .1, 0, {'d': .3, 'low': True}) for b in (2, 4, 6)] + \
         [(g(DROP), 'riser', .14, 0, {'d': .9}), (g(DROP), 'impact', .24, 0), (g(10), 'whoosh', .1, -.2, {'d': .5}),
          (g(13) - .03, 'tap', .7, 0), (g(13), 'haptic', .2, 0), (g(13.75), 'send', .35, .3), (g(END), 'impact', .26, 0), (g(END) + .45, 'digits', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


def reel69(video='../out/reel69_raw.mp4', out='../out/REEL2-2026-12-28.mp4'):
    """Vet clinics, Google without a site. BLUEGRASS / COUNTRY-POP 120 bpm, G major.
    Search (0-7.5): muted banjo roll (GM 105, low-passed) + kick 'heartbeat' on 1 and 3; each competitor result (1, 2, 3) = a
    descending xylophone figure (GM 13); our row (4) = a low, unresolved fiddle note (GM 110) + harmonica bend (GM 22); ring 4.5 = tick;
    push-in 5-7.5 = banjo filter opens + snare roll; half-beat silence; DROP 8 (row becomes the phone) = full hoedown: banjo rolls bright,
    boom-chick (kick 1&3, snare+clap 2&4), upright bass root-fifth (GM 32), fiddle hook, stomps. TAP 13 = fiddle double-stop + clap;
    send 13.75 = bell; cut 16.5; END 17 = G chord ring + lighter groove."""
    B = 60 / 120; g = lambda b: b * B; END = 17; DROP = 8; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (7.5 <= b < 8) or (16.5 <= b < 17)
    prog = [(43, [55, 59, 62]), (43, [55, 59, 62]), (36, [55, 60, 64]), (38, [54, 57, 62])]  # G G C D (4 beats each)
    ch = lambda b: prog[int(b // 4) % 4]
    roll = [0, 1, 2, 3, 1, 2, 3, 2]  # forward roll over chord tones + octave
    bj_pre, bj_post = [], []
    for i in range(0, NB * 4):
        b = i / 4
        if cut(b) or b > END + 6 or (13 <= b < 13.5): continue
        r, c = ch(b); tones = c + [c[0] + 12]
        m = tones[roll[i % 8]] + 12
        (bj_post if b >= DROP else bj_pre).append((g(b), m, .2, 92 if b >= DROP else 78))
    pre = sf_part(bj_pre, secs, 0, 105, gain=-2, rev=25)
    # filter opens during the push-in
    n1 = int(g(4) * SR); n2 = int(g(7.5) * SR)
    pre_dark = lpf(pre, 900); pre_open = lpf(pre, 3800)
    wmix = np.zeros(M.N); wmix[n1:n2] = np.linspace(0, 1, n2 - n1); wmix[n2:] = 1
    M.bus['banjo_pre'] = pre_dark * (1 - wmix[:, None]) + pre_open * wmix[:, None]
    M.bus['banjo'] = sf_part(bj_post, secs, 0, 105, gain=-2, rev=25)
    xy = []
    for k, b0 in enumerate((.5, 1.25, 2)):
        top = 86 - k * 2
        xy += [(g(b0) + j * g(.25), m, .4, 100) for j, m in enumerate((top, top - 3, top - 5))]
    M.bus['xylo'] = sf_part(xy, secs, 0, 13, gain=-2, rev=40)
    fid = [(g(3), 62, 1.6 * B, 90), (g(3.5), 61, 1.2 * B, 70)]
    hook = [(8, 71, .5), (8.5, 74, .5), (9, 76, .5), (9.5, 74, .5), (10, 71, 1), (11, 67, 1), (12, 69, .5), (12.5, 71, .5),
            (14, 74, .5), (14.5, 76, .5), (15, 79, 1.5)]
    fid += [(g(b), m, d * B * .95, 100) for b, m, d in hook]
    fid += [(g(13) + .01, 67, .5, 112), (g(13), 74, .5, 112)]
    fid += [(g(END), 67, 1.6, 100), (g(END) + .01, 74, 1.6, 100), (g(END) + .02, 79, 1.6, 100)]
    M.bus['fiddle'] = sf_part(fid, secs, 0, 110, gain=-2, rev=40)
    hm = [(g(3.25), 60, .9 * B, 92)]
    M.bus['harm'] = sf_part(hm, secs, 0, 22, gain=-3, rev=50)
    bs = []
    for i in range(0, NB * 2):
        b = i / 2
        if cut(b) or b > END + 6: continue
        lite = b >= END
        r = ch(b)[0]
        if b < DROP:
            if b % 2 == 0: M.add('drums', g(b), kick(.4, 50), .45); M.kicks.append(g(b))
            if b >= 3.5 and b % 1 == 0: M.add('drums', g(b), rim(), .2, .3)
        else:
            if b % 2 == 0: M.add('drums', g(b), kick(.45, 50), .6 if lite else .9); M.kicks.append(g(b))
            if b % 2 == 1: M.add('drums', g(b), snare(), .35 if lite else .55, .05); M.add('drums', g(b), clap(), .25 if lite else .4)
            if b % 1 == .5: M.add('drums', g(b), hat(), .05 if lite else .08, -.3)
            if b % 1 == 0: bs.append((g(b), r + (7 if b % 2 == 1 else 0), .45 * B, 100 if not lite else 80))
    M.bus['bass'] = sf_part(bs, secs, 0, 32, gain=-2, rev=15)
    bell = [(g(13.75), 91, .6, 100), (g(13.75) + .1, 98, .8, 92)]
    M.bus['bell'] = sf_part(bell, secs, 0, 9, gain=-3, rev=50)
    for k in range(10): M.add('drums', g(6.25 + k * .125), snare(), .04 + k * .03, -.2 + k * .04)
    M.add('drums', g(3.5), rim(), .4)
    for b in (DROP, END): M.add('drums', g(b), crash(), .1, .2)
    M.add('drums', g(13), clap(), .5)
    G = dict(banjo_pre=2.9, banjo=1.6, xylo=3.2, fiddle=2.0, harm=3.0, drums=.8, bass=1.3, bell=4.0)
    for k, v in G.items(): M.bus[k] = M.bus[k] * v
    sc = M.sidechain(.25)
    for k in ('banjo', 'bass'): M.bus[k] = M.bus[k] * (0.75 + 0.25 * sc)
    fx = [(0.0, 'whoosh', .1, 0, {'d': .4, 'low': True})] + [(g(b), 'whoosh', .08, 0, {'d': .25, 'low': True}) for b in (.5, 1.25, 2)] + \
         [(g(3), 'impact', .14, 0), (g(DROP), 'riser', .14, 0, {'d': .9}), (g(DROP), 'impact', .26, 0), (g(10), 'whoosh', .1, -.2, {'d': .5}),
          (g(13) - .03, 'tap', .7, 0), (g(13), 'haptic', .2, 0), (g(13.75), 'send', .35, .3), (g(END), 'impact', .26, 0), (g(END) + .45, 'digits', .22, 0)]
    if '--dump' in sys.argv: return dump(M)
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('68', 'all'): print(reel68())
    if w in ('69', 'all'): print(reel69())
