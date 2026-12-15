"""Music data for 《一生所爱》 live version: standard tuning, no capo, E-minor shapes (fingering after 大树音乐屋). Shared by score.py and synth.py."""
X = "×"
TEMPO = 83
CAPO = 0

# frets from string 6 to string 1; -1 = muted, 0 = open; base = first fret shown
CHORDS = {
    "Em": ([0, 2, 2, 0, 0, 0], 1),
    "D": ([-1, -1, 0, 2, 3, 2], 1),
    "G": ([3, 2, 0, 0, 0, 3], 1),
    "C": ([-1, 3, 2, 0, 1, 0], 1),
    "Am": ([-1, 0, 2, 2, 1, 0], 1),
    "B7": ([-1, 2, 1, 2, 0, 2], 1),
}
ROOT = {"Em": 6, "G": 6, "Am": 5, "C": 5, "B7": 5, "D": 4}


def E(d, notes=(), chord=None, tech=None, tie=False, strum=None, arp=False, rest=False, harm=False, rng=(1, 6)):
    return dict(d=d, n=list(notes), chord=chord, tech=tech, tie=tie, strum=strum, arp=arp, rest=rest, harm=harm, rng=rng)


def beat(chord, label, strings):
    """One beat of four sixteenths; each entry is a string number or a tuple of strings plucked together."""
    ev = []
    for i, s in enumerate(strings):
        ss = s if isinstance(s, tuple) else (s,)
        ev.append(E(1, [(x, X) for x in ss], chord if (i == 0 and label) else None))
    return ev


def p1(chord, beats=4, top=None):
    """节奏型 1: root, then strings 3, 4, 2 on every beat (D moves the figure up a string set: 4, 2, 3, 1)."""
    r = ROOT[chord]
    fig = [4, 2, 3, 1] if chord == "D" else [r, 3, 4, top or 2]
    return [e for b in range(beats) for e in beat(chord, b == 0, fig)]


def p2(chord):
    """节奏型 2 (strum): ↑ ↑(1-3) | ↑ ↑↓ | (tie) ↓ ↑ | ↑ ↑↓ ; '↑' = downstroke, as in 大树's chart."""
    lo = ROOT[chord]
    dn = lambda d, a=1, b=lo, c=None: E(d, chord=c, strum="up", rng=(a, b))
    up = lambda d: E(d, strum="down", rng=(1, 3))
    return [dn(2, c=chord), dn(2, 1, 3),
            dn(2), dn(1), up(1),
            E(1, rest=True), up(1), dn(2),
            dn(2), dn(1), up(1)]


def strum1(chord, d):
    return E(d, chord=chord, strum="up", rng=(1, ROOT[chord]))


# Intro (大树): Am | Em (+ 6th-string walk-down 5→3) | B7 (top note = strings 1+2) | Em
IN_AM = p1("Am")
IN_EM1 = p1("Em", beats=3) + [E(2, [(6, "5")]), E(2, [(6, "3")])]
IN_B7 = p1("B7", top=(2, 1))
IN_EM = p1("Em")
INTRO1 = [IN_AM, IN_EM1, IN_B7, IN_EM]

EM, DD, CC, GG = p1("Em"), p1("D"), p1("C"), p1("G")
S_EM, S_D, S_C, S_G = p2("Em"), p2("D"), p2("C"), p2("G")
ENDING = [[strum1("D", 8), strum1("C", 8)], [strum1("Em", 16)]]

# Bar-by-bar arrangement (live structure)
INTRO = INTRO1 * 2
VERSE_BARS = [EM] * 8 + [DD, DD, EM, EM, DD, DD, EM, EM]
CHORUS_BARS = [CC, CC, GG, GG] * 3 + [DD, CC, EM, EM]
INTERLUDE = INTRO1
CHORUS_STRUM = [S_C, S_C, S_G, S_G] * 3 + [S_D, S_C, S_EM, S_EM]
LAST_LINE = [S_D, S_C, S_EM, S_EM]
