"""Typeset 《一生所爱》 live version (Beyond Imagination Music Live, 2015) — 吉他弹唱谱, transcribed by ear.
Standard tuning, no capo, E-minor shapes; fingering patterns after 大树音乐屋's tutorial."""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import math, re
from data import X, CHORDS, E, INTRO1, EM, DD, CC, GG, S_C, S_G, S_D, S_EM, ENDING

pdfmetrics.registerFont(TTFont("YH", "C:/Windows/Fonts/msyh.ttc", subfontIndex=0))
pdfmetrics.registerFont(TTFont("YHB", "C:/Windows/Fonts/msyhbd.ttc", subfontIndex=0))

PW, PH = A4
ML, MR, MT, MB = 42, 42, 46, 50
CW = PW - ML - MR
GAP = 6.2          # distance between tab strings
RED = (0.82, 0.25, 0.3)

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


# ---------------------------------------------------------------- drawing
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


# ---------------------------------------------------------------- lyrics
VERSE = [
    "[Em]从前现在过去了再不来",
    "[Em]红红落叶长埋尘土内",
    "[D]开始终结总是[Em]没变改",
    "[D]天边的你飘泊[Em]在白云外",
]
VERSE2 = [
    "[Em]情人别后永远再不来",
    "[Em]无言独坐放眼尘世外",
    "[D]鲜花总会凋谢[Em]但会再开",
    "[D]一生所爱隐约[Em]在白云外",
]
CHORUS = [
    "[C]苦海翻起[G]爱恨",
    "[C]在世间难逃[G]避命运",
    "[C]相亲竟不[G]可接近",
    "[D]或我应该[C]相信是[Em]缘份",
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
c.drawCentredString(PW / 2, y[0] - 38, "曲：卢冠廷  词：唐书琛  原唱：卢冠廷    原调 Em  选调 Em    标准调弦  不夹变调夹    4/4    约 83 拍/分")
c.setFont("YH", 8)
c.setFillColorRGB(0.35, 0.35, 0.35)
c.drawCentredString(PW / 2, y[0] - 52, "结构按 Beyond Imagination Music Live（2015，编曲 卢家宏）现场版；指法、节奏型参考大树音乐屋《一生所爱》弹唱教学")
c.setFillColorRGB(0, 0, 0)
y[0] -= 70

label_box(c, "和弦", ML, y[0] - 10)
cx = ML + 50
for name in ["Em", "D", "C", "G", "Am", "B7"]:
    chord_diagram(c, name, cx, y[0], w=22, fs=8)
    cx += 50
y[0] -= 50
note("结构：前奏 → 主歌一 → 副歌 → 间奏 → 主歌二 → 副歌 → 二胡独奏 → 副歌（末句“或我应该相信是缘份”反复）→ 结尾")
note("谱中 × 表示弹该弦上的和弦音（左手按住和弦即可）；扫弦箭头 ↑ 为下扫、↓ 为上扫。实际音高与现场版相同（E 小调）。")
y[0] -= 4

# ---- intro
section("前奏", "反复两遍；每拍：低音 → 3 弦 → 4 弦 → 2 弦，第 2 小节末 6 弦 5→3 品下行接 B7")
tab(INTRO1, ts=(4, 4))

# ---- accompaniment patterns
section("节奏型 1", "主歌、第一遍副歌：每拍弹根音，再弹 3、4、2 弦（D 和弦整组上移一根弦：4、2、3、1 弦）", keep=110)
tab([EM, DD, CC, GG], ts=(4, 4))
section("节奏型 2", "第二遍及结尾副歌：扫弦，第 3 拍开头空过（与前一个上扫相连）", keep=110)
tab([S_C, S_G, S_D, S_EM], ts=(4, 4))

# ---- verse 1
section("主歌一", "节奏型 1，每句 4 小节")
lyrics(VERSE)
bars_line(c, "和弦：| Em | Em | Em | Em |  Em | Em | Em | Em |  D | D | Em | Em |  D | D | Em | Em |", ML + 14, y[0] - 2)
y[0] -= 18

# ---- chorus
section("副歌", "节奏型 1，每个和弦两小节；最后一句 D – C – Em", keep=120)
lyrics(CHORUS)
bars_line(c, "和弦：| C | C | G | G | ×3   | D | C | Em | Em |", ML + 14, y[0] - 2)
y[0] -= 18

section("间奏", "同前奏（弹一遍），接主歌二")

# ---- verse 2 + chorus
section("主歌二", "节奏型 1，和弦同主歌一", keep=120)
lyrics(VERSE2)
section("副歌", "改用节奏型 2 扫弦", keep=120)
lyrics(CHORUS)

# ---- erhu solo
section("二胡独奏", "约 19 小节，吉他用节奏型 1 伴奏", keep=70)
bars_line(c, "| Em | Em | Em | Em |  Em | Em | Em | Em |  D | D | Em | Em |  D | D | Em | Em |  Em | Em | Em |", ML + 14, y[0] - 4)
y[0] -= 20

# ---- final chorus + ending
section("副歌（结尾）", "节奏型 2，末句反复三次", keep=140)
lyrics(CHORUS[:3] + [CHORUS[3] + "  ×3"])
section("结尾", "末句最后一遍放慢，D、C、Em 各扫一下，Em 延长", keep=110)
tab(ENDING, per_line=2, final=True, width=CW * 0.5)

footer()
c.save()
print("pages", page[0])
