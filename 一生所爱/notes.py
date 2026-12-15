"""basic-pitch transcription of a span, quantized to 16ths on a bar grid.
python notes.py bar0_start_s n_bars [max_midi]"""
import sys, os
import numpy as np
import soundfile as sf
import librosa

t0, nb = float(sys.argv[1]), int(sys.argv[2])
maxm = int(sys.argv[3]) if len(sys.argv) > 3 else 76
BAR = 4 * 0.7215
cache = "bp_notes.npy"
if not os.path.exists(cache):
    from basic_pitch.inference import predict
    from basic_pitch import ICASSP_2022_MODEL_PATH
    _, _, ev = predict("audio.wav", ICASSP_2022_MODEL_PATH, onset_threshold=0.45, frame_threshold=0.3,
                       minimum_note_length=60)
    np.save(cache, np.array([(s, e, p, a) for s, e, p, a, *_ in ev]))
ev = np.load(cache)
bt = np.load("beats.npy")
for b in range(nb):
    bs = t0 + b * BAR
    # use tracked beats near this bar for local tempo
    i = np.searchsorted(bt, bs - 0.15)
    loc = bt[i:i + 5]
    if len(loc) == 5 and abs(loc[0] - bs) < 0.2:
        bs, be = loc[0], loc[4]
    else:
        be = bs + BAR
    grid = {}
    for s, e, p, a in ev:
        if bs - 0.06 <= s < be - 0.06 and p <= maxm:
            k = int(round((s - bs) / (be - bs) * 16))
            if 0 <= k < 16:
                grid.setdefault(k, []).append(librosa.midi_to_note(int(p), unicode=False))
    cells = [" ".join(sorted(set(grid.get(k, [])), key=lambda n: librosa.note_to_midi(n))) or "." for k in range(16)]
    print(f"bar {b + 1:2d} {bs:6.2f}| " + " | ".join(f"{c:>9s}" for c in cells))
