# Background music (all original, synthesized by music/synth.py: no samples, no third-party rights; free for commercial use)
| File | Made | BPM | Mood | Used |
|---|---|---|---|---|
| levin-neon-pulse.mp3 | synth.py, 23.11 | 122 | energetic, bright (BF / offers) | REEL 23.11 |
| levin-clear-ledger.mp3 | synth.py, 23.11 | 100 | calm tech (explainers, build) | REEL2 23.11 |
| levin-gift-bounce.mp3 | synth.py, 23.11 (key 62, 112bpm) | 112 | upbeat, celebratory (giveaway) | REEL3 23.11 |
| levin-sunny-check.mp3 | synth.py, 24.11 (key 64) | 118 | upbeat, bright (BF checklist) | REEL 24.11 |
| levin-split-decision.mp3 | synth.py, 24.11 (minor, key 55) | 96 | calm, curious (A/B, comparisons) | REEL2 24.11 |
| levin-coverage-drive.mp3 | synth.py, 24.11 (key 59) | 128 | energetic, driving (offers, countdown) | REEL 25.11 |
| levin-garage-groove.mp3 | synth.py, 25.11 (minor, key 53) | 106 | driving, gritty (garages, trades) | REEL2 25.11 |
| levin-soft-glow.mp3 | synth.py, 25.11 (key 65, calm) | 92 | soft, warm (beauty, clinics, studios) | REEL 26.11 |
| levin-blueprint-build.mp3 | synth.py, 26.11 (key 58, energetic, prog I-V-vi-IV) | 116 | driving, constructive (trades, build, before/after) | REEL2 26.11 |
| levin-bright-smile.mp3 | synth.py, 28.11 (key 60, energetic) | 124 | upbeat, bright (BF, clinics) | REEL 28.11 |
| levin-fine-line.mp3 | synth.py, 28.11 (minor-ish key 62, calm) | 96 | calm, airy (architecture, guess/reveal) | REEL2 28.11 |
Note (24.11): pool now 6 tracks. Pixabay/FreePD/archive.org are blocked from the cloud sandbox; yesterday's tracks (Forever, Good Puppy) were not saved in the repo. Pool is 11 tracks (28.11).
| levin-power-rep.mp3 | synth.py, 29.11 (minor, key 55, energetic) | 128 | driving, punchy (fitness, BF last days) | REEL 29.11 |
| levin-fresh-choice.mp3 | synth.py, 29.11 (key 65, calm) | 104 | light, fresh (A/B, clinics, giveaway) | REEL2 29.11 |
Pool is 13 tracks (29.11).
Reuse 30.11 (pool 13, no new track today): levin-neon-pulse → REEL 30.11 (BF last day); levin-blueprint-build → REEL2 30.11 (yoga scroll + giveaway).
| levin-open-map.mp3 | synth.py, 01.12 (minor, key 56, calm) | 108 | curious, steady (search / Google scenes, explainers) | REEL2 01.12 |
Reuse 01.12: levin-gift-bounce (regenerated, key 62, 112bpm) → REEL 01.12 (giveaway). Pool is 14 tracks.
| levin-snap-build.mp3 | synth.py, 02.12 (key 61, energetic) | 120 | punchy, constructive (build / giveaway) | REEL 02.12 |
| levin-night-quote.mp3 | synth.py, 02.12 (minor-7ths, key 57, calm) | 94 | night, calm (POV evening, services) | REEL2 02.12 |
Pool is 16 tracks (02.12).

## v2 (02.12.2026): sampled instruments
Yoad (02.12): "המוזיקת רקע גרועה... בכל הסרטונים". The raw saw-synth tracks above are retired. New tracks are composed in compose.py and rendered with real sampled instruments from the GeneralUser GS SoundFont (license: free for private and commercial music, https://github.com/mrbumpy409/GeneralUser-GS; clone with git, the sf2 is not stored here), mastered to -14 LUFS. Files in music/v2/. Use only the tracks Yoad approves.
| File | BPM | Instruments | Mood / use |
|---|---|---|---|
| v2/levin-uplift.mp3 | 118 | Rhodes, synth bass, warm pad, vibraphone hook, four-on-the-floor | bright pop: offers, giveaways |
| v2/levin-lofi-night.mp3 | 84 swing | Rhodes 7th chords, upright bass, vibes, lo-fi kit | calm: POV evening, clinics |
| v2/levin-drive.mp3 | 124 | 8th synth bass, pizzicato arp, pad | tension → release: Google / mistake reels |
| v2/levin-ukulele-sun.mp3 | 112 | strummed nylon guitar, glockenspiel, shaker | happy: giveaway, Pixel |
| v2/levin-clean-piano.mp3 | 100 | piano arpeggio, strings, bass, light kit | clean: explainers, checklists |
| v2/levin-marimba-pop.mp3 | 108 | marimba, synth bass, pad, pop kit | playful: A/B, guess, Pixel |
Use 03.12 (v2 pool, 6 tracks): v2/levin-marimba-pop → REEL 03.12 (A/B giveaway); v2/levin-drive → REEL2 03.12 (mistake → fix).

## Sound effects layer (03.12.2026)
Yoad (03.12): "הסאונד עדיין גרוע... צריך סאונד אפקטס. נגיד קליק במסך, הגברת קול, ועוד". Every reel now gets an SFX layer synced to the animation, from `music/sfx.py` (all sounds synthesized here, no licensing): click, tap, pop, whoosh, swoosh_up, riser (build-up that ends on a hit), impact, boom, ding, notify (original chime, not an app sound), tick, glitch, shimmer, type, success.
- Usage: `from sfx import mix_reel; mix_reel(raw.mp4, music.mp3, music_start, cues, out.mp4, music_gain=0.5)`; cues = [(t, name, gain)]. A riser is placed so it ENDS at t. Music ducks under impact/notify/success. Output loudnorm -14 LUFS.
- Cue rules: impact at 0.0 (hook), pop on each headline/badge entrance, whoosh on every camera move/scene change, swoosh_up on reveals/wipes, glitch+pop on a "mistake" ring, tap+notify on WhatsApp button taps, riser → impact into the end card, click/pop as the number and CTA lines appear. Music bed at ~50%.
- First use: REEL2 03.12 (tutors, reel33), cues in the 03.12 run.
Use 04.12 (v2 pool, 6 tracks): v2/levin-clean-piano → REEL 04.12 (vets old→new, start 4.0s); v2/levin-lofi-night → REEL2 04.12 (Hanukkah night, start 2.0s). Both with SFX layer (sfx.py), loudnorm -14.

## Sound v3 (04.12.2026): sound design first, music only if it is really good
Yoad (04.12): "השתפרת בסאונד אפקטס אבל צריך להעלות את הרמה עוד הרבה כדי שהסרטונים יתפסו. צריך מוזיקת רקע טובה או לא. ועוד סאונד אפקטס על כל דבר שקורה במהלך הסרטון... בתשומת לב".
- Default: NO music bed. The reel is carried by sound design (`music/sfx2.py`, `render_mix(raw, cues, out, bed='air'|'flame')`). Use a music track only if it is genuinely good; the synth/v2 tracks are not used by default.
- A sound on EVERY on-screen event: each headline line in ('line') and out ('out'), every ring ('marker' + 'pop' badge + 'error'), every camera move ('whoosh', low=True for pull-backs), blur→sharp ('focus'), wipes ('laser' + 'sparkle'), chip/text changes ('flip'), layer builds ('block' with rising pitch per step + 'scan'), taps ('tap' + 'haptic'), messages ('send' + 'notify'), end card ('riser'→'impact', 'slam' title, 'digits' for the phone number, 'pop'/'line' per element), loop ('whoosh' up at the end).
- No dead air: check RMS per 0.5s (nothing under about -30 dB). Fill holds with sounds of what is moving (old site → 'clock' tick-tock, auto-scroll → 'scroll', candles → 'flame' bed + 'twinkle', CTA hold → soft 'pulse').
- Pan each sound to where it happens on screen, every hit gets random variation (no identical repeats), shared room reverb, bus compressor, loudnorm -14 LUFS.
- Cue sheets per day in `music/cues_<ddmm>.py`. First use: both reels of 04.12 (cues_0412.py).

## Sound v3b (04.12.2026, same day): a score composed per reel, the edit built into the music
Yoad on v3 (SFX only): "זה סתם סטינג אפקטס שנדחפו סתם. אני צריך משהו שימשוך את תשומת הלב של הגולשים, אז צריך גיוון וגם אולי מוזיקת רקע טובה ושיפור". So: no SFX for their own sake. Each reel gets its own short score (`music/music3.py` + `music/score_<ddmm>.py`) whose structure follows the story:
- old→new: dusty lo-fi loop (muffled, mono, vinyl) → tape-stop → the beat DROPS into crisp trap-pop exactly on the wipe (REEL 04.12, 94 bpm, F minor/Ab).
- build reels: the groove is assembled one instrument per site layer on the beat (REEL2 04.12, 120 bpm, D major, celesta + glockenspiel, festive).
- the end card lands on a beat after half a beat of drums cut; groove continues lighter under the number.
- Animation key times are moved onto the beat grid (headline changes, taps, end card).
- Effects: only a few, at story moments (tap, message, camera move, drop), mixed under the music.
- Variety: a different genre/tempo/key per reel (lo-fi→trap, festive dance-pop, later: house, funk, cinematic, acoustic). Never the same groove two reels in a row.
- Setup: pip install --no-deps tinysoundfont; git clone --depth 1 https://github.com/mrbumpy409/GeneralUser-GS /home/claude/GeneralUser-GS.

Yoad on v3b (04.12): "הרבה יותר טוב... פעם הבאה אני מצפה לרמה שווה ערך לזאת או יותר". The 04.12 reels are the minimum bar for every future reel.

## 05.12.2026 (score_0512.py)
- REEL reel36 (interior designers, guess): nu-disco 112 bpm A minor→C. Mystery = marimba "question" motif per clue panel + clock-like rim 8ths + muted bass; snare roll + riser; DROP on the reveal (beat 10, 5.36s): four-on-floor, offbeat open hats, octave bass, Rhodes stabs; half-beat cut, end card on beat 17. -13.2 LUFS.
- REEL2 reel37 (photographers, Hanukkah): warm acoustic pop 98 bpm G major. Nylon-guitar strums (GM 24) + shaker + soft claps + glockenspiel twinkles; drums thin during the camera push, one-beat stop on the tap (ringing chord), bass + full groove enter on the hard cut to chat (beat 7); end card on beat 13. -13.5 LUFS.
- Lesson: frames.js needs `window.T=T` (a top-level const is not on window).

## 06.12.2026 (score_0612.py)
- REEL reel38 (dentists A/B, Hanukkah): FUNK 104 bpm E minor, Em7/A7 vamp. Clavinet (GM 7) 16th riff + slap bass (GM 36) from frame 0; A lights = high brass stab (GM 61), B = lower answer; quick A/B stabs; snare fill → breakdown on 'A או B?' (clav question riff + rims); taps = brass blips; half-beat cut; end card beat 13 with crash + brass chord. -14.7 LUFS.
- REEL2 reel39 (contractors reservists): SOUL BOOM-BAP 88 bpm C minor (Cm9|Abmaj7|Ebmaj7|Bb). Rhodes + dusty kick/snare + vinyl from frame 0; price pulse on beat 1 (low piano + sub); checklist builds the band one instrument per tick (upright bass, shaker, strings, French horn line, glockenspiel); end card beat 10. -14.0 LUFS.
- Lesson: keep crash/impact gains low (≤.25) in sparse mixes, they read as broadband noise on the spectrogram.

## 07.12.2026 (score_0712.py)
- REEL reel40 (personal trainers POV 21:40, Hanukkah night 4): ELECTRO-HOUSE 124 bpm D minor (Dm|Bb|F|C). Groove runs from frame 0 but MUFFLED (time-varying low-pass 700 Hz, level -6 dB = 'late night scrolling'); push = filter sweep open + snare roll + riser; half-beat cut; DROP on the WA tap (supersaw offbeat stabs, clap, sub); celesta chime on the notification card; end card beat 17. -13.2 LUFS. New helper sweep_lpf().
- REEL2 reel41 (dietitians, Google search): AFROBEAT-POP 100 bpm A major (A|F#m|D|E). Typing = shaker + key clicks only; result cards = 3 descending marimba notes; empty slot = Dsus2 pad + kick heartbeat; half-beat stop; DROP when the slot becomes the site: syncopated kick, rim 3-3-2, synthesized log-drum bass (new logdrum()), nylon-guitar skank, marimba riff; end card beat 15. -13.5 LUFS.

## 09.12.2026 (score_0912.py)
- REEL reel42 (cosmeticians, 'כמה עולה?'): TROPICAL HOUSE 104 bpm F major (F|Dm|Bb|C). Before the drop: shaker 16ths, half-time soft kick, muted offbeat plucks (low-pass), each question bubble = RISING 3-note steel-drum figure (GM 114); half-beat stop; DROP on the phone flip (beat 6): four-on-floor, claps, offbeat sub bass, bright plucks, pan-flute hook (GM 75); answers = the same figure FALLING; snare roll into the tap (beat 10); end card beat 15. -13.1 LUFS.
- REEL2 reel43 (garages old→new, Hanukkah): 112 bpm. OLD = dusty lo-fi E minor (mono muffled Rhodes 9ths, lazy boom-bap, vinyl, tape wow), each ring = low Rhodes 'clunk'; TAPE-STOP 5.5→6; DROP = GARAGE ROCK (synth overdriven power chords via new guitar_chord(), live kit, picked bass), tom/snare fill on the dolly, stop on the tap, end card beat 15 big ringing chord then palm-muted 8ths. -14.1 LUFS.
- Lesson: a broad red band after a drop on the spectrogram is the drums' click/noise layer, not a fault, as long as the per-bus >9k level stays ~25 dB under the bus (checked with a bus dump).

## 10.12.2026 (score_1012.py)
- REEL reel44 (physiotherapists, the button): UK GARAGE 2-STEP 130 bpm G minor (Gm9 | Ebmaj7 | Cm9 | D7sus). Intro (macro on the WA button, sonar rings on each beat): heartbeat sub-kick + a tuned sonar PING (new ping() + ping-pong echo()) per beat over a filtered organ pad; DROP on the camera pull-back (beat 4): swung 2-step kick (steps 0/10), clap+snare 2&4, shuffled hats, percussive-organ stabs on off-steps (GM 17), sub bass; snare roll on the push, half-beat stop, TAP on 14 = organ stab; message = rising pings; end card beat 20. -14.7 LUFS.
- REEL2 reel45 (mortgage advisors, Hanukkah night 7): KLEZMER-POP 116 bpm, D freygish. Shamash lit at frame 0 = clarinet pickup (GM 71) over a frame-drum heartbeat; candles 1–7 on beats 1–7 each play the NEXT scale note (celesta) and add one instrument (doumbek tek, pizzicato bass GM 45, accordion off-beats GM 21, tambourine, clarinet, claps, strings); 8th candle = held high D; snare roll, half-beat stop, DROP on the merge (beat 10): four-on-floor + oom-pah accordion + clarinet hook (D | Gm | Cm | D); click = accordion stab, chat card = clarinet trill; end card beat 18. -14.0 LUFS. New helpers dum(), tek().
- Lesson: check per-bus RMS before rendering (a bus dump: monkeypatch finish to print 20*log10(rms) per bus). First pass of reel44 had organ/pad 18–25 dB under the drums, so the intro was only a kick. Short soundfont notes (percussive organ, pizz) need ×2–3 gain.

## 12.12.2026 (score_1212.py)
- REEL reel46 (realtors old→new): 100 bpm. OLD = dusty lo-fi A minor (mono muffled Rhodes Am9/Fmaj7, lazy boom-bap, vinyl), a short level 'squeeze' on the pinch-zoom, low Rhodes clunk per ring; TAPE-STOP 5.5→6; DROP = SYNTHWAVE (Am F C G): four-on-floor, new gated_snare() on 2&4, 16th octave-bounce saw bass, supersaw pad, 8th arp plucks, synth-brass lead (GM 62) from the dolly; snare roll into the TAP, bell (GM 14) on the bubble; half-beat cut 14.5, end card beat 15. -13.4 LUFS.
- REEL2 reel47 (psychologists A/B): BOSSA NOVA 96 bpm D major (Dmaj7 Bm7 Em7 A7). Intimate intro: nylon guitar comping (GM 24) + rim 3-2 clave + shaker; A = rising vibraphone motif (GM 11) on beat 2, B = falling flute answer (GM 73) on beat 4; half-beat breath 5.5; DROP on 6: soft kick (1, 2&), upright bass (GM 32) root-fifth, both motifs together; tap on 10, vibes bell on the bubble, end card beat 15. -14.0 LUFS.
- Lesson (again): pad/arp buses came out ~20 dB under the drums on the first pass; ×4–4.5 fixed it. Always bus-dump before rendering.

## 13.12.2026 (score_1312.py)
- REEL reel48 (accountants, timestamp journey 20:14→20:17, reservists): NEO-SOUL / R&B 84 bpm Eb major (Ebmaj9 | Cm9 | Abmaj9 | Bb9sus). 20:14 = Rhodes (with 'and of 2' anticipation) + finger snaps (new snap()) + soft clock rims; each minute flip adds a layer: 20:15 swung kick/snare + sub bass (GM 33), 20:16 muted-guitar lick (GM 28), 20:17 snare drag → DROP on the tap: open hats, clap layer, brass stab (GM 61); bubble = vibes chime; offer = short horn line; half-beat cut 13.5, end card on 14. -14.0 LUFS.
- REEL2 reel49 (photographers, mistake → fix): 87 bpm. TENSION in E phrygian: string drone (GM 49), heartbeat sub-kick, 16th ticks, a filtered pluck arp that climbs and opens, a low piano cluster (E+F+B) on every ring; half-beat silence at 7.5; DROP on 8 = LIQUID DRUM & BASS at 174 (two-step break in 87 units: k 0 / s .5 / k 1.25 / s 1.5 / ghost 1.75), fingered bass (GM 38), string pad, Rhodes stabs, bright piano arpeggio (run up on the scroll), piano stab on the tap, celesta on the bubble; end card on 16. -13.6 LUFS.
- Lesson: in a tension→drop reel the compressor+loudnorm flatten the intro; keep tension buses ~2–3 dB under the drop (ticks ×5 not ×12, drone ×.9) and leave a real half-beat of silence before the drop.
- Lesson (craft): `.cp` pill with the number as a separate flex child shows "ל־ 058" (gap after the maqaf): put the number inside the same span. `.tel` in v4.css is white: always set the pill's tel color.

## 15.12.2026 (score_1512.py)
- REEL reel50 (interior designers, before/after SLIDER): FRENCH HOUSE 120 bpm G major (Gmaj9 | Em9 | Cmaj9 | D6sus). The story is 'same studio, only the site was renovated', so it is the SAME SONG renovated: the whole groove (4-on-floor, clap, offbeat open hats, octave disco bass, chopped piano stabs on the offbeats) plays mono/dusty (LPF 650–900, tape wow, vinyl) under the old site; ring = low muted piano clunk; tape-stop 7→8; DROP on 8 = the low-pass OPENS with the slider drag (650 Hz → 16 kHz over beats 8–10); scroll 1 adds disco strings, scroll 2 adds muted 16th funk guitar (GM 28); snare roll + string run into the TAP (18) = brass stab + clap; vibes on the bubble; half-beat cut 21.5, END 22. -13.4 LUFS.
- REEL2 reel51 (pilates reservists RECEIPT): INDIE-FOLK STOMP & CLAP 92 bpm A major (A | F#m | D | E). Steel guitar strums alone at frame 0; each printed line adds one instrument (new stomp(), claps, upright bass, glockenspiel hook, tambourine, piano) with a soft printer tick; totals thin to guitar + stomps, strike = marker scratch, half-beat stop 10.5, DROP on '2,600' (11) with choir aahs (GM 52) + crash; stamp (13) = big stomp + low piano; END 16. -14.0 LUFS.
- Lesson: in the bus dump the soundfont bass came out LOUDER than the drums at ×2.4 (-6.8 dB); upright bass (GM 32) needs ~×0.9, steel guitar ×2.

## 16.12.2026 (score_1612.py)
- REEL reel52 (renovation contractors, the site gets RENOVATED): 104 bpm G minor. OLD = dusty lo-fi (mono, LPF 750, wow, vinyl): Rhodes Gm9/Ebmaj7 + lazy boom-bap + finger bass; the two 'בשיפוץ' tapes (beats 1, 2) = new thud() (boxy low hit + tape crackle) + short whoosh; tag clunk on 3; TAPE-STOP 6→7; DROP on 7 = BRASS BREAKBEAT / big beat (kick 0/1.75/2.5, snare 1/3 + ghosts, 16th hats), syncopated finger bass, offbeat organ stabs (GM 16), brass section hits (GM 61), the paint roller = new roll() (rising filtered noise) while a sweep low-pass opens 900 Hz→16 kHz over beats 7–9; dolly 10 = descending tom fill (new tom()); trumpet riff (GM 56) on the scroll; snare roll → TAP 15 brass stab + clap; vibes on the bubble; half-beat cut 19.5, END 20 big brass Gm9 + crash. -14.5 LUFS.
- REEL2 reel53 (dentists × reservists, giant price): CINEMATIC PIZZICATO → ORCHESTRAL POP 110 bpm. Frame 0 = new timp() + low brass/strings Cm (expensive), pizzicato ostinato Cm|Ab; the 10,000→2,900 deflation = a descending pizz run, one note per digit step; 'מחיר קבוע' = C major string chord; 'ובמילואים?' = string swell + snare roll, strike on 7, half-beat silence; DROP 8 on '2,600' = kick 1/3, clap 2/4, piano 8ths, legato strings, glockenspiel hook, finger bass, crash; phone rises = string run up; chips 11/12/13 = rising glock notes; tap = glock + clap; bubble = celesta; END 20 big C + timpani. -13.9 LUFS.
- Lesson: a rolling-digit price must FLIP hard at the final change (a roll from 9 to 6 passes through '7' and reads as a wrong price on a paused frame). Never strike an anchor price that was never ours (looks like a fake former price): let it deflate instead, strike only a real discount.

## 17.12.2026 (score_1712.py)
- REEL reel54 (insurance agents, BUILD as an exploded isometric phone): REGGAETON-POP 96 bpm, B minor (Bm G D A). Frame 0 = warm pad (GM 89) + guiro scrape (filtered noise with 60 Hz flutter); each layer adds ONE instrument on its beat: L1 kick 4-on-floor, L2 dembow rim (.75/1.5), L3 marimba riff (GM 12), L4 808 bass; snare roll 5→6.5, half-beat stop, DROP on 7 (stack collapses) = full dembow (snare+clap), 808 glides, nylon-guitar offbeat plucks (GM 24), pan-flute hook (GM 75); tap 13 = marimba chord + clap; bubble 13.5 = tubular bell; END 16. -13.8 LUFS.
- REEL2 reel55 (home-inspection, satisfying scroll): CITY POP 112 bpm, E major (Emaj9 C#m9 Amaj9 B11). Rhodes (GM 4) + slap bass (GM 36) + soft hats from frame 0; each scroll STOP (beats 4, 8, 11, 15) lands on a 4-note snare fill + crash + whoosh: 4 = full drums + muted funk guitar (GM 28), 8 = synth-brass hook (GM 62), 11 = strings; report ticks 12–13.5 = rising glockenspiel; tap 18 brass stab; END 22. -13.9 LUFS.
- Lesson: slap bass GM 36 and synth brass GM 62 render ~10 dB quieter than Rhodes in tinysoundfont: start them at ×2.8–3.6, Rhodes at ×1.0, strings ×1.0.

## 22.12.2026 (score_2212.py)
- REEL reel56 (physiotherapists old→new, dark stage): 116 bpm. OLD = dusty lo-fi D minor (muffled mono Rhodes Dm9/Bbmaj7, lazy boom-bap, vinyl, pinch squeeze, low clunk per ring); TAPE-STOP 5.5→6; DROP = ELECTRO-SWING (Dm Gm A7 Dm): four-on-floor, claps 2&4, swung hats (off-8ths +16% beat), walking upright bass (GM 32), stride piano off-beat stabs (GM 0), muted-trumpet stabs (GM 59) on drop/dolly/tap, trumpet hook (GM 56) from the dolly; vibes bell on the bubble; end card beat 15. -14.0 LUFS.
- REEL2 reel57 (mortgage advisors A/B, light stage): SALSA-POP 104 bpm A minor (Am Dm G C). Intro: piano montuno + son clave (rim) + shaker; A = rising trumpet figure, B = falling trombone (GM 57); breath 5.5; DROP 6: soft kick, cowbell on the beat, synthesized conga tumbao (new conga(), cowbell()), baby bass (GM 33), horns together; conga roll into the tap; horn stab on the tap; end card beat 15. -14.1 LUFS.
- Lesson: bus RMS is averaged over the whole reel, so parts that play only after the drop read ~6 dB low; the first pass had piano/stabs 14 dB under the drums, ×2.5–3 fixed it.

## 23.12.2026 (score_2312.py)
- REEL reel58 (vets, magnifier finds the hours): 122 bpm. HUNT in F minor: string drone F/C (GM 49), heartbeat double sub-kick per beat, quiet 16th ticks, filtered pluck arp that climbs and opens (LPF 700→3900) as the lens hunts; ring 1.5 + FOUND 4 = low piano clusters; lens in = celesta glint up; half-beat silence 5.5; DROP 6 = PIANO HOUSE Ab major (Ab Fm Db Eb): four-on-floor, claps, offbeat open hats, house-piano chords on 0/.75/1.5 (GM 0, ×4.8), synth bass GM 38 octaves, choir pad GM 52; snare roll 11, TAP 12 piano stab, bubble vibes, END 18. -13.7 LUFS.
- REEL2 reel59 (cosmeticians, questions become site sections): NEW JACK SWING 104 bpm Bb minor (Bbm9 Gbmaj7 Ab6 F7), 16th swing (+.07 beat). Each question card = rising music-box figure (GM 10) on beats 0/1/2 over a pad (GM 89) + finger snaps; then one instrument per section: 3 kick, 4 slap bass (GM 36 ×2.6), 5 orchestra hit (GM 55), 6 EP (GM 5); gated-snare fill 7, half-beat stop, DROP 8: gated snare + clap 2&4, orch stabs on the and-of-4, saw-lead hook (GM 81 needs ×3.2); END 19. -13.8 LUFS. New helpers gsnare(), snap().

## 24.12.2026 (score_2412.py)
- REEL reel60 (family photographers old→new, giant year 2012→2027): 118 bpm. OLD = muffled mono lo-fi F# minor (Rhodes F#m9/Dmaj7, lazy boom-bap, vinyl, low clunk per callout); TAPE-STOP 5.5→6 while the shutter closes; DROP 6 = synthesized camera SHUTTER click (new shutter()) + NU-DISCO (F#m9 Dmaj7 Bm7 C#7): four-on-floor, claps 2&4, offbeat open hats, octave disco bass GM 33, 16th muted funk guitar GM 28 (needs ×3.4), string run into the drop + stabs GM 48, Rhodes; guitar lick on the WA button 7; END 18. -13.7 LUFS.
- REEL2 reel61 (personal trainers checklist): TRAP-POP 140 bpm half-time, C# minor (C#m A E B). Muffled piano motif + pad; one instrument per tick (2 808 glide, 4 hats, 6 half-time clap, 8 pluck hook, 10 triplet rolls) + rising check bell (GM 9) per tick; half-beat stop 11.5; DROP 12 = full trap + supersaw + brass stab GM 61 (needs ×4); TAP 18; END 24. -14.3 LUFS.
- Lesson: b808() is ~6 dB hotter than everything else at ×.75; start it at ×.4.
- Setup in a fresh container: pip install --break-system-packages --no-deps tinysoundfont, then clone GeneralUser-GS (as above).

## 25.12.2026 (score_2512.py)
- REEL reel62 (accountants, Google without a site, close-up push into 'אין אתר'): 112 bpm G minor. SEARCH: muffled jazzy piano Gm9 + soft shaker; each competitor result = descending marimba note (D C Bb), our card = low A + suspended notes; ring 4 = low piano cluster; heartbeat sub-kick 4–6 under the push-in; half-beat stop 6.5; DROP 7 (circle wipe) = AMAPIANO: soft four-on-floor, shaker 16ths, woodblock on the and-of, claps, syncopated LOG DRUM (new logdrum() with a 2nd-partial 'wood' overtone, pattern 0/.75/1.5+5th/2.5/3+oct/3.5), jazzy piano chords (Gm9 Ebmaj9 Cm9 D7, GM 0 ×2.6) on 0/1.5/2.75; tap 14 piano stab, bubble vibes, END 21. -14.1 LUFS.
- REEL2 reel63 (speech therapists, POV 23:04): BEDROOM POP 92 bpm D major (Dmaj9 Bm9 Gmaj9 A6sus), one instrument per touch: felt piano 8th arpeggio (low-passed until the site loads, ×2.9) + pad + clock rims; tap on the result = nylon guitar strums (GM 24, ×.85); site load = brushes (new brush()) + soft kick + upright bass (GM 32 ×.63); swipe 1 = glockenspiel hook; swipe 2 = strings; WA tap = claps 2&4; chat = guitar run; send = glock chord; END 17. -13.7 LUFS.
- Lesson: nylon guitar GM 24 with 5-note strums is ~6 dB hotter than the felt piano: start it at ×.85, piano ×2.9.

## 26.12.2026 (score_2612.py)
- REEL reel64 (dentists, giant words fly into the phone): ORCHESTRAL HIP-HOP 90 bpm D minor (Dm Bb Gm A). Pizzicato ostinato (GM 45) + lazy boom-bap kick from frame 0; every giant word (beats 0, 2, 4) = orchestra hit (GM 55 ×1.7) + timp() and adds one section (strings GM 48, dusty snare + hats, French horn GM 60 ×.42); snare roll 5, half-beat silence 5.5; DROP 6 on the price = brass section stabs (GM 61 ×2.6) + choir (GM 52) + 808 + crash; tap 8 pizz chord + clap; celesta on the chat; END 10. -14.0 LUFS.
- REEL2 reel65 (garages, starts on the result): BLUES-ROCK SHUFFLE 96 bpm E (E7 A7 E7 B7), triplet swing 2/3. Full band at frame 0 (shuffle kit, boogie bass GM 33, overdriven guitar_chord() root-5/root-6), notify chime on the giant bubble; pull back 2 = muffled flashback (new filt_region(): LPF 600 Hz from 2, opening to 5 kHz over 3–4.5), guitar out, drawbar organ pad (GM 16); snare roll, half-beat stop 4.5; TAP 5 band back + organ stab + crash; send 6.75 = blues lick (GM 29); END 10 E9 ring. -14.3 LUFS.
- Lesson: loops guarded with `b > END + 3` leave the last ~1 s of a short end card silent (RMS hole at the very end); guard with END + 6.

## 27.12.2026 (score_2712.py)
- REEL reel66 (realtors, 3 mistakes → fixed): 150 bpm. TENSION C# minor: string drone (GM 49), half-time double heartbeat kick, 8th ticks, pluck arp climbing and opening (LPF 700→3900); each ring (2, 5, 8) = low piano cluster C#+D+G# + impact; snare roll 9, half-beat silence 10.5; DROP 11 (wipe) = FUTURE BASS A major (A E F#m D, 4 beats each): half-time kick + clap, sidechained 8th supersaw chords (depth .6), sub, 16th hats; ticks 12.5/14/15.5 = rising bells (GM 9); tap 18.5 brass stab; END 22. -15.0 LUFS integrated measured.
- REEL2 reel67 (pilates, guess the profession): ORGANIC HOUSE 118 bpm D dorian (Dm9 Bbmaj7 Gm9 A7sus). Clue words 0/2/4 = kalimba phrase (GM 108 ×3) + one layer each (pad; shaker+rim; heartbeat kick + bass); question 6 = rising marimba (GM 12), half-beat stop 7.5; DROP 8 = four-on-floor, clap, offbeat open hats, synth bass GM 38 (×.7), kalimba riff + flute hook (GM 73 ×.8); tap 13 kalimba chord; END 17. -14.0 LUFS.
- Lesson: kalimba GM 108 renders ~6 dB under the drums at ×1.6; start at ×3. supersaw bus needs ×3 when it plays only after the drop.

## 28.12.2026 (score_2812.py)
- REEL reel68 (dietitians, macro build under a spotlight): UKULELE INDIE-POP 108 bpm C major (C Am F G, 2 beats each). Nylon guitar GM 24 voiced high as a uke (island strum) + rim 'snaps' from frame 0; L2 adds claps + soft kick, L3 picked bass GM 33, L4 whistle hook GM 78 + glockenspiel run; snare roll, half-beat silence, DROP 8 on the pull-back = full band (kick on every beat, claps 2&4, 8th 'tambourine' hats, bass octaves, whistle hook); tap 13 glock chord, send 13.75 bell, END 17 C bloom. -13.3 LUFS.
- REEL2 reel69 (vets, Google without a site): BLUEGRASS / COUNTRY-POP 120 bpm G major (G G C D). Search = banjo forward roll GM 105 low-passed to 900 Hz + heartbeat kick; each result (0.5, 1.25, 2) = descending xylophone GM 13; our 'no site' row (3) = low unresolved fiddle GM 110 + harmonica GM 22; push-in opens the banjo filter (900→3800 Hz) + rim pulse; half-beat silence; DROP 8 = hoedown (boom-chick kick 1&3, snare+clap 2&4, upright bass GM 32 root-fifth, bright banjo, fiddle hook); tap 13 fiddle double stop, END 17 G ring. -13.9 LUFS.
- Lesson: low-passed intro buses lose ~7 dB in the bus dump (banjo_pre -22 vs drop -13): start them at ×2.9. Banjo GM 105 / fiddle GM 110 / harmonica GM 22 need ×2–3 like other thin soundfont voices.

## 29.12.2026 (score_2912.py)
- REEL reel70 (interior designers, old→new on a laptop, phone flies in): 172 bpm B minor (Bm9 Gmaj7 Em9 F#7, 4 beats each). OLD 0–9.5 = lo-fi in HALF-TIME (mono low-passed Rhodes GM 4 at 1.3 kHz, boom-bap kick 0/5 snare 2/6 per 8 beats, vinyl), each callout (2, 5) = low Rhodes clunk; TAPE-STOP 9.5→11; DROP 11 (wipe + phone) = LIQUID DRUM & BASS: two-step kick 0/2.5, snare 1/3 + ghosts, rolling hats, 808 sub per half-bar, clean Rhodes off-beat stabs, string pad (GM 49) swelling on the push 18–20.5, felt-piano hook; tap 21 piano chord + clap, bubble 22 bell (GM 14), END 32 Bm9 bloom. -14.0 LUFS.
- REEL2 reel71 (labor lawyers, price odometer): REGGAETON / DEMBOW-POP 96 bpm A minor (Am F C G). Intro = dembow kit (kick 4/4, rim+snare on 16th steps 3-6-11-14) LOW-PASSED 800 Hz, opening to 6 kHz from 3 to 5.5, muted steel-guitar arp; strike 1 = low piano hit; price roll 2 = descending marimba run; tag 3.5 = marimba ding; snare roll, half-beat silence 5.5; DROP 6 on 1,000 = full dembow + 808 (0/1.5/2/3.5 with a glide on 1), steel-guitar off-beat chops (GM 25), saw lead hook (GM 81); ticks 7/8/9 = rising marimba; tap 11.5 guitar chord + clap; END 17. -14.1 LUFS.
- Lesson: bus dumps average over the whole reel, so an intro-only bus reads ~6 dB low: judge it by (dump + 10*log10(T/active)).

## 31.12.2026 (score_3112.py)
- REEL reel72 (physiotherapists POV 22:47): TRIP-HOP → JAZZ-HOP 90 bpm F# minor (F#m9 | Dmaj7 | Bm9 | C#7sus). Night = Rhodes low-passed 900 Hz + vinyl + heavy kick/rim; music-box (GM 10) glint per search result; result TAP (beat 4) half-opens the filter (2.5 kHz) and brings in upright bass + hats; snare drag 7→8; WA TAP = DROP (beat 8): full dusty kit, muted trumpet hook (GM 59), strings; vibes on send 9.5; cut 12.5, END 13. -12.8 LUFS.
- REEL2 reel73 (cosmeticians satisfying scroll): ELECTRO SWING 124 bpm G minor (Gm | Eb7 | Cm7 | D7), swung off-8ths (+.08 beat). Intro = clarinet (GM 71) + walking bass + swung hats; stops on 4/8/12 = brass stab (GM 61) + crash + one layer each (kick/clap, offbeat brass riff, stride piano); clarinet run down + brass fall on the TAP 15; vibes on the bubble; cut 18.5, END 19 big brass. -14.0 LUFS.
- Lesson: score functions now take absolute paths (frames.js writes to demos/out, the score ran from _brand/music and looked in _brand/out). Bus dump first pass: drums 4–5 dB over the melodic buses in electro swing; clarinet/brass need ×4.

## 01.01.2027 (score_0101.py)
- REEL reel74 (photographers, 3 mistakes in focus → aperture): 104 bpm A phrygian (Am G F E, 2 beats each). PRE = FLAMENCO: low-passed nylon arpeggio (GM 24) + soft palmas off-8ths + cajón (kick 1/3.5, rim 2/4), whole pre section at −5 dB; each focus bracket (2/4/6) = rasgueado strum (6 = E dominant) + 'focus' fx; cajón roll, half-beat cut 7.5; DROP 8 (iris) = RUMBA-POP: kick 1/2&/3, claps 2&4, shaker, tumbao bass GM 33, rumba strum 8ths, violin hook GM 40; stops 10/12 rasgueado; tap 14 falling guitar run; glock on the bubble; END 20 Am. -12.8 LUFS.
- REEL2 reel75 (criminal lawyers checklist, macro lens on קרמר): MOTOWN SOUL-POP 116 bpm Bb major (Bb Gm Eb F). One instrument per tick: 0 picked bass + kick + snaps; 2 tambourine 8ths + snare on every beat; 4 offbeat piano; 6 horn stabs; 8 DROP strings + vibes + horn hook + clap; 10 'ooh' choir GM 52; 12 horn fanfare; cut 16.5; END 17 Bb with horns. -13.1 LUFS.
- Lesson: an env that drops the whole pre-drop mix ~5 dB (strums kept at −2) makes the drop land without retouching every bus. Horns GM 61 need ×4 in a dense soul mix.

## 02.01.2027 (score_0201.py)
- REEL reel76 (realtors, dark map, Google without a site): DEEP/MELODIC HOUSE 122 bpm C# minor (C#m9 | Amaj7 | E | B). Intro = warm pad (GM 89) low-passed at 900 Hz + rim 8ths + soft hats; each competitor pin = one bright pluck (G#, B, C#), OUR pin = a muted low D, off the chord ('something is wrong'); push 4–7.5 = pad filter sweeps open + kick heartbeat + snare roll + riser; half-beat silence; DROP 8 on the morph = four-on-floor, offbeat open hats, clap 2&4, offbeat finger bass (GM 38), pluck arp 8ths, marimba hook (GM 12); tap 13 pluck chord; message = marimba high C#; END 17 bell. -13.3 LUFS.
- REEL2 reel77 (dentists, phone FLIP old→new): 100 bpm. OLD = mono muffled Rhodes Bm9/Gmaj7 + lazy boom-bap + vinyl + tape wow; each callout = low B1+C2 Rhodes rub; TAPE-STOP 4.5→5.5, half-beat silence; DROP 6 on the flip = FUTURE BASS D major (D A Bm G): half-time kick 1/2.75/3.5, big clap+snare on 3, pumping supersaws (sidechain .6), 808 roots, synth-voice chop hook (GM 54), glock sparkle when the glare passes; snare 16ths build on the scroll; tap = supersaw stab; END 14 D add9. -13.9 LUFS.
- Lesson: supersaw() comes out ~10 dB under the 808 in the bus dump: start it at ×3, 808 at ×.7.
