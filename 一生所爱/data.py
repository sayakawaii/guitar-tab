"""Music data for 《一生所爱》 live version: Drop D tuning, capo 2, D-key shapes (sounds in E minor). Shared by score.py and synth.py."""
X = "×"
TEMPO = 83
CAPO = 2

# frets from string 6 to string 1; -1 = muted, 0 = open; base = first fret shown
CHORDS = {                     # Drop D: string 6 is D
    "Dm": ([0, 0, 0, 2, 3, 1], 1),
    "D": ([0, 0, 0, 2, 3, 2], 1),
    "C": ([-1, 3, 2, 0, 1, 0], 1),
    "Bbmaj7": ([-1, 1, 0, 2, 3, -1], 1),
    "F": ([3, 0, 3, 2, -1, -1], 1),
    "Dm/A": ([-1, 0, 0, 2, 3, 1], 1),
}


def E(d, notes=(), chord=None, tech=None, tie=False, strum=None, arp=False, rest=False, harm=False, rng=(1, 6)):
    return dict(d=d, n=list(notes), chord=chord, tech=tech, tie=tie, strum=strum, arp=arp, rest=rest, harm=harm, rng=rng)


def pulse(chord, root, mid, top, label=True):
    """Thumb keeps straight eighths on the root; fingers add a mid note on beats 1/3 and two treble notes on 2/4."""
    ev = []
    for beat in range(4):
        notes = [root] + ([mid] if beat % 2 == 0 else list(top))
        ev.append(E(2, notes, chord if (beat == 0 and label) else None))
        ev.append(E(2, [root]))
    return ev


DM = pulse("Dm", (6, "0"), (4, "0"), [(3, "2"), (2, "3")])
DMA = pulse("Dm/A", (5, "0"), (4, "0"), [(3, "2"), (2, "3")])
CC = pulse("C", (5, "3"), (4, "2"), [(2, "1"), (1, "0")])
BB = pulse("Bbmaj7", (5, "1"), (4, "0"), [(3, "2"), (2, "3")])
FF = pulse("F", (6, "3"), (5, "0"), [(4, "3"), (3, "2")])

# Intro: open D-string pulse with the 4th-string F→F# hammer-on (blues colour), then a D-minor pentatonic fill
IN1 = [E(2, [(6, "0"), (5, "0")], "D"), E(2, [(5, "0")]), E(2, [(6, "0"), (5, "0")]), E(1, [(4, "3")], tech="h"), E(1, [(4, "4")]),
       E(2, [(6, "0"), (3, "2"), (2, "3")]), E(2, [(5, "0")]), E(2, [(6, "0"), (5, "0")]), E(2, [(4, "4"), (3, "2")])]
IN3 = [E(2, [(6, "0"), (3, "0")], "Dm"), E(1, [(4, "2")]), E(1, [(4, "3")]), E(2, [(6, "0"), (4, "3")]), E(2, [(2, "3")]),
       E(2, [(6, "0"), (4, "3")]), E(2, [(3, "0")]), E(4, [(6, "0"), (2, "1")])]
IN4 = [E(2, [(6, "0"), (2, "1")]), E(1, [(3, "2")]), E(1, [(3, "0")]),
       E(4, [(6, "0"), (5, "0"), (4, "0"), (3, "2"), (2, "3"), (1, "2")], "D", arp=True),
       E(2, [(6, "0"), (5, "0")]), E(2, [(5, "0")]), E(2, [(6, "0"), (3, "2"), (2, "3")]), E(2, [(5, "0")])]
END = [E(16, [(6, "0"), (5, "0"), (4, "0"), (3, "2"), (2, "3"), (1, "1")], "Dm", arp=True)]

# Bar-by-bar arrangement (follows the chord charts in the score)
INTRO = [IN1, IN1, IN3, IN4]
VERSE_BARS = [DM] * 8 + [CC, CC, DM, DM, CC, CC, DM, DM]
CHORUS_BARS = [BB, BB, FF, FF] * 3 + [CC, BB, DM, DMA]
INTERLUDE = [DMA, DM]
LAST_LINE = [CC, BB, DM, DM]
OUTRO = [DM, DM, END]
