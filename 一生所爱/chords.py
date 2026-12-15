"""Beat-synchronous chord + bass estimate. python chords.py [start_s end_s]"""
import sys
import numpy as np
import librosa

y, sr = librosa.load("audio.wav", sr=22050)
h = librosa.effects.harmonic(y)
tempo, beats = librosa.beat.beat_track(y=h, sr=sr, start_bpm=80, tightness=200)
bt = librosa.frames_to_time(beats, sr=sr)
np.save("beats.npy", bt)
hop = 512
C = librosa.feature.chroma_cqt(y=h, sr=sr, hop_length=hop)
Cb = librosa.feature.chroma_cqt(y=h, sr=sr, hop_length=hop, fmin=librosa.note_to_hz("E1"), n_octaves=2)
names = "C C# D D# E F F# G G# A A# B".split()
templates = {}
for r in range(12):
    for q, iv in {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "maj7": (0, 4, 7, 11),
                  "sus4": (0, 5, 7), "add9": (0, 2, 4, 7)}.items():
        t = np.zeros(12)
        t[[(r + i) % 12 for i in iv]] = 1
        templates[names[r] + q] = t / np.linalg.norm(t)
a, b = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (0, 1e9)
print("tempo", tempo)
fr = librosa.time_to_frames(bt, sr=sr, hop_length=hop)
for i in range(len(fr) - 1):
    if not a <= bt[i] < b:
        continue
    v = C[:, fr[i]:fr[i + 1]].mean(axis=1)
    v = v / (np.linalg.norm(v) + 1e-9)
    bass = names[int(Cb[:, fr[i]:fr[i + 1]].mean(axis=1).argmax())]
    sc = sorted(((float(v @ t), n) for n, t in templates.items()), reverse=True)[:2]
    print(f"{bt[i]:6.2f}  bass {bass:2s}  {sc[0][1]:6s} {sc[0][0]:.2f}  {sc[1][1]:6s} {sc[1][0]:.2f}")
