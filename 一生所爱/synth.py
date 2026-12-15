"""Render a preview of the tab: data -> MIDI -> FluidSynth with a sampled steel-string guitar (standard tuning, no capo, E minor).

python synth.py
Needs FluidSynth + GeneralUser-GS.sf2 (paths below, override with FLUIDSYNTH / SOUNDFONT env vars).
"""
import os, subprocess
import numpy as np
import mido
import soundfile as sf
import imageio_ffmpeg
from data import X, CHORDS, TEMPO, CAPO, INTRO, VERSE_BARS, CHORUS_BARS, INTERLUDE, CHORUS_STRUM, LAST_LINE, ENDING

HOME = os.path.expanduser("~")
FLUIDSYNTH = os.environ.get("FLUIDSYNTH", f"{HOME}/tools/fluidsynth/fluidsynth-v2.6.2-win10-x64-cpp11/bin/fluidsynth.exe")
SOUNDFONT = os.environ.get("SOUNDFONT", f"{HOME}/tools/GeneralUser-GS.sf2")
OPEN = {6: 40, 5: 45, 4: 50, 3: 55, 2: 59, 1: 64}
STEEL_GUITAR = 25            # GM program 26 "Acoustic Guitar (steel)"
SIXTEENTH = 60 / TEMPO / 4
rng = np.random.default_rng(7)


def resolve(s, txt, chord):
    if txt == X:
        f = CHORDS[chord][0][6 - s]
        return None if f < 0 else f
    return int(txt)


def collect(bars, lead_in=0.5):
    """-> guitar notes [dict(s, t, m, v)] in seconds and the end time."""
    notes = []
    t, chord = lead_in, None
    for b in bars:
        pos = 0
        for e in b:
            if e["chord"]:
                chord = e["chord"]
            n = e["n"] or ([(x, X) for x in range(e["rng"][0], e["rng"][1] + 1)] if e["strum"] else [])
            if not e["rest"] and n:
                start = t + rng.normal(0, 0.006)
                strs = sorted(n, key=lambda p: -p[0])           # low string first
                if e["strum"] == "down":                        # upstroke: high string first
                    strs = strs[::-1]
                spread = 0.05 if e["arp"] else (rng.uniform(0.010, 0.016) if e["strum"] else 0.006)
                for k, (s, txt) in enumerate(strs):
                    fr = resolve(s, txt, chord)
                    if fr is None:
                        continue
                    if e["strum"] == "up":
                        v = (86 if pos % 4 == 0 else 74) - 3 * k
                        v = v if e["d"] < 16 else 80
                    elif e["strum"]:
                        v = 56
                    elif e["arp"]:
                        v = 74
                    elif s >= 4 and k == 0 and len(strs) == 1 and pos % 4 == 0:
                        v = 80 if pos % 8 == 0 else 72                 # thumb on the beat
                    else:
                        v = 60 if s >= 3 else 66                       # fingers, top voice a little louder
                    v = int(np.clip(v + rng.normal(0, 4), 30, 120))
                    notes.append(dict(s=s, t=start + k * spread, m=OPEN[s] + CAPO + fr, v=v))
            pos += e["d"]
            t += e["d"] * SIXTEENTH
    return notes, t


def note_offs(notes):
    """A string rings until it is played again or 4 s pass."""
    for i, n in enumerate(notes):
        end = n["t"] + 4.0
        for nx in notes[i + 1:]:
            if nx["s"] == n["s"]:
                end = min(end, nx["t"] - 0.005)
                break
        n["end"] = max(end, n["t"] + 0.04)


def write_midi(notes, path):
    tpq = 480
    sec_per_tick = 60 / TEMPO / tpq
    ev = []
    for n in notes:
        ev.append((n["t"], 1, mido.Message("note_on", channel=0, note=n["m"], velocity=n["v"])))
        ev.append((n["end"], 0, mido.Message("note_off", channel=0, note=n["m"], velocity=0)))
    ev.sort(key=lambda x: (x[0], x[1]))
    mid = mido.MidiFile(ticks_per_beat=tpq)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(TEMPO)))
    tr.append(mido.Message("program_change", channel=0, program=STEEL_GUITAR))
    tr.append(mido.Message("control_change", channel=0, control=91, value=45))   # reverb send
    last = 0
    for ts, _, msg in ev:
        tick = max(int(round(ts / sec_per_tick)), last)
        tr.append(msg.copy(time=tick - last))
        last = tick
    mid.save(path)


def render(name, bars):
    notes, end = collect(bars)
    note_offs(notes)
    write_midi(notes, name + ".mid")
    subprocess.run([FLUIDSYNTH, "-ni", "-q", "-g", "0.7", "-r", "44100", "-F", name + ".wav", SOUNDFONT, name + ".mid"],
                   check=True, stdout=subprocess.DEVNULL)
    audio, sr = sf.read(name + ".wav")
    audio = audio[: int((end + 3.5) * sr)]
    fade = int(1.5 * sr)
    audio[-fade:] *= np.linspace(1, 0, fade)[:, None]
    audio = audio / (np.abs(audio).max() + 1e-9) * 0.9
    sf.write(name + ".wav", audio, sr)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", name + ".wav", "-b:a", "192k", name + ".mp3"], check=True)
    os.remove(name + ".mid")
    print(name, f"{len(audio) / sr:.1f}s")


render("一生所爱_试听_全曲", [*INTRO, *VERSE_BARS, *CHORUS_BARS, *INTERLUDE, *VERSE_BARS, *CHORUS_STRUM,
                         *CHORUS_STRUM, *LAST_LINE, *LAST_LINE, *ENDING])
render("一生所爱_试听_前奏+主歌+副歌", [*INTRO, *VERSE_BARS, *CHORUS_BARS])
