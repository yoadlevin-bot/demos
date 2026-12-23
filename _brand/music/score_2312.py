"""Scores for the 23.12 reels (music3). python3 score_2312.py [58|59|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def reel58(video='../out/reel58_raw.mp4', out='../out/REEL-2026-12-23.mp4'):
    """Vets, the mistake (magnifier). 122 bpm.
    HUNT (beats 0-5.5): F minor investigation: low string drone F/C (GM 49), heartbeat sub-kick on every beat, quiet 16th ticks,
    a filtered pluck arp that climbs and opens as the lens hunts; ring 1.5 = low piano cluster; lens in 2.5 = celesta glint up;
    FOUND 4 = piano cluster + string swell; half-beat SILENCE 5.5; DROP 6 (the fix wipes in) = PIANO HOUSE in Ab major
    (Ab | Fm | Db | Eb): four-on-floor, claps 2&4, offbeat open hats, syncopated house-piano chords (GM 0), synth bass (GM 38),
    choir pad (GM 52) on the drop; pull-back 10 = whoosh; snare roll 11-12, TAP 12 = piano stab + clap, bubble 12.5 = vibes;
    half-beat cut 17.5, END 18 = big Ab chord + crash, groove continues lighter."""
    B = 60 / 122; g = lambda b: b * B; END = 18; DROP = 6; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (17.5 <= b < 18) or (5.5 <= b < 6)
    # ---------- HUNT ----------
    dr = [(0, 41, g(5.5), 70), (0, 48, g(5.5), 64), (g(4), 53, g(1.5), 74), (g(4), 56, g(1.5), 70)]
    M.bus['drone'] = sf_part(dr, secs, 0, 49, gain=-2, rev=45)
    for i in range(0, 6):
        M.add('hunt', g(i), kick(.45, 44), .55); M.add('hunt', g(i) + .17, kick(.3, 44), .28)
    for i in range(0, 22):
        b = i / 4
        if b >= 5.5: break
        M.add('hunt', g(b), hat(), .03 + .02 * (i % 4 == 0), .3 if i % 2 else -.3)
    arp_notes = [53, 56, 60, 63, 65, 68, 72, 75]
    for i in range(0, 22):
        b = i / 4
        if b >= 5.5: break
        m = arp_notes[(i % 4) + min(4, i // 6)]
        x = pluck(m, .3); x = lpf(x, 700 + 3200 * (b / 5.5))
        M.add('arp', g(b), x, .9, .25 if i % 2 else -.25)
    cl = [(g(1.5), m, .9, 96) for m in (29, 36, 37, 41)] + [(g(4), m, 1.2, 112) for m in (29, 36, 37, 41, 48)]
    M.bus['clus'] = sf_part(cl, secs, 0, 0, gain=-1, rev=40)
    gl = [(g(2.5) + k * .05, m, .5, 84) for k, m in enumerate((77, 80, 84, 89))]
    M.bus['glint'] = sf_part(gl, secs, 0, 8, gain=-3, rev=60)
    # ---------- DROP: piano house ----------
    prog = [(44, [60, 63, 68, 72]), (41, [60, 65, 68, 72]), (49, [61, 65, 68, 73]), (51, [63, 67, 70, 74])]
    ch = lambda b: prog[int((b - DROP) // 2) % 4]
    for i in range(DROP, NB):
        b = float(i)
        if cut(b): continue
        lite = b >= END
        M.add('drums', g(b), kick(.38, 52), .62 if lite else .95); M.kicks.append(g(b))
        if i % 2 == 1 and not (11 <= b < 12): M.add('drums', g(b), clap(), .22 if lite else .4)
        if not cut(b + .5): M.add('drums', g(b + .5), hat(open_=True), .045 if lite else .07, .3)
        for q in (.25, .75):
            if not cut(b + q): M.add('drums', g(b + q), hat(), .03, -.3)
    for k in range(8): M.add('drums', g(11 + k * .125), snare(), .08 + k * .035, -.2 + k * .05)
    # house piano: hits on 0, .75, 1.5 of every 2 beats
    pn = []
    for bar in range(DROP, NB, 2):
        for o in (0, .75, 1.5):
            b = bar + o
            if cut(b) or b > END + 2.5 or (11.5 <= b < 12): continue
            v = 104 if b < END else 80
            for j, m in enumerate(ch(b)[1]): pn.append((g(b) + j * .004, m, .32 * B, v))
    pn += [(g(12), m, .4 * B, 118) for m in (68, 72, 75, 80)]
    pn += [(g(END), m, 1.6 * B, 116) for m in (56, 60, 63, 68, 72, 75)]
    M.bus['piano'] = sf_part(pn, secs, 0, 0, gain=-1, rev=30)
    bs = []
    for bar in range(DROP, NB, 2):
        r = ch(bar)[0]
        for o, m in ((0, r), (.5, r + 12), (1, r), (1.5, r + 12)):
            b = bar + o
            if cut(b): continue
            bs.append((g(b) + .01, m - 12 if m > 50 else m, .4 * B, 108 if b < END else 86))
    M.bus['bass'] = sf_part(bs, secs, 0, 38, gain=-1, rev=8)
    pad = [(g(DROP), m, g(4), 80) for m in (56, 60, 63)] + [(g(END), m, 3, 76) for m in (56, 63, 68)]
    M.bus['choir'] = sf_part(pad, secs, 0, 52, gain=-2, rev=60)
    bl = [(g(12.5), 84, .6, 100), (g(12.5) + .1, 87, .7, 96)]
    M.bus['bell'] = sf_part(bl, secs, 0, 11, gain=-3, rev=50)
    for b in (DROP, END): M.add('drums', g(b), crash(), .08, .2)
    M.bus['drone'] *= 1.4; M.bus['hunt'] = M.bus['hunt'] * 1.0; M.bus['arp'] *= .8; M.bus['clus'] *= 1.1; M.bus['glint'] *= 1.2
    M.bus['piano'] *= 4.8; M.bus['bass'] *= .85; M.bus['choir'] *= 2.0; M.bus['bell'] *= 1.0; M.bus['drums'] *= .85
    sc = M.sidechain(.4)
    for k in ('bass', 'piano', 'choir'): M.bus[k] = M.bus[k] * (0.6 + 0.4 * sc)
    fx = [(g(1.5), 'marker', .16, .3), (g(4), 'marker', .18, -.3), (g(DROP), 'whoosh', .3, -.5, {'up': True, 'd': .45}),
          (g(DROP), 'riser', .18, 0, {'d': .9}), (g(10), 'whoosh', .18, 0, {'low': True, 'd': .6}),
          (g(12) - .03, 'tap', .7, 0), (g(12), 'haptic', .2, 0), (g(12.5), 'send', .36, .3),
          (g(END), 'impact', .33, 0), (g(END) + .45, 'digits', .24, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def gsnare():
    d = .32; t = T(d); n = bpf(rng.standard_normal(len(t)), 1200, 9000)
    gate = (t < .16).astype(float) * np.exp(-t * 4) + (t >= .16) * np.exp(-(t - .16).clip(0) * 80) * .6
    return (n * gate * .7 + np.sin(2 * np.pi * 200 * t) * np.exp(-t * 25) * .45)


def snap():
    d = .12; t = T(d); return bpf(rng.standard_normal(len(t)), 1800, 5500) * np.exp(-t * 90) * 1.1


def reel59(video='../out/reel59_raw.mp4', out='../out/REEL2-2026-12-23.mp4'):
    """Cosmeticians, 'אינסטגרם זה לא אתר' build. NEW JACK SWING 104 bpm, Bb minor (Bbm9 | Gbmaj7 | Ab6 | F7).
    0-3: three question cards = a rising music-box question figure each (beats 0/1/2) over a soft pad + finger snaps, swung 16th hats;
    tablet arrives 3 = whoosh + kick enters; hero 4 = slap bass; price 5 = orchestra hit; hours 6 = swung EP chords; WA 7 = gated snare
    fill; half-beat stop 7.5; DROP 8 (phone flips to the site) = full NJS: swung kick, gated snare 2&4, 16th shuffle hats, slap bass,
    EP, orch stabs, saw-lead hook; push 10 whoosh; TAP 12 = orch hit + clap; bubble 12.5 = music box; half-beat cut 18.5; END 19."""
    B = 60 / 104; g = lambda b: b * B; END = 19; DROP = 8; secs = g(END) + 3.3; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (18.5 <= b < 19) or (7.5 <= b < 8)
    sw = lambda b: g(b) + (B * .07 if abs((b * 4) % 2 - 1) < 1e-6 else 0)
    prog = [(46, [61, 65, 68, 72]), (42, [61, 65, 66, 70]), (44, [60, 63, 65, 68]), (41, [60, 63, 65, 69])]
    ch = lambda b: prog[int(b // 2) % 4]
    # intro pad + snaps + hats
    pd = [(0, m, g(8), 70) for m in (58, 61, 65, 68)]
    M.bus['pad'] = sf_part(pd, secs, 0, 89, gain=-2, rev=50)
    for i in range(0, 8):
        if i % 2 == 1: M.add('drums', g(i), snap(), .35, .2)
    for i in range(0, NB * 4):
        b = i / 4
        if cut(b): continue
        v = .02 if b < 3 else (.03 if i % 2 else .045)
        if b >= END: v *= .7
        M.add('drums', sw(b), hat(), v, .3 if i % 2 else -.2)
    qb = [(g(q) + k * B / 4, m, .5, 96) for q, base in ((0, 70), (1, 72), (2, 73)) for k, m in enumerate((base, base + 3, base + 7))]
    qb += [(g(12.5), 89, .6, 100), (g(12.5) + .09, 85, .6, 96)]
    M.bus['box'] = sf_part(qb, secs, 0, 10, gain=-2, rev=55)
    # drums from 3 (kick) / DROP (full)
    for bar in range(3, NB, 2):
        for o in ((0, .75, 1.25) if bar < DROP else (0, .75, 1.25, 1.75)):
            b = bar + o
            if cut(b) or b < 3: continue
            M.add('drums', sw(b), kick(.36, 50), (.55 if b < DROP else .9) * (.65 if b >= END else 1)); M.kicks.append(sw(b))
        for o in (1,):
            b = bar + o
            if b >= DROP and not cut(b) and not (11 <= b < 12): M.add('drums', g(b), gsnare(), .5 if b < END else .3)
            if b >= DROP and not cut(b) and not (11 <= b < 12): M.add('drums', g(b), clap(), .15)
    for k in range(6): M.add('drums', g(7 + k * .0833), gsnare(), .12 + k * .05, -.2 + k * .08)
    for k in range(8): M.add('drums', g(11 + k * .125), snare(), .08 + k * .035, -.2 + k * .05)
    # slap bass from 4
    bs = []
    for bar in range(4, NB, 2):
        r = ch(bar)[0]
        for o, m, d in ((0, r, .4), (.75, r, .2), (1, r + 12, .2), (1.25, r + 10, .2), (1.75, r + 7, .2)):
            b = bar + o
            if cut(b) or (bar < DROP and o > 1): continue
            bs.append((sw(b), m, d * B, 110 if b < END else 88))
    M.bus['bass'] = sf_part(bs, secs, 0, 36, gain=-1, rev=10)
    # orchestra hits: 5, then 'and of 4' after the drop, tap, end
    oh = [(g(5), m, .5, 112) for m in (58, 65, 70)]
    for bar in range(DROP, NB, 2):
        b = bar + 1.75
        if cut(b) or b > END: continue
        oh += [(sw(b), m, .25 * B, 100) for m in ch(bar)[1][:3]]
    oh += [(g(12), m, .5, 118) for m in (58, 65, 70)] + [(g(END), m, 1.2, 116) for m in (46, 58, 61, 65)]
    M.bus['orch'] = sf_part(oh, secs, 0, 55, gain=-2, rev=35)
    # EP chords from 6, swung
    ep = []
    for bar in range(6, NB, 2):
        for o in (0, .5, 1.25):
            b = bar + o
            if cut(b) or b > END + 2.5: continue
            ep += [(sw(b) + j * .005, m, .3 * B, 92 if b < END else 76) for j, m in enumerate(ch(bar)[1])]
    M.bus['ep'] = sf_part(ep, secs, 0, 5, gain=-2, rev=30)
    hook = [(0, 77, .5), (.75, 80, .25), (1, 82, .5), (1.75, 80, .25), (2, 77, .75), (3, 73, .5), (3.5, 75, .5)]
    ld = [(sw(DROP + o), m, d * B, 96) for o, m, d in hook] + [(sw(13 + o), m, d * B, 92) for o, m, d in hook]
    ld += [(sw(15 + o), m, d * B, 90) for o, m, d in hook if 15 + o < 18.5]
    M.bus['lead'] = sf_part(ld, secs, 0, 81, gain=-3, rev=40)
    for b in (DROP, END): M.add('drums', g(b), crash(), .08, .2)
    M.bus['pad'] *= 1.0; M.bus['box'] *= 1.6; M.bus['bass'] *= 2.6; M.bus['orch'] *= 2.0; M.bus['ep'] *= 2.2; M.bus['lead'] *= 3.2; M.bus['drums'] *= .7
    sc = M.sidechain(.35)
    for k in ('bass', 'ep', 'pad'): M.bus[k] = M.bus[k] * (0.65 + 0.35 * sc)
    fx = [(g(3), 'whoosh', .25, -.5, {'d': .45}), (g(5) - .1, 'whoosh', .12, .3, {'d': .25}), (g(6) - .1, 'whoosh', .12, -.3, {'d': .25}),
          (g(7) - .1, 'whoosh', .12, 0, {'d': .25}), (g(DROP), 'riser', .18, 0, {'d': .9}), (g(10), 'whoosh', .18, 0, {'low': True, 'd': .6}),
          (g(12) - .03, 'tap', .7, 0), (g(12), 'haptic', .2, 0), (g(12.5), 'send', .34, .3), (g(END), 'impact', .33, 0), (g(END) + .45, 'digits', .24, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def busdump(fn):
    import music3
    orig = music3.finish
    def f(mix, *a, **k):
        for n, b in mix.bus.items(): print(n, round(20 * np.log10(np.sqrt((b ** 2).mean()) + 1e-9), 1))
        return orig(mix, *a, **k)
    globals()['finish'] = f; r = fn(); globals()['finish'] = orig; return r


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('58', 'all'): print(busdump(reel58))
    if w in ('59', 'all'): print(busdump(reel59))
