"""Scores for the 13.12 reels (music3). python3 score_1312.py [48|49|all]"""
import sys, numpy as np
sys.path.insert(0, '.')
from music3 import *


def snap():
    """finger snap: short bright noise burst + a tiny tonal click."""
    d = .12; t = T(d)
    return bpf(rng.standard_normal(len(t)), 1800, 7000) * np.exp(-t * 70) * .9 + np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 160) * .25


def reel48(video='../out/reel48_raw.mp4', out='../out/REEL-2026-12-13.mp4'):
    """Accountants timestamp POV (20:14 -> 20:17), reservists. NEO-SOUL / R&B 84 bpm, Eb major (Ebmaj9 | Cm9 | Abmaj9 | Bb9sus).
    The groove builds one layer per minute flip (= one layer per step of the client's journey):
    20:14 (beats 0-3, search): Rhodes chords + finger snaps on 2&4 + a soft clock tick on 8ths; result card (2.5) = vibes note.
    20:15 (beat 3, phone rises): lazy kick/snare (swung) + sub bass enter. 20:16 (beat 5, services): muted-guitar licks (GM 28) join.
    20:17 (beat 7, push): snare drag + riser; TAP on 8 = DROP: open hats, claps layered on snare, brass stab (GM 61), busier bass;
    bubble 8.5 = vibes chime. Offer (11) = horn line. Half-beat cut 13.5, END on 14 = Abmaj9 ring + soft crash, lighter groove."""
    B = 60 / 84; g = lambda b: b * B; END = 14; DROP = 8; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    SW = .06 * B  # swing on off-16ths
    cut = lambda b: (13.5 <= b < 14) or (7.75 <= b < 8)
    prog = [(39, [51, 55, 58, 62, 65]), (36, [48, 51, 55, 58, 62]), (44, [48, 51, 55, 58, 60]), (46, [51, 56, 58, 60, 63])]
    ch = lambda b: prog[int(b // 2) % 4]
    # Rhodes: chord on 1 + push on the 'and' of 2 (neo-soul anticipation)
    rh = []
    for bar in range(0, NB, 2):
        for o, d, v in ((0, 1.4, 74), (1.5, .45, 66)):
            b = bar + o
            if cut(b) or (END < b < END + 1.5): continue
            vv = v + (8 if b >= DROP else 0)
            dd = (2.2 if b == END else d) * B
            for j, m in enumerate(ch(b)[1]): rh.append((g(b) + j * .018, m, dd, vv))
    M.bus['rh'] = sf_part(rh, secs, 0, 4, gain=-2, rev=40)
    # snaps 2&4 from the start, clock tick 8ths until the drop
    for i in range(NB):
        if i % 2 == 1 and not cut(i): M.add('perc', g(i), snap(), .32 if i < 3 else .22, .35)
    for i in range(0, DROP * 2):
        b = i / 2
        if b >= 7: break
        M.add('perc', g(b), rim(), .05 if i % 2 else .08, -.5)
    # drums from 20:15 (beat 3)
    for i in range(3 * 4, NB * 4):
        b = i / 4
        if cut(b): continue
        lite = b >= END; full = b >= DROP
        pos = i % 8  # 2-beat bar in 16ths
        if pos in (0, 5) or (full and pos == 7):
            M.add('drums', g(b) + (SW if i % 2 else 0), kick(.4, 50), .55 if lite else .85); M.kicks.append(g(b))
        if pos == 4:
            M.add('drums', g(b), snare(), .32 if lite else .5, .05)
            if full and not lite: M.add('drums', g(b) + .012, clap(), .28, -.1)
        if i % 2 == 0 or full:
            M.add('drums', g(b) + (SW if i % 2 else 0), hat(open_=(full and pos == 6)), (.05 if i % 2 else .07) * (1.2 if full else 1), .3)
    # snare drag into the tap
    for k in range(6): M.add('drums', g(7 + k * .125), snare(), .06 + k * .03, -.2 + k * .06)
    # sub bass from 20:15, busier after the drop
    bs = []
    for bar in range(3 if 3 % 2 == 0 else 2, NB, 2):
        r = ch(bar)[0]
        pat = ((0, r, 1.2), (1.5, r, .4)) if bar < DROP else ((0, r, .7), (.75, r + 12, .2), (1, r + 7, .45), (1.5, r + 10, .4))
        for o, m, d in pat:
            b = bar + o
            if b < 3 or cut(b): continue
            bs.append((g(b) + (SW if (o * 4) % 2 else 0), m, d * B, 104 if b < END else 84))
    M.bus['bass'] = sf_part(bs, secs, 0, 33, gain=-1, rev=10)
    # muted guitar licks from 20:16 (beat 5)
    gl = []
    lick = [(0, 70), (.25, 72), (.5, 75), (1, 74), (1.25, 72), (1.75, 70)]
    for bar in range(5, NB, 2):
        if bar >= END: break
        for o, m in lick:
            b = bar + o
            if cut(b) or (7 <= b < DROP): continue
            gl.append((g(b) + (SW if (o * 4) % 2 else 0), m, .22 * B, 86))
    M.bus['gtr'] = sf_part(gl, secs, 0, 28, gain=-2, rev=30)
    # vibes: result card + bubble chime + end
    vb = [(g(2.5), 79, .9, 96), (g(2.5) + .11, 82, .9, 90), (g(8.5), 82, .8, 100), (g(8.5) + .09, 86, .8, 96), (g(8.5) + .18, 89, 1.2, 96),
          (g(END), 79, 1.6, 90), (g(END) + .08, 84, 1.6, 86)]
    M.bus['vib'] = sf_part(vb, secs, 0, 11, gain=-2, rev=50)
    # brass: stab on the drop, short horn line on the offer
    br = [(g(DROP), m, .35 * B, 104) for m in (63, 67, 70, 74)]
    for o, m, d in ((0, 70, .5), (.5, 72, .5), (1, 75, 1), (2, 74, .5), (2.5, 72, .5), (3, 70, .75)):
        br.append((g(11 + o), m, d * B, 92))
    br += [(g(END), m, 1.4 * B, 96) for m in (60, 63, 67, 70)]
    M.bus['brass'] = sf_part(br, secs, 0, 61, gain=-2, rev=45)
    M.add('drums', g(END), crash(), .05, .2); M.add('drums', g(DROP), crash(), .05, -.2)
    M.bus['rh'] *= 1.1; M.bus['perc'] *= 8.0; M.bus['drums'] *= .75; M.bus['bass'] *= 1.3; M.bus['gtr'] *= 2.4; M.bus['vib'] *= .9; M.bus['brass'] *= 2.2
    sc = M.sidechain(.3)
    for k in ('bass', 'rh'): M.bus[k] = M.bus[k] * (0.7 + 0.3 * sc)
    fx = [(0.0, 'whoosh', .1, 0, {'d': .3}), (g(.2), 'type', .0, 0) if False else (g(.2), 'tick', .05, -.3),
          (g(3), 'flip', .3, .4), (g(3), 'whoosh', .14, -.4, {'up': True, 'd': .4}), (g(5), 'flip', .3, .4), (g(5) + .2, 'scroll', .08, -.4),
          (g(7), 'flip', .3, .4), (g(DROP) - .03, 'tap', .6, -.4), (g(DROP), 'haptic', .2, -.4), (g(8.5), 'send', .3, .4),
          (g(END), 'impact', .2, 0), (g(END) + .45, 'digits', .2, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


def reel49(video='../out/reel49_raw.mp4', out='../out/REEL2-2026-12-13.mp4'):
    """Photographers 'the mistake'. 87 bpm grid. TENSION (beats 0-7.5), E phrygian: low string drone E2, a muted heartbeat sub on every beat,
    16th ticking hats, a filtered pluck arpeggio that climbs and opens up toward the stop; each zoom = whoosh, each ring = low dissonant
    piano cluster (E2+F2+B2) + marker. 7.5 = half-beat of silence (tension stop). DROP on 8 (the develop wipe) = LIQUID DRUM & BASS at 174
    (two-step break: kick 0 / snare .5 / ghost kick 1.25 / snare 1.5 in 87-beat units, shuffled 16ths), sub bass, warm string pad and Rhodes stabs
    on Em9 | Cmaj9 | G6 | D/F#, bright piano arpeggio; gallery scroll 10-11.4 = rising piano run; TAP 12 = piano stab + tap; bubble 12.5 = celesta;
    half-beat cut 15.5, END on 16 = Cmaj9 ring + soft crash, lighter break under the number."""
    B = 60 / 87; g = lambda b: b * B; END = 16; DROP = 8; secs = g(END) + 3.45; M = Mix(secs); NB = int(secs / B) + 1
    cut = lambda b: (15.5 <= b < 16) or (7.5 <= b < 8)
    # ---------- tension ----------
    M.bus['drone'] = sf_part([(0, 40, g(7.5), 90), (0, 47, g(7.5), 70), (g(4), 52, g(3.5), 60)], secs, 0, 49, gain=-2, rev=50)
    for i in range(0, 8):
        if not cut(i): M.add('pulse', g(i), kick(.45, 44), .55 if i % 2 == 0 else .35)
    for i in range(0, 30):
        b = i / 4
        if b >= 7.5: break
        M.add('tick', g(b), hat(), (.05 if i % 4 else .09) * (1 + b / 8), (-.4, .4)[i % 2])
    for i in range(0, 30):
        b = i / 4
        if b >= 7.5: break
        notes = [52, 55, 59, 60, 64, 67]; m = notes[i % 6] + (12 if b >= 5 else 0)
        x = pluck(m, .3); x = lpf(x, 900 + 3500 * (b / 7.5))
        M.add('arp', g(b), x, .12 + .1 * (b / 7.5), (-.35, .35)[i % 2])
    cl_ = []
    for b in (.4, 3.25, 5.25): cl_ += [(g(b), m, .9, 100) for m in (28, 29, 35)]
    M.bus['clust'] = sf_part(cl_, secs, 0, 0, gain=-2, rev=35)
    # ---------- liquid dnb ----------
    prog = [(28, [52, 55, 59, 62, 66]), (24, [52, 55, 59, 62, 64]), (31, [50, 55, 59, 62, 64]), (30, [50, 54, 57, 62, 66])]
    ch = lambda b: prog[int((b - DROP) // 2) % 4]
    for bar in range(DROP, NB, 2):
        for o, kind in ((0, 'k'), (.5, 's'), (1.25, 'k'), (1.5, 's'), (1.75, 'g')):
            b = bar + o
            if cut(b): continue
            lite = b >= END
            if kind == 'k': M.add('drums', g(b), kick(.35, 52), .55 if lite else .85); M.kicks.append(g(b))
            elif kind == 's': M.add('drums', g(b), snare(), .32 if lite else .5, .05); (not lite) and M.add('drums', g(b) + .008, clap(), .16, -.1)
            else: M.add('drums', g(b), snare(), .1, .2)
    for i in range(DROP * 8, NB * 8):
        b = i / 8
        if cut(b) or (b >= END and i % 2): continue
        M.add('drums', g(b) + (.012 if i % 2 else 0), hat(), .035 if i % 2 else .06, (-.3, .3)[i % 2])
    bs = []
    for bar in range(DROP, NB, 2):
        r = ch(bar)[0] + 12
        for o, d in ((0, 1.1), (1.25, .7)):
            b = bar + o
            if not cut(b): bs.append((g(b), r, d * B, 110 if b < END else 90))
    M.bus['bass'] = sf_part(bs, secs, 0, 38, gain=-1, rev=5)
    pad = []
    for bar in range(DROP, NB, 2):
        if bar > END: break
        d = (2 if bar + 2 <= 15.5 else 15.5 - bar) * B if bar < END else 3 * B
        if d > 0: pad += [(g(bar), m, d, 80) for m in ch(bar)[1]]
    M.bus['pad'] = sf_part(pad, secs, 0, 49, gain=-2, rev=55)
    rh = []
    for bar in range(DROP, NB, 2):
        for o in (.75, 1.5):
            b = bar + o
            if cut(b) or b >= END: continue
            rh += [(g(b) + j * .01, m + 12, .3 * B, 84) for j, m in enumerate(ch(bar)[1][:4])]
    M.bus['rh'] = sf_part(rh, secs, 0, 4, gain=-2, rev=40)
    pn = []
    for i in range(DROP * 4, END * 4):
        b = i / 4
        if cut(b) or (11.75 <= b < 12.25): continue
        notes = ch(b)[1]; up = 12 if 10 <= b < 11.5 else 0
        pn.append((g(b), notes[(i * 2) % 5] + 12 + up + (12 if i % 8 == 7 else 0), .35 * B, 76))
    pn += [(g(12) + j * .01, m + 12, .8 * B, 100) for j, m in enumerate(ch(12)[1])]
    pn += [(g(END) + j * .02, m, 2.5 * B, 92) for j, m in enumerate([48, 55, 59, 62, 64, 71])]
    M.bus['piano'] = sf_part(pn, secs, 0, 0, gain=-2, rev=45)
    M.bus['cel'] = sf_part([(g(12.5), 83, .7, 100), (g(12.5) + .09, 86, .7, 96), (g(12.5) + .18, 90, 1.0, 96)], secs, 0, 8, gain=-2, rev=50)
    M.add('drums', g(DROP), crash(), .06, -.2); M.add('drums', g(END), crash(), .05, .2)
    M.bus['drone'] *= .9; M.bus['pulse'] *= .55; M.bus['tick'] *= 5.0; M.bus['arp'] *= 2.4; M.bus['clust'] *= 1.0
    M.bus['drums'] *= .75; M.bus['bass'] *= 1.0; M.bus['pad'] *= 1.1; M.bus['rh'] *= 1.4; M.bus['piano'] *= 1.8; M.bus['cel'] *= .8
    sc = M.sidechain(.35)
    for k in ('bass', 'pad'): M.bus[k] = M.bus[k] * (0.65 + 0.35 * sc)
    fx = [(0.0, 'whoosh', .16, 0, {'d': .35}), (g(.4), 'marker', .16, -.3), (g(3), 'whoosh', .16, .3, {'d': .35}), (g(3.25), 'marker', .16, .3),
          (g(5), 'whoosh', .16, -.3, {'d': .35}), (g(5.25), 'marker', .16, -.3), (g(DROP), 'riser', .2, 0, {'d': .9}),
          (g(DROP), 'whoosh', .26, 0, {'up': True, 'd': .5}), (g(DROP) + .05, 'sparkle', .12, 0), (g(10), 'scroll', .08, 0),
          (g(12) - .03, 'tap', .6, 0), (g(12), 'haptic', .2, 0), (g(12.5), 'send', .3, .4), (g(END), 'impact', .22, 0), (g(END) + .45, 'digits', .2, 0)]
    return mux(video, finish(M, out + '.wav', fx), out)


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w in ('48', 'all'): print(reel48())
    if w in ('49', 'all') and 'reel49' in globals(): print(reel49())
