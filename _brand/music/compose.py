"""Background tracks v2 (02.12.2026): real sampled instruments instead of raw synth.
Renders arranged MIDI-style parts with the GeneralUser GS SoundFont (free for commercial use, see LICENSE in
https://github.com/mrbumpy409/GeneralUser-GS) through tinysoundfont, then masters with ffmpeg.
Setup: pip install --break-system-packages --no-deps tinysoundfont ; git clone --depth 1 https://github.com/mrbumpy409/GeneralUser-GS <dir>
Usage: python3 compose.py <path/to/GeneralUser-GS.sf2> [track-name ...]
"""
import sys, subprocess, os, numpy as np, wave
import tinysoundfont as tsf
SR = 44100

# ---------- helpers ----------
def chord_notes(root, kind):
    iv = {'maj': [0, 4, 7], 'min': [0, 3, 7], 'maj7': [0, 4, 7, 11], 'min7': [0, 3, 7, 10], 'dom7': [0, 4, 7, 10], 'sus2': [0, 2, 7], 'add9': [0, 4, 7, 14]}[kind]
    return [root + i for i in iv]

class Song:
    def __init__(s, bpm, swing=0.0):
        s.bpm, s.swing, s.ev = bpm, swing, []
    def t(s, beat):  # beat -> seconds, with 8th-note swing
        b = beat
        frac = b % 1
        if s.swing and abs(frac - 0.5) < 1e-6: b += s.swing * 0.5
        return b * 60 / s.bpm
    def note(s, ch, key, beat, dur, vel):
        s.ev.append((s.t(beat), 1, ch, key, vel)); s.ev.append((s.t(beat + dur) - 0.005, 0, ch, key, 0))

def render(song, programs, secs, sf2, gain=-6):
    syn = tsf.Synth(gain=gain, samplerate=SR); sfid = syn.sfload(sf2)
    for ch, (bank, preset) in programs.items():
        syn.program_select(ch, sfid, bank, preset, is_drums=(ch == 9))
    for ch, cc in [(c, 91) for c in programs]:  # reverb send
        syn.control_change(ch, cc, 50 if ch != 9 else 20)
        syn.control_change(ch, 7, 78 if ch == 9 else 112)
    ev = sorted(song.ev, key=lambda e: (e[0], e[1]))
    out = []; pos = 0; i = 0; N = int(secs * SR)
    while pos < N:
        nxt = int(ev[i][0] * SR) if i < len(ev) else N
        nxt = min(max(nxt, pos), N)
        if nxt > pos:
            out.append(np.frombuffer(syn.generate(nxt - pos), dtype=np.float32).copy()); pos = nxt
        while i < len(ev) and int(ev[i][0] * SR) <= pos:
            _, on, ch, key, vel = ev[i]
            (syn.noteon(ch, key, vel) if on else syn.noteoff(ch, key)); i += 1
        if i >= len(ev) and pos < N:
            out.append(np.frombuffer(syn.generate(N - pos), dtype=np.float32).copy()); pos = N
    a = np.concatenate(out).reshape(-1, 2)
    return a

def master(a, name):
    a = a / (np.max(np.abs(a)) + 1e-9) * 0.9
    wav = f'{name}.wav'
    w = wave.open(wav, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((a * 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af',
                    'highpass=f=30,acompressor=threshold=0.25:ratio=2.5:attack=10:release=120,loudnorm=I=-14:TP=-1.5:LRA=9',
                    '-ar', '44100', '-b:a', '192k', f'{name}.mp3'])
    os.remove(wav)

# drum keys (GM)
K, SN, CLAP, HH, OH, RIM, SHK, CRASH = 36, 38, 39, 42, 46, 37, 70, 49

def drums(s, bars, style):
    for b in range(bars):
        o = b * 4
        if style == 'four':
            for q in range(4): s.note(9, K, o + q, .2, 112)
            for q in (1, 3): s.note(9, CLAP, o + q, .2, 96)
            for e in range(8): s.note(9, HH if e % 2 else OH if e == 7 else HH, o + e * .5, .1, 70 if e % 2 else 50)
        elif style == 'lofi':
            for k in (0, 1.5, 2.75): s.note(9, K, o + k, .2, 100)
            for q in (1, 3): s.note(9, SN, o + q, .2, 78)
            for e in range(8): s.note(9, HH, o + e * .5, .1, 52 if e % 2 else 40)
        elif style == 'pop':
            for k in (0, 2, 2.5): s.note(9, K, o + k, .2, 110)
            for q in (1, 3): s.note(9, SN, o + q, .2, 92); s.note(9, CLAP, o + q, .2, 70)
            for e in range(16): s.note(9, HH, o + e * .25, .08, 64 if e % 2 == 0 else 36)
        elif style == 'soft':
            s.note(9, K, o, .2, 90); s.note(9, K, o + 2.5, .2, 80)
            for q in (1, 3): s.note(9, RIM, o + q, .2, 70)
            for e in range(8): s.note(9, SHK, o + e * .5, .1, 50 if e % 2 else 35)
    s.note(9, CRASH, 0, 1, 80)

def bass_line(s, ch, prog, bars, pattern, octave=36):
    for b in range(bars):
        r, kind = prog[b % len(prog)]
        for (beat, dur, deg, vel) in pattern:
            n = chord_notes(r, kind)
            key = octave + (n[deg % len(n)] % 12) + (12 if deg >= len(n) else 0)
            s.note(ch, key, b * 4 + beat, dur, vel)

def chords(s, ch, prog, bars, rhythm, octave=60, vel=72, inv=True):
    for b in range(bars):
        r, kind = prog[b % len(prog)]
        n = [octave + (x % 12) for x in chord_notes(r, kind)]
        if inv: n = sorted(x if x < octave + 8 else x - 12 for x in n)
        for (beat, dur) in rhythm:
            for x in n: s.note(ch, x, b * 4 + beat, dur, vel)

def melody(s, ch, notes, start_bar, bars, octave=72, vel=90):
    # notes: list of (beat_in_2bar_phrase, dur, semitone_offset) repeated each 2 bars
    for ph in range(start_bar, start_bar + bars, 2):
        for (beat, dur, st) in notes:
            s.note(ch, octave + st, ph * 4 + beat, dur, vel)

# ---------- tracks ----------
def t_uplift(sf2):  # bright pop, offers / giveaways
    s = Song(118); prog = [(0, 'maj'), (7, 'maj'), (9, 'min'), (5, 'maj')]; bars = 9
    drums(s, bars, 'four')
    bass_line(s, 1, prog, bars, [(0, .45, 0, 100), (.5, .45, 0, 80), (1.5, .45, 2, 90), (2, .45, 0, 100), (2.5, .45, 0, 80), (3.5, .45, 1, 90)])
    chords(s, 2, prog, bars, [(0, .4), (.75, .4), (1.5, .4), (2.5, .4), (3.25, .6)], vel=64)
    chords(s, 3, prog, bars, [(0, 3.9)], octave=55, vel=50)
    melody(s, 4, [(0, .5, 7), (.5, .5, 9), (1, 1, 12), (2, .5, 9), (2.5, .5, 7), (3, 1, 4), (4, .5, 7), (4.5, .5, 9), (5, .5, 12), (5.5, .5, 14), (6, 1.5, 16)], 1, 8, octave=72, vel=78)
    return s, {1: (0, 38), 2: (0, 4), 3: (0, 89), 4: (0, 11), 9: (128, 0)}, 16

def t_lofi(sf2):  # night / calm POV
    s = Song(84, swing=.33); prog = [(2, 'min7'), (7, 'dom7'), (0, 'maj7'), (9, 'min7')]; bars = 6
    drums(s, bars, 'lofi')
    bass_line(s, 1, prog, bars, [(0, 1.2, 0, 92), (1.5, .4, 2, 70), (2, 1.2, 0, 88), (3.5, .4, 1, 70)], octave=36)
    chords(s, 2, prog, bars, [(0, 1.4), (1.75, .6), (2.5, 1.4)], octave=60, vel=60)
    melody(s, 4, [(0, .75, 16), (1, .5, 14), (1.5, 1, 12), (4, .75, 9), (5, .5, 12), (5.5, 1.5, 14)], 0, 6, octave=60, vel=60)
    return s, {1: (0, 32), 2: (0, 4), 4: (0, 11), 9: (128, 0)}, 16

def t_drive(sf2):  # minor tech, search / mistakes / tension -> release
    s = Song(124); prog = [(9, 'min'), (5, 'maj'), (0, 'maj'), (7, 'maj')]; bars = 9
    drums(s, bars, 'four')
    bass_line(s, 1, prog, bars, [(e * .5, .4, 0 if e % 4 else 0, 96 if e % 2 == 0 else 72) for e in range(8)], octave=33)
    chords(s, 3, prog, bars, [(0, 3.9)], octave=57, vel=56)
    melody(s, 4, [(e * .5, .3, [12, 7, 3, 7, 12, 15, 12, 7][e]) for e in range(8)] + [(4 + e * .5, .3, [10, 7, 3, 7, 10, 14, 10, 7][e]) for e in range(8)], 0, 9, octave=69, vel=64)
    return s, {1: (0, 39), 3: (0, 90), 4: (0, 45), 9: (128, 0)}, 16

def t_ukulele(sf2):  # happy acoustic, giveaway / celebration
    s = Song(112); prog = [(0, 'maj'), (9, 'min'), (5, 'maj'), (7, 'maj')]; bars = 8
    drums(s, bars, 'soft')
    for b in range(bars):  # strummed nylon guitar
        r, kind = prog[b % 4]
        n = [60 + (x % 12) for x in chord_notes(r, kind)] + [64 + (chord_notes(r, kind)[0] % 12)]
        for (beat, v) in [(0, 90), (1, 70), (1.5, 76), (2.5, 70), (3, 84), (3.5, 66)]:
            for j, x in enumerate(sorted(n)): s.note(2, x, b * 4 + beat + j * .02, .45, v)
    bass_line(s, 1, prog, bars, [(0, .9, 0, 90), (2, .9, 2, 80), (3, .45, 1, 70)], octave=36)
    melody(s, 4, [(0, .5, 12), (.5, .5, 16), (1, .5, 19), (2, 1, 16), (4, .5, 14), (4.5, .5, 12), (5, 1, 9), (6, 1, 7)], 2, 6, octave=72, vel=70)
    return s, {1: (0, 33), 2: (0, 24), 4: (0, 9), 9: (128, 0)}, 16

def t_piano(sf2):  # clean corporate piano + strings, explainers / checklists
    s = Song(100); prog = [(5, 'maj7'), (7, 'sus2'), (9, 'min7'), (0, 'add9')]; bars = 7
    drums(s, bars, 'pop')
    for b in range(bars):
        r, kind = prog[b % 4]; n = [60 + (x % 12) for x in chord_notes(r, kind)]
        arp = sorted(n) + [sorted(n)[0] + 12]
        for e in range(8): s.note(2, arp[[0, 1, 2, 3, 2, 1, 2, 3][e] % len(arp)], b * 4 + e * .5, .45, 70 if e % 2 == 0 else 58)
    chords(s, 3, prog, bars, [(0, 3.95)], octave=48, vel=50, inv=False)
    bass_line(s, 1, prog, bars, [(0, 1.8, 0, 88), (2, 1.8, 0, 80)], octave=36)
    return s, {1: (0, 33), 2: (0, 0), 3: (0, 48), 9: (128, 0)}, 16

def t_marimba(sf2):  # playful pop, A/B / guess / Pixel
    s = Song(108); prog = [(2, 'min'), (7, 'maj'), (0, 'maj'), (9, 'min')]; bars = 8
    drums(s, bars, 'pop')
    for b in range(bars):
        r, kind = prog[b % 4]; n = sorted(60 + (x % 12) for x in chord_notes(r, kind))
        for (beat, j) in [(0, 0), (.5, 2), (.75, 1), (1.5, 2), (2, 0), (2.5, 2), (3, 1), (3.5, 2)]:
            s.note(2, n[j] + (12 if j == 2 else 0), b * 4 + beat, .3, 84)
    bass_line(s, 1, prog, bars, [(0, .4, 0, 96), (1.5, .4, 0, 80), (2, .4, 2, 90), (3, .4, 0, 86)], octave=36)
    chords(s, 3, prog, bars, [(0, 3.9)], octave=55, vel=40)
    return s, {1: (0, 38), 2: (0, 12), 3: (0, 89), 9: (128, 0)}, 16

TRACKS = {'levin-uplift': t_uplift, 'levin-lofi-night': t_lofi, 'levin-drive': t_drive,
          'levin-ukulele-sun': t_ukulele, 'levin-clean-piano': t_piano, 'levin-marimba-pop': t_marimba}

if __name__ == '__main__':
    sf2 = sys.argv[1]; names = sys.argv[2:] or list(TRACKS)
    for n in names:
        s, progs, secs = TRACKS[n](sf2)
        a = render(s, progs, secs + 1.5, sf2)
        # fade the tail
        L = int(1.2 * SR); a[-L:] *= np.linspace(1, 0, L)[:, None]
        master(a, n); print(n, 'ok')
