"""Build notebooks/06_carol.ipynb (MSc Digital Scholarship 2026).

Usage:  python tools/build_06_carol.py [output.ipynb]
Needs:  pip install nbformat
"""
import sys
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))

md(r"""
# A carol by numbers: MIDI, a 1582 tune, and a choir of fragments
*MSc Digital Scholarship 2026*

This week's notebook is for you to work through on your own. It is about music as data: how a tune is written down, how a computer turns it into sound, and what we can find, and make, by computing with it.

Our tune is ***Tempus adest floridum*** ("the time of flowering is here"), a spring song printed in 1582 in *Piae Cantiones*, a collection of songs used in schools in Finland and Sweden.
You probably know it as the tune of the carol *Good King Wenceslas*: in 1853 John Mason Neale wrote new English words for it.
**The words and the tune are separate works**, by different people, centuries apart. Here we only need the tune.

**What you'll do:**
1. Learn what MIDI is: music as numbers.
2. Find the tune in a text format called **ABC**, and check whether an AI can give it to you correctly.
3. Turn the notes into sound you can play and download, and add a simple harmony.
4. Measure the tune's structure by comparing it with a delayed copy of itself.
5. An artistic experiment: a group of "carol singers", each singing a few bars of the tune, entering at bar lines and overlapping.

**Some of this happens outside Colab.** Colab can play an audio file but not a MIDI file, so we make both: listen to the audio here, and download the MIDI to open in music software on your own computer (see Section 4).
You'll also use a free website to see the tune as sheet music.

As before: **Shift + Enter** runs a cell, run from the top, and cells with a **form** are for exploring. Look out for the **Critical check** boxes.
""")

md(r"""
## 1. Setup

This installs **music21**, a library for working with music notation made for musicologists, and **Verovio**, which draws sheet music, then loads the other libraries.
The second cell defines a tiny **synthesiser**: the code that turns notes into sound. It's explained just before it.
""")

code(r"""
!pip install -q music21 verovio     # music notation, and drawing sheet music

import math
import random
import re
import wave
import numpy as np
import matplotlib.pyplot as plt
import music21
import verovio
from IPython.display import Audio, SVG, display

RATE = 22050            # samples of sound per second
BEATS_PER_BAR = 4
print("Ready. music21 version", music21.__version__)
""")

md(r"""
### How the synthesiser works

**Digital sound is a long list of numbers.** Each number (a *sample*) says how far a loudspeaker should push out or pull in at that instant.
We use 22,050 samples per second (`RATE`), so one second of sound is a list of 22,050 numbers, and a stereo sound is two lists: left and right.

**A note is a wave.** A pure tone is a smooth wave (a *sine wave*) that repeats at the note's **frequency**: 440 times a second for the A above middle C.
Real instruments and voices also sound fainter waves at 2, 3, 4… times that frequency (*overtones*), which give them their character.

The cell defines these functions, which the rest of the notebook uses:

| Function | What it does |
| --- | --- |
| `frequency(midi)` | Turns a MIDI note number into vibrations per second (Section 2 explains MIDI numbers) |
| `render(notes, tempo)` | **The synthesiser.** For each note it makes a wave at the right frequency, adds four overtones, adds a slight wobble in pitch (*vibrato*) so it sounds less mechanical, and fades the note in and out so it doesn't click. Then it places the note at the right moment, and sends it to the left, right or centre (`pan`) |
| `mix(*tracks)` | Adds several parts together, and scales the result so it isn't too loud |
| `save_wav(sound, path)` | Saves the sound as a `.wav` audio file |
| `save_midi(parts, path)` | Saves the notes, not the sound, as a `.mid` MIDI file, one track per part, using music21 |
| `download(path)` | Downloads a file to your computer from Colab |
| `piano_roll(parts, title)` | Draws the notes as bars: time across, pitch up, one colour per part |
| `show_score(parts, names)` | Draws the notes as sheet music (a score), one stave per part: music21 writes the notes as MusicXML, a standard file format for scores, and Verovio draws it |

You don't need to follow every line of `render`, but read its comments. Each one is a **decision** about how the music will sound: the gap between notes, the strength of the overtones, the speed of the vibrato.
Try changing one later (the numbers in the overtone list, for example), run the cell again, and listen.
""")

code(r"""
def frequency(midi):
    # MIDI note 69 is the A above middle C, tuned to 440 vibrations per second; each step up is one semitone
    return 440 * 2 ** ((midi - 69) / 12)

def render(notes, tempo=100, pan=0.0, loudness=1.0, total_beats=None):
    # Turn a list of notes (start beat, length in beats, MIDI number) into stereo sound.
    # pan: -1 = left, 0 = centre, 1 = right
    seconds_per_beat = 60 / tempo
    end = max(total_beats or 0, max(start + beats for start, beats, midi in notes))
    sound = np.zeros(int((end * seconds_per_beat + 1) * RATE))
    for start, beats, midi in notes:
        duration = beats * seconds_per_beat * 0.92                          # a short gap between notes
        t = np.arange(int(duration * RATE)) / RATE
        f = frequency(midi) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))     # a gentle vibrato
        phase = 2 * np.pi * np.cumsum(f) / RATE
        tone = sum(a * np.sin(k * phase) for k, a in [(1, 1), (2, .45), (3, .25), (4, .12), (5, .06)])  # a note and its overtones
        envelope = np.minimum(1, np.minimum(t / 0.04, (duration - t) / 0.08))  # fade in and out, so notes don't click
        i = int(start * seconds_per_beat * RATE)
        sound[i:i + len(t)] += loudness * tone * envelope
    return np.vstack([sound * (1 - pan) / 2, sound * (1 + pan) / 2])

def mix(*tracks):
    # add several tracks together and scale the result to a safe volume
    length = max(track.shape[1] for track in tracks)
    total = np.zeros((2, length))
    for track in tracks:
        total[:, :track.shape[1]] += track
    return total / np.abs(total).max() * 0.9

def save_wav(sound, path):
    with wave.open(path, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((sound.T * 32767).astype(np.int16).tobytes())
    print("Saved", path)

def save_midi(parts, path, tempo=100, names=None):
    # each part is a list of notes; each becomes one voice (a 'choir' sound) in the MIDI file
    score = music21.stream.Score()
    score.insert(0, music21.tempo.MetronomeMark(number=tempo))
    for k, notes in enumerate(parts):
        part = music21.stream.Part()
        voice = music21.instrument.Choir()                          # MIDI instrument 53, 'Choir Aahs'
        voice.partName = voice.instrumentName = names[k] if names else f"Voice {k + 1}"   # the track name a music app will show
        part.insert(0, voice)
        for start, beats, midi in notes:
            part.insert(start, music21.note.Note(midi, quarterLength=beats))
        score.insert(0, part)
    score.write("midi", fp=path)
    print("Saved", path)

def download(path):
    try:
        from google.colab import files
        files.download(path)
    except ImportError:
        print("Not in Colab: the file is in this notebook's folder:", path)

def piano_roll(parts, title, labels=None):
    # draw each note as a bar: time across, pitch up
    plt.figure(figsize=(11, 3.5))
    for k, notes in enumerate(parts):
        for start, beats, midi in notes:
            plt.barh(midi, beats * 0.95, left=start, height=0.8, color=f"C{k}",
                     label=(labels[k] if labels else None) if (start, beats, midi) == notes[0] else None)
    total = max(start + beats for notes in parts for start, beats, midi in notes)
    for bar in range(0, int(total) + 1, BEATS_PER_BAR):
        plt.axvline(bar, color="lightgrey", linewidth=0.8, zorder=0)
    plt.xticks(range(0, int(total), BEATS_PER_BAR), range(1, int(total) // BEATS_PER_BAR + 1))
    plt.xlabel("bar")
    plt.ylabel("MIDI note")
    plt.title(title)
    if labels:
        plt.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=8, ncol=len(labels), frameon=False)
    plt.show()

def show_score(parts, names=None):
    # draw the notes as sheet music: music21 writes MusicXML, Verovio draws it
    score = music21.stream.Score()
    end = max(start + beats for notes in parts for start, beats, midi in notes)
    for k, notes in enumerate(parts):
        part = music21.stream.Part()
        part.partName = names[k] if names else ""
        part.insert(0, music21.key.Key("G"))
        part.insert(0, music21.meter.TimeSignature("4/4"))
        for start, beats, midi in notes:
            note = music21.note.Note(midi, quarterLength=beats)
            if note.pitch.alter == 0:
                note.pitch.accidental = None       # no natural signs: in G major the key signature does the work
            part.insert(start, note)
        last = max(start + beats for start, beats, midi in notes)
        if last < end:
            part.insert(last, music21.note.Rest(quarterLength=end - last))   # rests to the end of the piece
        part.makeRests(fillGaps=True, inPlace=True)                         # and rests in the gaps
        part.insert(0, music21.clef.bestClef(part))                         # treble or bass clef, whichever fits
        score.insert(0, part)
    xml = music21.musicxml.m21ToXml.GeneralObjectExporter(score).parse().decode("utf-8")
    xml = re.sub(r"<movement-title>.*?</movement-title>|<creator .*?</creator>", "", xml)   # drop music21's default title
    drawer = verovio.toolkit()
    drawer.setOptions({"pageWidth": 2100, "scale": 40, "adjustPageHeight": True, "header": "none", "footer": "none"})
    drawer.loadData(xml)
    for page in range(1, drawer.getPageCount() + 1):
        display(SVG(drawer.renderToSVG(page)))

print("Synthesiser ready.")
""")

md(r"""
## 2. What is MIDI? Music as numbers

**MIDI** (Musical Instrument Digital Interface, 1983) is a way for instruments and computers to exchange music as **instructions**, not sound:
*start note 67 now, quite loudly; stop it one beat later*.

Each note is a number from 0 to 127. **Middle C is 60.** Each step up is one **semitone** (one key on a piano, including the black keys), so 12 steps is an **octave**.

| Note | C | C# | D | D# | E | F | F# | G | G# | A | A# | B | C |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MIDI (middle octave) | 60 | 61 | 62 | 63 | 64 | 65 | 66 | 67 | 68 | 69 | 70 | 71 | 72 |

A MIDI file contains no sound at all. Something has to *perform* the instructions: a keyboard, an app, or our little synthesiser.
That's why Colab can't simply play a MIDI file. Our synthesiser makes an **audio** file instead, which Colab can play.

In our code a note is three numbers: **when it starts** (in beats), **how long it lasts** (in beats), and **which note** (MIDI number). Here is the scale of G major, the key of our tune:
""")

code(r"""
scale = [67, 69, 71, 72, 74, 76, 78, 79]               # G A B C D E F# G
notes = [(i, 1, midi) for i, midi in enumerate(scale)]  # one beat each, one after another
print(notes)

for midi in scale:
    print(midi, "->", round(frequency(midi), 1), "Hz")

Audio(mix(render(notes, tempo=120)), rate=RATE)
""")

md(r"""
> **Critical check.**
> - Change one number in `scale` to a note outside G major (try 68) and run the cell again. Can you hear it?
> - Our `frequency` function assumes **equal temperament** with A = 440 Hz: every semitone the same size. Musicians in 1582 tuned differently, and A = 440 only became a standard in the 20th century.
>   So even "the right notes" involve a modern decision. What other decisions are built into our synthesiser? (Look at the comments: the gap between notes, the vibrato, the overtones.)
""")

md(r"""
## 3. Finding the tune: ABC notation, and what an AI gives you

**ABC** is a way of writing music as plain text, popular for folk tunes because it's easy to type, share and search.
Here is *Tempus adest floridum* in ABC, in the version found in most modern carol books, in G major:
""")

code(r"""
ABC = '''X:1
T:Tempus adest floridum (Good King Wenceslas)
O:Piae Cantiones, 1582
M:4/4
L:1/4
K:G
G G G A | G G D2 | E D E F | G2 G2 |
G G G A | G G D2 | E D E F | G2 G2 |
d c B A | B A G2 | E D E F | G2 G2 |
D D E F | G G A2 | d c B A | G2 c2 | G4 |]
'''
print(ABC)

def notes_from_abc(abc):
    # read ABC with music21, and return a list of notes: (start beat, length in beats, MIDI number)
    score = music21.converter.parse(abc, format="abc")
    return [(float(n.offset), float(n.quarterLength), n.pitch.midi) for n in score.flatten().notes]

def pitch_per_beat(notes):
    # the note sounding on each beat (None where nothing sounds)
    total = int(max(start + beats for start, beats, midi in notes))
    beats = [None] * total
    for start, length, midi in notes:
        for b in range(int(start), int(start + length)):
            beats[b] = midi
    return beats

tune = notes_from_abc(ABC)        # our tune as a list of notes: the rest of the notebook uses this
print(len(tune), "notes read from the ABC")
""")

md(r"""
**How to read it.** The lines at the top are the **header**:
`T:` title, `O:` origin, `M:4/4` four beats in a bar, `L:1/4` the basic note is one beat, and `K:G` the key of G major, which means **every F is played as F#**.

Then the tune: each letter is a note. **Capital letters** are the octave starting at middle C (`D` is the D above middle C); **lower-case letters** are the octave above (`d`).
A number after a letter makes it longer: `D2` lasts two beats, `G4` a whole bar. `|` is a bar line, and `|]` the end.

Notice that the last line has **five** bars. In the traditional version the final phrase stretches its last word, *"fu-el"*, over an extra bar,
so the tune has 17 bars rather than the 16 you might expect. Anyone who knows the carol expects that 17th bar.

**See and hear it outside Colab.** Copy the ABC above (from `X:1` to `|]`), open the free [abcjs Quick Editor](https://editor.drawthedots.com), and paste it into the box.
You'll see it as sheet music, and can play it.

**Where did this version come from?** It was typed in by hand and checked against a printed carol book.
[Hymnary.org](https://hymnary.org/tune/tempus_adest_floridum) lists the tune, from *Piae Cantiones* (1582), with its opening notes as `11121 15656 71111`:
numbers for steps of the scale, where 1 is G, 2 is A, 5 is D, 6 is E and 7 is F#. Check the first 15 notes of our ABC against that.
The 1582 print itself looks quite different: older notation, and later editions don't all agree on rhythm and key.
""")

md(r"""
### Exercise: ask an AI for the tune

When this notebook was planned, getting the right tune out of an AI was the hardest part. Let's see how it does now.

1. Ask ChatGPT Edu (or another AI): *"Give me the tune Tempus adest floridum in ABC notation."*
2. Copy what it gives you, from `X:` to the end, and paste it between the quotes below, replacing the line that says `paste here`.
3. Run the cell. It compares the AI's tune with ours, note by note, allowing for a change of key.
4. Record which AI you used, the date, and your prompt.

This exercise doesn't change anything else: the rest of the notebook uses our ABC from the cell above, so it works even if you skip this cell, or the AI's ABC won't load.
""")

code(r"""
AI_ABC = '''
paste here
'''

if "paste here" in AI_ABC:
    print("Paste the AI's ABC into AI_ABC first.")
else:
    try:
        ai_tune = notes_from_abc(AI_ABC)
        ours, theirs = pitch_per_beat(tune), pitch_per_beat(ai_tune)
        print(f"Ours: {len(tune)} notes over {len(ours)} beats.  The AI's: {len(ai_tune)} notes over {len(theirs)} beats.")
        best_shift, best_match = 0, 0
        for shift in range(-12, 13):                     # try every transposition up to an octave each way
            same = sum(a is not None and b is not None and a == b + shift for a, b in zip(ours, theirs))
            if same > best_match:
                best_shift, best_match = shift, same
        print(f"Best match: {best_match} of {len(ours)} beats the same, if the AI's version is moved by {best_shift} semitones.")
        display(Audio(mix(render(ai_tune)), rate=RATE))
    except Exception as problem:
        print("music21 couldn't read the AI's ABC:", problem)
""")

md(r"""
> **Critical check.**
> - Did the AI give you the right tune? In the right key? With the right rhythm? Does the "best match" cover all, or nearly all, of the beats?
> - Did it give you *Good King Wenceslas* with the words, or a different tune with a similar name? Did it say where its version came from?
> - Paste its ABC into the abcjs editor too. Does it look and sound like the carol?
> - If the AI's version is in a different key (a shift that isn't 0), is it still "the same tune"? Our comparison says yes. Do you agree?
> - Ask the same question again, or try another AI. Do you get the same answer?
""")

md(r"""
## 4. From ABC to notes, and from notes to sound

`notes_from_abc` (in the cell with our ABC) turned it into a list of notes, `tune`. Always check the list before using it:
""")

code(r"""
print(len(tune), "notes,", int(max(s + b for s, b, m in tune) / BEATS_PER_BAR), "bars")
for start, beats, midi in tune[:7]:
    name = music21.pitch.Pitch(midi).nameWithOctave
    print(f"bar {int(start // BEATS_PER_BAR) + 1}, beat {start % BEATS_PER_BAR + 1:.0f}: {name:4} (MIDI {midi}), {beats:.0f} beat(s)")
""")

md(r"""
> **Critical check.** Compare the first seven notes with the first two bars of the ABC: `G G G A | G G D2`. Do they agree, including the long D?
> Where is the F#? (Hint: search the list for MIDI 66.) The ABC only says `F`: which line of the header made it F#?

Now play it, and see it drawn two ways: as a piano roll, and as a score. Change the tempo (beats per minute) and listen again.
""")

code(r"""
TEMPO = 115  # @param {type:"slider", min:50, max:180, step:5}

piano_roll([tune], "Tempus adest floridum")
show_score([tune], ["Tune"])
sound = mix(render(tune, TEMPO))
save_wav(sound, "tune.wav")
save_midi([tune], "tune.mid", TEMPO)
Audio(sound, rate=RATE)
""")

md(r"""
**Download and open the MIDI file outside Colab.** Run the next cell to download `tune.mid` (and `tune.wav`, which any music player will play).
Then open `tune.mid` in music software on your computer: [MuseScore](https://musescore.org) (free, and shows the notes as a score), GarageBand on a Mac, or another app.
Try changing the instrument there. It's the same instructions, performed differently.
""")

code(r"""
download("tune.mid")
download("tune.wav")
""")

md(r"""
> **Critical check.**
> - The MIDI file is a few hundred bytes; the audio file of the same tune is millions. Why? (Remember what each one contains.)
> - When MuseScore opens `tune.mid`, does its score match the ABC? Our MIDI file keeps the notes and their timing, but not everything in the ABC. What's missing, or has MuseScore had to guess? (Look at the title and the key signature.)
""")

md(r"""
### Adding a harmony

Two simple ways to add a second voice:
- **A third below**: a second singer follows the tune, always two steps of the scale lower. Easy, and often sweet; real harmony is rarely that simple.
- **A drone**: a low G and D held all the time, like bagpipes or a hurdy-gurdy, instruments that were played when this tune was new.
""")

code(r"""
HARMONY = "third below and drone"  # @param ["none", "third below", "drone", "third below and drone"]
TEMPO = 115  # @param {type:"slider", min:50, max:180, step:5}

G_MAJOR = [7, 9, 11, 0, 2, 4, 6]    # the notes of G major, as positions in the octave: G A B C D E F#

def third_below(midi):
    # two steps down the scale of G major
    step = G_MAJOR.index(midi % 12)
    target = G_MAJOR[(step - 2) % 7]
    return midi - ((midi - target) % 12)

length = max(s + b for s, b, m in tune)
parts = [tune]
names = ["Tune"]
if "third" in HARMONY:
    parts.append([(start, beats, third_below(midi)) for start, beats, midi in tune])
    names.append("Third below")
if "drone" in HARMONY:
    parts.append([(bar, BEATS_PER_BAR, 43) for bar in range(0, int(length), BEATS_PER_BAR)])   # G below the tune
    parts.append([(bar, BEATS_PER_BAR, 50) for bar in range(0, int(length), BEATS_PER_BAR)])   # D
    names += ["Drone G", "Drone D"]

loudness = [1.0, 0.6, 0.35, 0.35]
piano_roll(parts, f"Tune with harmony: {HARMONY}")
show_score(parts, names)
sound = mix(*[render(p, TEMPO, loudness=loudness[k]) for k, p in enumerate(parts)])
save_wav(sound, "harmony.wav")
save_midi(parts, "harmony.mid", TEMPO)
Audio(sound, rate=RATE)
""")

md(r"""
> **Critical check.**
> - Listen to "third below" on its own. Where does it sound good, and where odd? A rule that's right note by note can still sound wrong in context.
> - **Try it with an AI.** Ask for a second voice for the tune in ABC (with `V:1` and `V:2` lines for the two voices).
>   You can paste the result into the abcjs editor to hear it. Does the AI's harmony fit the tune? How would you check, without being a musician?
""")

md(r"""
## 5. The tune's structure: comparing it with itself

How is the tune built? One way to find out is **autocorrelation**: compare a sequence with a copy of itself, delayed. If the copy matches well at some delay, part of the tune repeats at that distance.

First, compare every bar with every other bar. Each square shows how many of the four beats have the same note (dark = the same).
""")

code(r"""
beats = pitch_per_beat(tune)
bars = [beats[i:i + BEATS_PER_BAR] for i in range(0, len(beats), BEATS_PER_BAR)]
n = len(bars)
same = [[sum(a == b for a, b in zip(bars[i], bars[j])) / BEATS_PER_BAR for j in range(n)] for i in range(n)]

plt.figure(figsize=(5.5, 5))
plt.imshow(same, cmap="Greys", origin="lower")
plt.xticks(range(n), range(1, n + 1))
plt.yticks(range(n), range(1, n + 1))
plt.xlabel("bar")
plt.ylabel("bar")
plt.title("How alike is each pair of bars?")
plt.colorbar(label="fraction of beats with the same note", shrink=0.8)
plt.show()
""")

md(r"""
The dark diagonal is every bar compared with itself. The lines parallel to it are **repeats**. Now add up each of those parallel lines: for each delay (lag), how alike is the tune with itself?
""")

code(r"""
lags = list(range(1, n - 3))
alike = []
for lag in lags:
    pairs = [same[i][i + lag] for i in range(n - lag)]
    alike.append(sum(pairs) / len(pairs))

plt.figure(figsize=(8, 3))
plt.bar(lags, alike, color="steelblue")
plt.xticks(lags)
plt.xlabel("delay (bars)")
plt.ylabel("how alike")
plt.title("Autocorrelation: the tune compared with itself, delayed")
plt.show()
for lag, value in zip(lags, alike):
    print(f"delay {lag:2} bars: {value:.2f}")
""")

md(r"""
### Sliding the tune along itself

The grid compared whole bars. Autocorrelation is usually done by **sliding**: move the copy along one beat at a time, and at every step measure how well it matches.
Peaks show the delays at which the tune repeats itself.
""")

code(r"""
OVERLAP = 8 * BEATS_PER_BAR       # only show delays where at least 8 bars of the tune overlap its copy

delays = list(range(0, len(beats) - OVERLAP + 1))
agree = []
for d in delays:
    pairs = list(zip(beats, beats[d:]))                   # the tune, and the copy moved d beats later
    agree.append(sum(a == b for a, b in pairs) / len(pairs))

plt.figure(figsize=(9, 3))
plt.plot([d / BEATS_PER_BAR for d in delays], agree, marker="o", markersize=3)
plt.xticks(range(0, delays[-1] // BEATS_PER_BAR + 1))
plt.grid(axis="x", color="lightgrey")
plt.xlabel("delay (bars)")
plt.ylabel("fraction of beats that agree")
plt.title("Sliding the tune along itself, one beat at a time")
plt.show()
""")

md(r"""
> **Critical check.**
> - Which delay is the tune most like itself? Look at the ABC: which lines repeat, and how far apart are they?
> - Bars 3 and 4 come back several times (*"on the feast of Stephen"*, *"though the frost was cruel"*). Find them in the grid.
> - In the sliding plot, why are the biggest peaks at whole numbers of bars? And why is the match high at a delay of just one beat? (Look at the first bar: G G G.) Is that structure?
> - The last phrase is a bar longer than the others (bars 13 to 17). How does that show up in the grid? Would a tune of four equal 4-bar phrases give a cleaner pattern?
> - Our measure only compares the **note on each beat**. Two bars with the same notes in a different rhythm, or the same shape a step higher, count as different. Is that what a listener hears?
""")

md(r"""
### The tune against itself

What happens if two singers sing the tune, one starting a few bars after the other? Not every delay sounds good.
To measure "sounds good" we score each pair of notes sounding together, using a table of **intervals** (the distance between the two notes, in semitones, ignoring octaves).
The table below is **a decision**, a rough version of what Western music usually treats as sweet or harsh. Change it and see what happens.
""")

code(r"""
CONSONANT = {0: 0.5,           # the same note (or an octave): agreeable, but not really harmony
             3: 1, 4: 1,       # thirds
             7: 1,             # a fifth
             8: 1, 9: 1,       # sixths
             5: 0.5}           # a fourth: it depends
                               # anything else (seconds, sevenths, the tritone) scores 0

def interval_score(semitones):
    return CONSONANT.get(semitones % 12, 0)        # % 12 ignores octaves

def consonance(a, b):
    # average score for the beats where both a and b are sounding
    both = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]
    if not both:
        return None
    return sum(interval_score(abs(x - y)) for x, y in both) / len(both)

for lag in range(1, 9):
    delayed = [None] * (lag * BEATS_PER_BAR) + beats
    print(f"second singer {lag} bars later: {consonance(beats, delayed):.2f}")
""")

code(r"""
LAG = 4  # @param {type:"slider", min:1, max:8, step:1}
TEMPO = 115  # @param {type:"slider", min:50, max:180, step:5}

second = [(start + LAG * BEATS_PER_BAR, length, midi - 12) for start, length, midi in tune]   # an octave lower, so you can tell them apart
piano_roll([tune, second], f"The tune, and again {LAG} bars later", labels=["first singer", "second singer"])
Audio(mix(render(tune, TEMPO, pan=-0.6), render(second, TEMPO, pan=0.6)), rate=RATE)
""")

md(r"""
> **Critical check.**
> - Does the delay with the highest score sound best to you? Try two or three.
> - Change the score for `0` (the same note) from 0.5 to 1 and run the cells again. Which delay is "best" now? The answer depends on a number someone chose.
> - This is a **comparison with a baseline** again: a score of 0.6 means little until you know what a random pairing scores (Section 6 measures that).
""")

md(r"""
### Another measure: Euler's "degrees of agreeableness"

Our table was a rough rule of thumb. In 1739 the mathematician Leonhard Euler proposed a formula instead, in his book on music theory, *Tentamen novae theoriae musicae*.
Two notes an interval apart vibrate at frequencies in a ratio: an octave is 2:1, a fifth 3:2, a major third 5:4.
Euler's **gradus suavitatis** ("degree of agreeableness") gives each whole number a score, and an interval p:q gets the score of p × q. **Lower is more agreeable.**

The rule: write the number as a product of prime numbers. Each prime p, used k times, adds k × (p − 1); then add 1.
For a fifth, 3:2 gives 6 = 2 × 3, so its gradus is 1 + (2 − 1) + (3 − 1) = 4.

The sequence of gradus values is [A275314 in the On-Line Encyclopedia of Integer Sequences](https://oeis.org/A275314), contributed by David De Roure, who teaches this course; the page links to Euler's book and to later work using it.
Our version is in the next cell. Check its first 20 values against the OEIS page.
""")

code(r"""
def gradus(n):
    # Euler's gradus suavitatis (OEIS A275314): 1 + the sum of (p - 1) for each prime factor p of n, counted as often as it divides n
    total = 1
    p = 2
    while n > 1:
        while n % p == 0:
            total = total + (p - 1)
            n = n // p
        p = p + 1
    return total

print([gradus(n) for n in range(1, 21)])

# a frequency ratio for each interval, by number of semitones (these 'just' ratios are themselves a decision)
RATIOS = {0: (1, 1), 1: (16, 15), 2: (9, 8), 3: (6, 5), 4: (5, 4), 5: (4, 3),
          6: (45, 32), 7: (3, 2), 8: (8, 5), 9: (5, 3), 10: (16, 9), 11: (15, 8)}
NAMES = ["unison", "minor 2nd", "major 2nd", "minor 3rd", "major 3rd", "4th",
         "tritone", "5th", "minor 6th", "major 6th", "minor 7th", "major 7th"]

print()
print(f"{'interval':10} {'ratio':>7} {'gradus':>6}")
for semitones, (p, q) in RATIOS.items():
    print(f"{NAMES[semitones]:10} {p:>3}:{q:<3} {gradus(p * q):>6}")
""")

md(r"""
### A newer measure: two-stage dissonance

Euler's measure treats the two notes of an interval alike. In 2026 David De Roure proposed an **asymmetric** version, in which the lower note sets the harmonic context and the upper note is heard against it
([the paper](https://arxiv.org/abs/2606.16412); OEIS [A397104](https://oeis.org/A397104), and [A397106](https://oeis.org/A397106) for intervals such as 3:2, 4:3 and 5:4).

For an interval p:q in lowest terms, with p the upper note: **dissonance = p + gradus(q) − 1**. Lower is more consonant.
For a major third, 5:4, that is 5 + gradus(4) − 1 = 5 + 3 − 1 = 7.
""")

code(r"""
def two_stage(p, q):
    # two-stage dissonance (OEIS A397104): the upper note's place in the harmonic series, p, plus the complexity of the lower note, q
    return p + gradus(q) - 1

print(two_stage(5, 4), two_stage(3, 2))    # 7 and 4, as on the OEIS page

print()
print(f"{'interval':10} {'ratio':>7} {'gradus':>6} {'two-stage':>10}")
for semitones, (p, q) in RATIOS.items():
    print(f"{NAMES[semitones]:10} {p:>3}:{q:<3} {gradus(p * q):>6} {two_stage(p, q):>10}")
""")

md(r"""
To compare the three measures, the next cell turns each into a score from 1 (most agreeable) down to 0, like our table.
For Euler, gradus 1 (the unison) scores 1 and gradus 14 (the tritone) scores 0. Two-stage dissonance reaches 50 for the tritone, 45:32, so we count anything from 25 upwards as 0. Both cut-offs are decisions.

Choose a measure. The rest of the notebook, including the carol singers in Section 6, uses whichever you choose last.
""")

code(r"""
MEASURE = "our table"  # @param ["our table", "Euler's gradus", "two-stage dissonance"]
MEASURES = ["our table", "Euler's gradus", "two-stage dissonance"]

def score_with(measure, semitones):
    semitones = semitones % 12                      # ignore octaves
    p, q = RATIOS[semitones]
    if measure == "Euler's gradus":
        return (14 - gradus(p * q)) / 13
    if measure == "two-stage dissonance":
        return max(0, (25 - two_stage(p, q)) / 24)
    return CONSONANT.get(semitones, 0)

def interval_score(semitones):
    return score_with(MEASURE, semitones)          # consonance() now uses the measure you chose

print(f"{'interval':10} {'our table':>9} {'Euler':>6} {'two-stage':>10}")
for semitones in range(12):
    ours, euler, two = [score_with(m, semitones) for m in MEASURES]
    print(f"{NAMES[semitones]:10} {ours:>9.2f} {euler:>6.2f} {two:>10.2f}")

print()
print("Measure:", MEASURE)
for lag in range(1, 9):
    delayed = [None] * (lag * BEATS_PER_BAR) + beats
    print(f"second singer {lag} bars later: {consonance(beats, delayed):.2f}")
""")

md(r"""
> **Critical check.**
> - Run the cell with each measure. Which delay is "best" by each? Why do they disagree? (Think about how each treats two singers on the same note.)
> - The two-stage measure is **asymmetric**: a fifth, 3:2, scores 4, but a fourth, 4:3 (a fifth turned upside down), scores 6. Euler gives them 4 and 5. Does it matter to your ears which note is on top?
> - Euler rates a major 2nd (9:8) as agreeable as a minor 3rd (6:5). Do your ears agree?
> - Our synthesiser plays **equal temperament**, where every interval except the octave is slightly different from these whole-number ratios. Is Euler's measure describing the sound we actually hear?
> - Some intervals have more than one candidate ratio: a minor 7th could be 16:9 or 9:5, a tritone 45:32 or 64:45. Try changing `RATIOS`. What changes?
> - Try each measure for the carol singers in Section 6, with the same seed. Which gives the performance you like best?
> - Euler wrote for the music and the ears of 1739. What would make a measure of consonance right for a different musical culture, or a different century?
""")

md(r"""
## 6. A choir of fragments: carol singers at the door

Now the experiment. Imagine a group of carol singers who each know only bits of the tune. At every bar line, any singer who isn't already singing may join in with a few bars of the tune: any few bars, not necessarily from the start.
They keep in time with each other, so the fragments overlap: it isn't a round, and nobody plans it, but with luck the parts fit.

The settings:
- `SINGERS`: how many singers (each has their own colour, and their own place from left to right in your headphones).
- `FRAGMENT_BARS`: how many bars each singer sings at a time.
- `ENTRY_CHANCE`: how likely an idle singer is to join in at each bar line.
- `PREFER_HARMONY`: if ticked, each singer listens first: they try 12 random fragments and choose the one that fits best with the others (using `consonance`). If not, they just pick one.
- `SEED`: the random choices. The same seed gives the same performance; change it for a new one.
- `MIXED_SPEEDS`: if ticked, some singers sing their fragment at **half time** (twice as slow, so it lasts twice as many bars) or **double time** (twice as fast).
""")

code(r"""
SINGERS = 4  # @param {type:"slider", min:2, max:6, step:1}
FRAGMENT_BARS = 2  # @param {type:"slider", min:1, max:4, step:1}
PERFORMANCE_BARS = 16  # @param {type:"slider", min:8, max:32, step:4}
ENTRY_CHANCE = 0.6  # @param {type:"slider", min:0.1, max:1.0, step:0.1}
PREFER_HARMONY = True  # @param {type:"boolean"}
SEED = 3  # @param {type:"integer"}
MIXED_SPEEDS = False  # @param {type:"boolean"}
TEMPO = 115  # @param {type:"slider", min:50, max:180, step:5}

TUNE_BARS = len(bars)
OCTAVES = [0, -1, 0, 1, -1, 0]               # some singers are higher or lower voices
PANS = [-0.9, 0.9, -0.4, 0.4, -0.7, 0.7]     # where each singer stands, left (-1) to right (1)

def fragment(first_bar, n_bars, enter_at_bar, octave=0, stretch=1):
    # bars first_bar .. first_bar + n_bars - 1 of the tune (counting from 1), sung starting at bar enter_at_bar of the performance
    # stretch 2 = half time (twice as slow), 0.5 = double time (twice as fast)
    lo, hi = (first_bar - 1) * BEATS_PER_BAR, (first_bar - 1 + n_bars) * BEATS_PER_BAR
    enter = (enter_at_bar - 1) * BEATS_PER_BAR
    return [(enter + (start - lo) * stretch, length * stretch, midi + 12 * octave)
            for start, length, midi in tune if lo <= start < hi]

def on_beats(notes, n_bars):
    # like pitch_per_beat, but always as long as the performance
    result = [None] * (n_bars * BEATS_PER_BAR)
    for start, length, midi in notes:
        for b in range(int(start), int(start + length)):
            if b < len(result):
                result[b] = midi
    return result

def fit(notes, others):
    # how well these notes fit with the other singers' parts (0.75 if nobody else is singing then)
    scores = [consonance(on_beats(notes, PERFORMANCE_BARS), on_beats(o, PERFORMANCE_BARS)) for o in others if o]
    scores = [s for s in scores if s is not None]
    return sum(scores) / len(scores) if scores else 0.75

def perform(prefer_harmony, seed):
    rng = random.Random(seed)
    parts = [[] for _ in range(SINGERS)]
    programme = []
    busy_until = [1] * SINGERS                    # the bar at which each singer is free again
    for bar in range(1, PERFORMANCE_BARS - FRAGMENT_BARS + 2):
        anyone_singing = any(b > bar for b in busy_until)
        for k in range(SINGERS):
            if busy_until[k] > bar:
                continue                           # still singing
            if rng.random() < ENTRY_CHANCE or not anyone_singing:
                stretch = rng.choice([0.5, 1, 1, 2]) if MIXED_SPEEDS else 1      # normal speed is twice as likely
                bars_needed = math.ceil(FRAGMENT_BARS * stretch)
                if bar + bars_needed - 1 > PERFORMANCE_BARS:                        # no room for half time: sing it normally
                    stretch, bars_needed = 1, FRAGMENT_BARS
                tries = 12 if prefer_harmony else 1
                choices = [rng.randint(1, TUNE_BARS - FRAGMENT_BARS + 1) for _ in range(tries)]
                others = [p for j, p in enumerate(parts) if j != k]
                first = max(choices, key=lambda c: fit(fragment(c, FRAGMENT_BARS, bar, OCTAVES[k], stretch), others))
                parts[k] += fragment(first, FRAGMENT_BARS, bar, OCTAVES[k], stretch)
                programme.append((bar, k + 1, first, stretch))
                busy_until[k] = bar + bars_needed
                anyone_singing = True
    return parts, programme

def overall(parts):
    # average consonance over every pair of singers
    scores = [consonance(on_beats(a, PERFORMANCE_BARS), on_beats(b, PERFORMANCE_BARS))
              for i, a in enumerate(parts) for b in parts[i + 1:] if a and b]
    scores = [s for s in scores if s is not None]
    return sum(scores) / len(scores) if scores else float("nan")

parts, programme = perform(PREFER_HARMONY, SEED)
SPEED_WORDS = {0.5: " in double time", 1: "", 2: " in half time"}
for bar, singer, first, stretch in programme:
    print(f"bar {bar:2}: singer {singer} sings tune bars {first}-{first + FRAGMENT_BARS - 1}{SPEED_WORDS[stretch]}")

singing = [p for p in parts if p]
labels = [f"Singer {k + 1}" for k, p in enumerate(parts) if p]
piano_roll(singing, "Carol singers", labels=labels)
show_score(singing, labels)

baseline = [overall(perform(False, s)[0]) for s in range(20)]
print(f"\nHow well this performance fits together: {overall(parts):.2f}")
print(f"Twenty performances with no listening: {min(baseline):.2f} to {max(baseline):.2f}, average {sum(baseline) / len(baseline):.2f}")

total_beats = PERFORMANCE_BARS * BEATS_PER_BAR
sound = mix(*[render(p, TEMPO, pan=PANS[k], total_beats=total_beats) for k, p in enumerate(parts) if p])
save_wav(sound, "carol_singers.wav")
save_midi(singing, "carol_singers.mid", TEMPO, names=labels)
Audio(sound, rate=RATE)
""")

md(r"""
**Listen with headphones** if you can: each singer stands in a different place, so you can follow them.
Try changing one setting at a time. More singers, longer fragments, a different seed. Untick `PREFER_HARMONY` and listen to the difference.
""")

md(r"""
> **Critical check.**
> - Does a higher score sound better to you? Play a performance with `PREFER_HARMONY` ticked and one without, same seed. Can you hear the difference the numbers say is there?
> - The baseline is twenty performances where nobody listens. Where does yours fall? Is `PREFER_HARMONY` making a real difference, or within the range that chance gives?
> - Our singers only "listen" to notes on the beat, and only to intervals. Real singers also listen to rhythm, words and the shape of a phrase. What else could you measure?
> - Which fragments turn up together most often when the singers listen? Look at the programme. Does it connect with the repeats you found in Section 5?
> - Tick `MIXED_SPEEDS`. A fragment at half time sounds like a slow, held tune under the others, a very old technique in choral music (a *cantus firmus*). Does the score go up or down? Do your ears agree?
> - Our score only looks at the note on each beat, so a double-time fragment's quick notes between the beats aren't counted at all. What does that miss?
> - Is this music? Who is the composer: you, the code, the 1582 tune, or the random seed?
""")

md(r"""
### Compose it yourself

Instead of leaving it to chance, write the programme yourself: who enters, at which bar, singing which bars of the tune.
Each line is `(bar to enter at, singer, first bar of the tune, number of bars)`.
The example below was written by ear, not by the numbers. See how it scores against the random singers above, then try to write a programme that beats them, and one that sounds better to you.
""")

code(r"""
MY_PROGRAMME = [
    (1, 1, 1, 4),     # singer 1 starts at bar 1 with tune bars 1-4
    (3, 2, 3, 2),     # singer 2 joins at bar 3 with tune bars 3-4
    (5, 3, 9, 4),     # singer 3 at bar 5 with "Brightly shone the moon that night"
    (7, 2, 13, 2),
    (9, 1, 13, 4),
    (9, 4, 1, 4),
    (13, 3, 11, 2),
]
TEMPO = 115  # @param {type:"slider", min:50, max:180, step:5}

my_parts = [[] for _ in range(SINGERS)]
for enter, singer, first, n_bars in MY_PROGRAMME:
    my_parts[singer - 1] += fragment(first, n_bars, enter, OCTAVES[singer - 1])

singing = [p for p in my_parts if p]
end = max(s + b for p in singing for s, b, m in p)
my_labels = [f"Singer {k + 1}" for k, p in enumerate(my_parts) if p]
piano_roll(singing, "My carol singers", labels=my_labels)
show_score(singing, my_labels)
print(f"How well it fits together: {overall(my_parts):.2f}")
sound = mix(*[render(p, TEMPO, pan=PANS[k], total_beats=end) for k, p in enumerate(my_parts) if p])
save_wav(sound, "my_carol_singers.wav")
save_midi(singing, "my_carol_singers.mid", TEMPO, names=my_labels)
Audio(sound, rate=RATE)
""")

md(r"""
Download your favourite performance (change the file name to the one you want), and open the MIDI in MuseScore to see it as a score:
""")

code(r"""
download("carol_singers.wav")
download("carol_singers.mid")
""")

md(r"""
## 7. Report back

Be ready to share, in a sentence or two each:

1. **The tune.** Did an AI give you the right tune in ABC? Which AI, which date, and how did you check?
2. **Structure.** At which delay is the tune most like itself, and what in the tune causes that?
3. **Your favourite performance.** Its settings (including the seed, so others can hear it too), its score, and why you like it. Did the score agree with your ears?
4. **One decision** in this notebook that changes the result: tuning, the consonance table, how a "beat" is compared. What would you choose instead?

Bring your favourite `.wav` file if you'd like to play it to the class.

## Summary

- **MIDI is instructions, audio is sound.** A tune can be stored as numbers and performed many ways.
- **Sourcing comes first.** Words and tunes are separate works; versions of a tune differ; an AI may give you the wrong one with confidence. Check against a source you can name.
- **Autocorrelation** (comparing a sequence with a delayed copy of itself) reveals repeats: structure you can measure.
- **"Sounds good" can be scored**, but the score is built from decisions (which intervals count, how much), and needs a baseline before it means anything.
- **Code can be an instrument** for artistic experiments, as well as for analysis.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"},
                  "language_info": {"name": "python"}}
out = sys.argv[1] if len(sys.argv) > 1 else "notebooks/06_carol.ipynb"
nbf.write(nb, out)
print("Wrote", out)
