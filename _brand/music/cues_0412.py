"""Event-by-event sound cues for 04.12 reels (sfx2). Every on-screen event has a sound."""
import sys; sys.path.insert(0, '.')
from sfx2 import render_mix

def lines_in(t0, n=3, pan=.35, step=0.08, g=.55):
    return [(t0 + i * step + 0.05, 'line', g, pan) for i in range(n)] + [(t0 + (n - 1) * step + 0.3, 'tick', .35, pan)]
def lines_out(t0, pan=.35): return [(t0, 'out', .35, pan)]

# REEL34 vets (T=12.6)
r34 = [(0.0, 'slam', .75, .3), (0.05, 'modem', .5, 0), (0.15, 'focus', .55, 0),
       (0.7, 'marker', .7, 0), (1.02, 'pop', .6, -.35), (1.1, 'error', .55, 0),
       *lines_out(2.2), (2.2, 'tick', .3, 0), (2.25, 'whoosh', .55, 0, {'d': .45}), *lines_in(2.4),
       (2.9, 'marker', .7, 0), (3.22, 'pop', .6, -.35), (3.3, 'error', .55, 0),
       (4.3, 'tick', .3, 0), *lines_out(4.6), (4.4, 'whoosh', .75, 0, {'d': .65, 'low': True}),
       *lines_in(4.8), (4.8, 'flip', .6, .4),
       (5.1, 'laser', .6, 0), (5.8, 'sparkle', .5, .1), (5.85, 'success', .35, 0),
       *lines_out(6.8), *lines_in(7.0),
       (7.38, 'tap', .85, -.25), (7.4, 'haptic', .5, -.25), (7.62, 'send', .55, .15), (7.8, 'notify', .55, .15),
       (8.7, 'whoosh', .6, 0, {'d': .4}), (8.92, 'riser', .45, 0), (8.92, 'impact', .8, 0),
       (8.98, 'pop', .5, .4), (9.1, 'slam', .55, .3), (9.32, 'tick', .45, .4), (9.5, 'digits', .7, 0), (9.55, 'pop', .35, 0),
       (9.78, 'line', .45, .2), (9.98, 'pop', .4, .3), (12.2, 'whoosh', .35, 0, {'d': .4, 'up': True})]

r34 += [(1.3 + i * 0.5, 'clock', .5, .0, {'tock': bool(i % 2)}) for i in range(2)]  # waiting on the old site
r34 += [(3.55 + i * 0.5, 'clock', .5, .0, {'tock': bool(i % 2)}) for i in range(2)]
r34 += [(6.05, 'scroll', .55, 0), (6.5, 'twinkle', .3, .2)]
r34 += [(10.3 + i * 0.55, 'pulse', .55 - i * 0.07, 0) for i in range(4)] + [(10.32 + i * 0.55, 'tick', .12, 0) for i in range(4)]

# REEL35 pilates hanukkah (T=12.4)
r35 = [(0.0, 'ignite', .75, .75), (0.02, 'slam', .55, .3), (0.05, 'scan', .45, 0),
       *[(a + 0.04, 'block', .55, 0, {'step': i}) for i, a in enumerate([0.05, 0.3, 0.55, 0.8, 1.05])],
       (1.25, 'success', .45, 0), (1.3, 'sparkle', .3, 0),
       *lines_out(2.6), *lines_in(2.8), (2.8, 'whoosh', .3, .3, {'d': .35}),
       *lines_out(5.0), *lines_in(5.2),
       (5.68, 'tap', .85, -.2), (5.7, 'haptic', .5, -.2), (5.9, 'send', .55, .15), (6.05, 'notify', .55, .15),
       (7.5, 'whoosh', .55, 0, {'d': .4}), (7.72, 'riser', .4, 0), (7.72, 'impact', .7, 0),
       (7.78, 'pop', .45, .4), (7.85, 'sparkle', .35, .4), (7.95, 'slam', .55, .3), (8.12, 'tick', .45, .4),
       (8.3, 'digits', .7, 0), (8.6, 'line', .45, .2), (8.8, 'pop', .4, .3), (10.5, 'ignite', .25, .75),
       (12.1, 'whoosh', .3, 0, {'d': .4, 'up': True})]
r35 += [(1.9, 'twinkle', .35, .75), (3.4, 'scroll', .45, 0), (3.9, 'twinkle', .3, .75), (4.6, 'twinkle', .3, .7), (6.6, 'twinkle', .3, .75)]
r35 += [(9.2 + i * 0.6, 'pulse', .5 - i * 0.07, 0) for i in range(4)] + [(9.6, 'twinkle', .3, .75), (11.2, 'twinkle', .28, .75)]

if __name__ == '__main__':
    which = sys.argv[1:] or ['34', '35']
    if '34' in which: render_mix('../out/reel34_raw.mp4', r34, '../out/REEL-2026-12-04.mp4', bed='air')
    if '35' in which: render_mix('../out/reel35_raw.mp4', r35, '../out/REEL2-2026-12-04.mp4', bed='flame')
