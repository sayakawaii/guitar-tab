"""Typeset 《一生所爱》 live version (Beyond Imagination Music Live, 2015) — 吉他弹唱谱, transcribed by ear.
Drop D tuning (6th string to D), capo 2, D-key shapes; frets are relative to the capo."""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import math, re

pdfmetrics.registerFont(TTFont("YH", "C:/Windows/Fonts/msyh.ttc", subfontIndex=0))
pdfmetrics.registerFont(TTFont("YHB", "C:/Windows/Fonts/msyhbd.ttc", subfontIndex=0))

PW, PH = A4
ML, MR, MT, MB = 42, 42, 46, 50
CW = PW - ML - MR
GAP = 6.2          # distance between tab strings
X = "×"
RED = (0.82, 0.25, 0.3)

# ---------------------------------------------------------------- chords
# frets from string 6 to string 1; -1 = muted, 0 = open; base = first fret shown
CHORDS = {                     # Drop D: string 6 is D
    "Dm": ([0, 0, 0, 2, 3, 1], 1),
    "D": ([0, 0, 0, 2, 3, 2], 1),
    "C": ([-1, 3, 2, 0, 1, 0], 1),
    "Bbmaj7": ([-1, 1, 0, 2, 3, -1], 1),
    "F": ([3, 0, 3, 2, -1, -1], 1),
    "Dm/A": ([-1, 0, 0, 2, 3, 1], 1),
}


def chord_diagram(c, name, x, y, w=22, label=True, fs=7.5):
    """Draw diagram with top-left at (x, y) (y = top of the name)."""
    frets, base = CHORDS[name]
    cell_w, cell_h, rows = w / 5, w / 5 * 1.15, 4
    gx, gy = x, y - fs - 6
    if label:
        c.setFont("YHB", fs)
        c.drawCentredString(gx + w / 2, y - fs + 1, name)
    c.setLineWidth(0.5)
    for i in range(6):
        c.line(gx + i * cell_w, gy, gx + i * cell_w, gy - rows * cell_h)
    for r in range(rows + 1):
        c.line(gx, gy - r * cell_h, gx + w, gy - r * cell_h)
    if base == 1:
        c.setLineWidth(1.6)
        c.line(gx, gy, gx + w, gy)
        c.setLineWidth(0.5)
    else:
        c.setFont("YH", 5.5)
        c.drawRightString(gx - 1.5, gy - cell_h * 0.8, str(base))
    for i, f in enumerate(frets):
        sx = gx + i * cell_w
        if f == -1:
            c.setFont("YH", 5)
            c.drawCentredString(sx, gy + 1.2, "×")
        elif f == 0:
            c.circle(sx, gy + 2.6, 1.3, stroke=1, fill=0)
        else:
            r = f - base
            c.circle(sx, gy - (r + 0.5) * cell_h, 1.6, stroke=0, fill=1)
    return fs + 6 + rows * cell_h + 2


# ---------------------------------------------------------------- tab model
def E(d, notes=(), chord=None, tech=None, tie=False, strum=None, arp=False, rest=False, harm=False, rng=(1, 6)):
    return dict(d=d, n=list(notes), chord=chord, tech=tech, tie=tie, strum=strum, arp=arp, rest=rest, harm=harm, rng=rng)


def label_box(c, text, x, y, fs=9):
    w = pdfmetrics.stringWidth(text, "YHB", fs) + 8
    c.setFillColorRGB(*RED)
    c.roundRect(x, y - 3, w, fs + 6, 2, stroke=0, fill=1)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("YHB", fs)
    c.drawString(x + 4, y + 0.5, text)
    c.setFillColorRGB(0, 0, 0)
    return w


def draw_tab_line(c, bars, x0, ytop, width, diagrams=True, first=False, final=False, time_sig=None,
                  measure_no=None, repeat_end=False):
    """ytop = top of the whole system. Returns height used."""
    diag_h = 40 if diagrams else 12
    y1 = ytop - diag_h                     # string 1
    y6 = y1 - 5 * GAP                      # string 6
    sy = lambda s: y1 - (s - 1) * GAP
    head = 22 if first else 6
    weights = [max(len(b), 5) + 1.5 for b in bars]
    bws = [(width - head) * w / sum(weights) for w in weights]
    c.setLineWidth(0.5)
    for s in range(1, 7):
        c.line(x0, sy(s), x0 + width, sy(s))
    c.setLineWidth(0.8)
    c.line(x0, y1, x0, y6)
    if first:
        c.setFont("YHB", 8)
        for i, ch in enumerate("TAB"):
            c.drawCentredString(x0 + 6, y1 - 9 - i * 9, ch)
        if time_sig:
            c.setFont("YHB", 10)
            c.drawCentredString(x0 + 16, sy(2) - 4, str(time_sig[0]))
            c.drawCentredString(x0 + 16, sy(5) - 2, str(time_sig[1]))
    stem_top, stem_bot = y6 - 4, y6 - 20
    prev_pos = {}  # string -> (x, event) of previous note for techniques / ties
    pending = []   # (string, x_from, kind, label)
    for bi, bar in enumerate(bars):
        bx = x0 + head + sum(bws[:bi])
        bw = bws[bi]
        if measure_no is not None:
            c.setFont("YH", 5.5)
            c.drawString(bx + 1.5, y1 + 2, str(measure_no + bi))
        n = len(bar)
        step = (bw - 12) / max(n, 1)
        xs = [bx + 8 + step * (i + 0.15) for i in range(n)] if n > 1 else [bx + 10]
        # chord diagrams / names
        for e, ex in zip(bar, xs):
            if e["chord"]:
                if diagrams and e["chord"] in CHORDS:
                    chord_diagram(c, e["chord"], ex - 9, ytop, w=18, fs=7)
                else:
                    c.setFont("YHB", 8)
                    c.drawString(ex - 3, y1 + 8, e["chord"])
        # notes
        for e, ex in zip(bar, xs):
            if e["rest"]:
                c.rect(ex - 3, sy(3) - 1.6, 6, 2.6, stroke=0, fill=1)
                continue
            if e["strum"]:
                a, b = e["rng"]
                ya, yb = sy(a) + 1, sy(b) - 1
                c.setLineWidth(0.7)
                c.line(ex, ya, ex, yb)
                tip = ya if e["strum"] == "up" else yb
                dirn = 1 if e["strum"] == "up" else -1
                p = c.beginPath()
                p.moveTo(ex, tip + dirn * 1)
                p.lineTo(ex - 2, tip - dirn * 3.5)
                p.lineTo(ex + 2, tip - dirn * 3.5)
                p.close()
                c.drawPath(p, stroke=0, fill=1)
                c.setLineWidth(0.5)
            if e["arp"]:
                strs = [s for s, _ in e["n"]] or [2, 5]
                ya, yb = sy(min(strs)) + 2, sy(max(strs)) - 2
                p = c.beginPath()
                yy = ya
                p.moveTo(ex - 6, yy)
                k = 0
                while yy - 2 > yb:
                    p.lineTo(ex - 6 + (1.5 if k % 2 == 0 else -1.5), yy - 1.5)
                    yy -= 1.5
                    k += 1
                c.setLineWidth(0.6)
                c.drawPath(p)
                p2 = c.beginPath()
                p2.moveTo(ex - 6, yb + 1)
                p2.lineTo(ex - 7.8, yb + 4)
                p2.lineTo(ex - 4.2, yb + 4)
                p2.close()
                c.drawPath(p2, stroke=0, fill=1)
                c.setLineWidth(0.5)
            for s, txt in e["n"]:
                yy = sy(s)
                if txt == X:
                    c.setLineWidth(0.7)
                    c.line(ex - 2.2, yy - 2.2, ex + 2.2, yy + 2.2)
                    c.line(ex - 2.2, yy + 2.2, ex + 2.2, yy - 2.2)
                    c.setLineWidth(0.5)
                else:
                    label = f"<{txt}>" if e["harm"] else txt
                    c.setFont("YH", 6.8)
                    tw = pdfmetrics.stringWidth(label, "YH", 6.8)
                    c.setFillColorRGB(1, 1, 1)
                    c.rect(ex - tw / 2 - 0.6, yy - 2.6, tw + 1.2, 5.4, stroke=0, fill=1)
                    c.setFillColorRGB(0, 0, 0)
                    c.drawCentredString(ex, yy - 2.3, label)
                # connect technique / tie from previous
                for (ps, px, kind, lab) in [p for p in pending if p[0] == s]:
                    arc(c, px, ex, yy + 3.2, lab)
                    pending.remove((ps, px, kind, lab))
            if e["harm"]:
                c.setFont("YH", 6)
                c.drawString(ex + 10, sy(1) + 3, "Harm. 12品泛音（延音）")
            for s, _ in e["n"]:
                if e["tech"]:
                    pending.append((s, ex, "tech", e["tech"].upper()))
                if e["tie"] and s == min(s2 for s2, _ in e["n"]):
                    pending.append((s, ex, "tie", ""))
        # stems & beams
        t = 0
        groups = {}
        for e, ex in zip(bar, xs):
            groups.setdefault(t // 4, []).append((e, ex))
            t += e["d"]
        for g in groups.values():
            g = [(e, ex) for e, ex in g if not e["rest"]]
            if not g:
                continue
            for e, ex in g:
                bot = stem_bot if e["d"] < 8 else stem_top - 8
                if e["d"] < 16:
                    c.line(ex, stem_top, ex, bot)
                if e["d"] in (3, 6, 12):
                    c.circle(ex + 2.5, bot + 2, 0.7, stroke=0, fill=1)
            short = [(e, ex) for e, ex in g if e["d"] < 4]
            if len(short) >= 2:
                c.setLineWidth(1.6)
                c.line(short[0][1], stem_bot, short[-1][1], stem_bot)
                for i in range(len(short) - 1):
                    if short[i][0]["d"] == 1 and short[i + 1][0]["d"] == 1:
                        c.line(short[i][1], stem_bot + 3, short[i + 1][1], stem_bot + 3)
                    elif short[i][0]["d"] == 1 and (i == 0 or short[i - 1][0]["d"] != 1):
                        c.line(short[i][1], stem_bot + 3, short[i][1] + 4, stem_bot + 3)
                    if i == len(short) - 2 and short[i + 1][0]["d"] == 1 and short[i][0]["d"] != 1:
                        c.line(short[i + 1][1] - 4, stem_bot + 3, short[i + 1][1], stem_bot + 3)
                c.setLineWidth(0.5)
            elif len(short) == 1:
                e, ex = short[0]
                c.setLineWidth(1.2)
                c.line(ex, stem_bot, ex + 4, stem_bot + 4)
                if e["d"] == 1:
                    c.line(ex, stem_bot + 3, ex + 4, stem_bot + 7)
                c.setLineWidth(0.5)
        # bar line
        xe = bx + bw
        c.setLineWidth(0.8)
        c.line(xe, y1, xe, y6)
        c.setLineWidth(0.5)
    if final:
        c.setLineWidth(2.2)
        c.line(x0 + width - 1, y1, x0 + width - 1, y6)
        c.setLineWidth(0.5)
        c.line(x0 + width - 4, y1, x0 + width - 4, y6)
    return diag_h + 5 * GAP + 26


def arc(c, xa, xb, y, label=""):
    p = c.beginPath()
    p.moveTo(xa + 1, y)
    p.curveTo(xa + 2, y + 4, xb - 2, y + 4, xb - 1, y)
    c.setLineWidth(0.5)
    c.drawPath(p)
    if label:
        c.setFont("YH", 5.5)
        c.drawCentredString((xa + xb) / 2, y + 4.2, label)


# ---------------------------------------------------------------- chord-over-lyrics
def chord_lyric_line(c, text, x, y, fs=10.5):
    """text like '[G]让我再看你一[D/#F]遍' ; chord sits above the following char."""
    parts = re.split(r"(\[[^\]]+\])", text)
    cx = x
    chord = None
    last_chord_end = -1e9
    for p in parts:
        if not p:
            continue
        if p.startswith("["):
            chord = p[1:-1]
            continue
        for ch in p:
            w = pdfmetrics.stringWidth(ch, "YH", fs)
            if chord:
                cxx = max(cx, last_chord_end + 3)
                c.setFont("YHB", 9)
                c.setFillColorRGB(0.1, 0.2, 0.55)
                c.drawString(cxx, y + fs + 2, chord)
                c.setFillColorRGB(0, 0, 0)
                last_chord_end = cxx + pdfmetrics.stringWidth(chord, "YHB", 9)
                chord = None
            c.setFont("YH", fs)
            c.drawString(cx, y, ch)
            cx += w + (2 if ch != " " else 4)
    if chord:
        c.setFont("YHB", 9)
        c.setFillColorRGB(0.1, 0.2, 0.55)
        c.drawString(max(cx + 4, last_chord_end + 3), y + fs + 2, chord)
        c.setFillColorRGB(0, 0, 0)
    return fs + 16


# ---------------------------------------------------------------- music data (Drop D, capo 2, D-key shapes; sounds in E minor)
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

VERSE = [
    "[Dm]从前现在过去了再不来",
    "[Dm]红红落叶长埋尘土内",
    "[C]开始终结总是[Dm]没变改",
    "[C]天边的你飘泊[Dm]在白云外",
]
VERSE2 = [
    "[Dm]情人别后永远再不来",
    "[Dm]无言独坐放眼尘世外",
    "[C]鲜花总会凋谢[Dm]但会再开",
    "[C]一生所爱隐约[Dm]在白云外",
]
CHORUS = [
    "[Bbmaj7]苦海翻起[F]爱恨",
    "[Bbmaj7]在世间难逃[F]避命运",
    "[Bbmaj7]相亲竟不[F]可接近",
    "[C]或我应该[Bbmaj7]相信是[Dm]缘份",
]


def bars_line(c, text, x, y):
    """Bar-by-bar chord chart, e.g. 'Em | Em | D | Em'."""
    c.setFont("YHB", 9)
    c.setFillColorRGB(0.1, 0.2, 0.55)
    c.drawString(x, y, text)
    c.setFillColorRGB(0, 0, 0)


# ---------------------------------------------------------------- page flow
c = canvas.Canvas("一生所爱_吉他弹唱谱_卢冠廷现场版.pdf", pagesize=A4)
c.setTitle("一生所爱 吉他弹唱谱（卢冠廷 Beyond Imagination Music Live）")
page = [1]
y = [PH - MT]


def footer():
    c.setFont("YH", 7)
    c.setFillColorRGB(0.45, 0.45, 0.45)
    c.drawCentredString(PW / 2, 26, f"《一生所爱》吉他弹唱谱 · 卢冠廷 Beyond Imagination Music Live（2015）现场版 · 按录音扒写 · 第 {page[0]} 页")
    c.setFillColorRGB(0, 0, 0)


def need(h):
    if y[0] - h < MB:
        footer()
        c.showPage()
        page[0] += 1
        y[0] = PH - MT


def section(title, note=None, keep=60):
    need(keep)
    w = label_box(c, title, ML, y[0] - 10)
    if note:
        c.setFont("YH", 8)
        c.setFillColorRGB(0.55, 0.2, 0.2)
        c.drawString(ML + w + 6, y[0] - 9, note)
        c.setFillColorRGB(0, 0, 0)
    y[0] -= 22


def tab(bars, per_line=4, measure_start=1, final=False, ts=None, diagrams=True, width=None):
    for i in range(0, len(bars), per_line):
        chunk = bars[i:i + per_line]
        w = width or (CW * len(chunk) / per_line if len(chunk) < per_line else CW)
        h = 40 + 5 * GAP + 30 if diagrams else 12 + 5 * GAP + 30
        need(h)
        draw_tab_line(c, chunk, ML, y[0], w, diagrams=diagrams, first=(i == 0), final=final and i + per_line >= len(bars),
                      time_sig=ts if i == 0 else None, measure_no=measure_start + i)
        y[0] -= h


def lyrics(lines):
    for ln in lines:
        need(30)
        y[0] -= chord_lyric_line(c, ln, ML + 14, y[0] - 22)
    y[0] -= 6


def note(text):
    need(14)
    c.setFont("YH", 7.4)
    c.setFillColorRGB(0.35, 0.35, 0.35)
    c.drawString(ML, y[0] - 4, text)
    c.setFillColorRGB(0, 0, 0)
    y[0] -= 13


# ---- header
c.setFont("YHB", 24)
c.drawCentredString(PW / 2, y[0] - 20, "一生所爱")
c.setFont("YH", 9)
c.drawCentredString(PW / 2, y[0] - 38, "曲：卢冠廷  词：唐书琛  原唱：卢冠廷   原调 Em  选调 Dm  Drop D 调弦（6 弦降为 D）  变调夹 2 品  4/4  约 83 拍/分")
c.setFont("YH", 8)
c.setFillColorRGB(0.35, 0.35, 0.35)
c.drawCentredString(PW / 2, y[0] - 52, "版本：Beyond Imagination Music Live（2015，环球唱片官方现场视频，编曲 卢家宏）· 吉他 + 二胡 · 本谱按现场录音扒写")
c.setFillColorRGB(0, 0, 0)
y[0] -= 70

label_box(c, "和弦", ML, y[0] - 10)
cx = ML + 50
for name in ["Dm", "D", "C", "Bbmaj7", "F", "Dm/A"]:
    chord_diagram(c, name, cx, y[0], w=22, fs=8)
    cx += 50
y[0] -= 50
note("结构：前奏 → 主歌一 → 副歌 → 间奏（2 小节）→ 主歌二 → 副歌 → 二胡独奏 → 副歌（末句“或我应该相信是缘份”反复）→ 尾奏")
note("6 弦降为 D 后夹 2 品：6 弦、4 弦空弦是持续的低音（实际音 E），整首几乎都在 D 小调指法的开放把位上；谱中品位均从变调夹算起。")
note("和弦名按指法写；实际音高高一个全音：Dm=Em，C=D，Bbmaj7=Cmaj7，F=G。前奏开头的 4 弦 3→4 品击弦（F→F#）带出 D 大三和弦的蓝调色彩。")
y[0] -= 4

# ---- intro
section("前奏", "6 弦、5 弦空弦的八分音符律动 + 4 弦 F→F# 击弦，第 3、4 小节是 D 小调五声音阶的过门")
tab([IN1, IN1, IN3, IN4], ts=(4, 4))

# ---- accompaniment patterns
section("伴奏型", "拇指在根音上持续弹八分音符，食指/中指在 1、3 拍加一个中音，2、4 拍弹两根高音弦", keep=110)
tab([DM, CC, BB, FF], ts=(4, 4))
note("Dm、C、Bbmaj7、F 四种和弦都用同一个律动，只换根音和上方音；副歌最后的 Dm/A 把拇指移到 5 弦空弦。")
note("拇指可以用右手掌根轻轻压住低音弦，弹出更有弹性的“闷音”律动。")

# ---- verse 1
section("主歌一", "每句 4 小节")
lyrics(VERSE)
bars_line(c, "和弦：| Dm | Dm | Dm | Dm |  Dm | Dm | Dm | Dm |  C | C | Dm | Dm |  C | C | Dm | Dm |", ML + 14, y[0] - 2)
y[0] -= 18

# ---- chorus
section("副歌", "每个和弦两小节；最后一句 C – Bbmaj7 – Dm", keep=120)
lyrics(CHORUS)
bars_line(c, "和弦：| Bbmaj7 | Bbmaj7 | F | F | ×3   | C | Bbmaj7 | Dm | Dm/A |", ML + 14, y[0] - 2)
y[0] -= 18

section("间奏", "2 小节，接主歌二")
tab([DMA, DM], width=CW * 0.5, ts=(4, 4))

# ---- verse 2 + chorus
section("主歌二", "和弦同主歌一", keep=120)
lyrics(VERSE2)
section("副歌", "同上", keep=120)
lyrics(CHORUS)

# ---- erhu solo
section("二胡独奏", "约 19 小节，吉他按主歌和弦伴奏（同一律动）", keep=70)
bars_line(c, "| Dm | Dm/A | Dm | Dm |  Dm | Dm | Dm | Dm |  C | C | Dm | Dm |  C | C | Dm | Dm |  Dm | Dm | Dm |", ML + 14, y[0] - 4)
y[0] -= 20

# ---- final chorus + outro
section("副歌（结尾）", "末句反复三次后进尾奏", keep=140)
lyrics(CHORUS[:3] + [CHORUS[3] + "  ×3"])
section("尾奏", "Dm 律动 2 小节后琶音收尾（现场结尾 F、F# 都有出现，用 Dm 或 D 收都可以）", keep=110)
tab([DM, DM, END], per_line=3, final=True, measure_start=1, width=CW * 0.75)

footer()
c.save()
print("pages", page[0])
