"""Draw the illustrations in assets/art/ as small SVG files.

The character is Miguel Arias's own cartoon (assets/art/miguel.svg), never redrawn; everything around it is drawn here.

    python tools/make_art.py
"""
import re
from math import cos, pi, sin
from pathlib import Path
from random import Random

ART = Path(__file__).resolve().parents[1] / "assets" / "art"
W, H = 760, 420
RED, RUST, DEEP = "#8d1216", "#ac4d36", "#821119"
POS, NEG, INK, PAPER = "#2a78d6", "#b3262b", "#211a1a", "#ffffff"
SKY, ROSE, CREAM, GROUND, GREY = "#d6e6f8", "#f9e4e0", "#faf6f4", "#eadfdb", "#8a7d7a"


def face(x=14, y=-46, s=0.30, flip=False):
    inner = re.search(r"<svg[^>]*>(.*)</svg>", (ART / "miguel.svg").read_text(encoding="utf-8"), re.S).group(1)
    turn = f"translate({x + 1330 * s} {y}) scale({-s} {s})" if flip else f"translate({x - 200 * s} {y}) scale({s})"
    return f'<g transform="{turn}">{inner}</g>'


def line(pts, color=INK, w=4, dash="", fill="none", o=1):
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    dash = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"{dash}/>'


def text(x, y, s, size=20, color=INK, weight=700, anchor="middle"):
    return (f'<text x="{x}" y="{y}" font-family="system-ui,Segoe UI,Roboto,sans-serif" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{s}</text>')


def card(x, y, w, h, fill=PAPER, stroke=GROUND, r=16):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def bubble(x, y, w, h, fill=PAPER, stroke=INK, tail=-1, inside=""):
    """A speech bubble; tail -1 points down left, 1 down right."""
    t = x + (w * .24 if tail < 0 else w * .76)
    return (f'<path d="M{x + 18} {y}H{x + w - 18}q18 0 18 18V{y + h - 18}q0 18 -18 18H{t + 14}L{t + 18 * tail} {y + h + 24}L{t - 14} {y + h}H{x + 18}q-18 0 -18 -18V{y + 18}q0 -18 18 -18Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="4" stroke-linejoin="round"/>{inside}')


def plus(x, y, r=13, c=POS):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' + line([(x - r * .5, y), (x + r * .5, y)], PAPER, r * .28) + line([(x, y - r * .5), (x, y + r * .5)], PAPER, r * .28)


def minus(x, y, r=14, c=NEG):
    return f'<path d="M{x} {y - r}L{x + r} {y}L{x} {y + r}L{x - r} {y}Z" fill="{c}"/>' + line([(x - r * .42, y), (x + r * .42, y)], PAPER, r * .26)


def scribble(x, y, w, rows, color="#c9bfbb", gap=20):
    r = Random(x + y)
    return "".join(line([(x, y + i * gap), (x + w * r.uniform(.55, 1), y + i * gap)], color, 7) for i in range(rows))


def scene(name, title, *parts, bg=CREAM, w=W, h=H):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">'
           f'<title>{title}</title><defs><clipPath id="p"><rect width="{w}" height="{h}" rx="26"/></clipPath></defs>'
           f'<g clip-path="url(#p)"><rect width="{w}" height="{h}" fill="{bg}"/>{"".join(parts)}</g></svg>\n')
    (ART / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
    print(f"{name}.svg {len(svg) / 1024:.0f} KB")


def crowd(rng, w, h, n, keep):
    out = []
    for _ in range(n):
        x, y, s = rng.uniform(10, w - 90), rng.uniform(16, h - 80), rng.uniform(.5, 1)
        if keep(x, y):
            good = x > w / 2
            out.append(bubble(round(x), round(y), round(84 * s), round(50 * s), PAPER, POS if good else NEG, 1 if good else -1,
                              (plus if good else minus)(round(x + 42 * s), round(y + 25 * s), round(13 * s))).replace('stroke-width="4"', 'stroke-width="3"', 1))
    return "".join(out)


def hero(name="hero", w=1200, h=460):
    rng = Random(8)
    scene(name, "Miguel's cartoon between comments in Spanish and comments in English",
          f'<rect width="{w / 2}" height="{h}" fill="{ROSE}"/><rect x="{w / 2}" width="{w / 2}" height="{h}" fill="{SKY}"/>',
          crowd(rng, w, h, 34, lambda x, y: (x < 60 or 330 < x < 390 or 735 < x < 790 or x > 1040) or y > 330 and (x < 330 or x > 800)),
          bubble(80, 70, 260, 120, PAPER, INK, 1, text(210, 120, "¿Qué mejorarías?", 26, RED) + scribble(112, 148, 190, 2, gap=18)),
          bubble(800, 56, 270, 120, PAPER, INK, -1, text(935, 106, "What did you like?", 26, POS) + scribble(832, 134, 200, 2, gap=18)),
          face(w / 2 - 160, 4, .295), w=w, h=h)


def lessons():
    r = Random(5)
    board = card(372, 52, 350, 300)

    scene("lesson-1", "Two questions on a survey form, each with a handwritten answer", board,
          text(396, 98, "What did you like?", 23, POS, 700, "start"), scribble(398, 124, 270, 3), plus(690, 92, 15),
          line([(396, 198), (700, 198)], GROUND, 3), text(396, 240, "What would you change?", 23, NEG, 700, "start"), scribble(398, 266, 270, 3), minus(690, 234, 16), face(), bg=SKY)

    bars = [("great", 130, 1), ("learned", 96, 1), ("boring", 118, 0), ("never", 74, 0), ("the", 8, 1)]
    parts = []
    for i, (w_, n, good) in enumerate(bars):
        y = 84 + i * 52
        parts += [text(476, y + 22, w_, 22, INK, 700, "end"), f'<rect x="492" y="{y}" width="{n * 1.6:.0f}" height="30" rx="8" fill="{POS if good else NEG}"/>']
    scene("lesson-2", "Each word has a bar: some pull towards positive, others towards negative", f'<g transform="translate(-334 0)">{board}{"".join(parts)}</g>', face(400, flip=True), bg=ROSE)

    dots = []
    for cx, cy, word, c in ((470, 130, "teacher · docente", RED), (620, 190, "library · biblioteca", RUST), (480, 280, "boring · aburrido", NEG)):
        dots += [f'<circle cx="{cx + 34 * cos(k):.0f}" cy="{cy + 20 * sin(k * 1.7):.0f}" r="7" fill="{c}" opacity=".75"/>' for k in [2 * pi * j / 7 + r.random() for j in range(7)]]
        dots.append(text(cx + (0 if cx < 600 else 2), cy + 46, word, 17, INK))
    scene("lesson-3", "A map where words with the same meaning are neighbours in both languages", board, *dots, face(), bg=CREAM)

    words = ["not", "difficult", "at all"]
    xs = [108, 226, 334]
    arcs = "".join(f'<path d="M{a} 176Q{(a + b) / 2} {110 - abs(a - b) * .12:.0f} {b} 176" fill="none" stroke="{c}" stroke-width="{w_}" stroke-linecap="round"/>' for a, b, c, w_ in ((108, 226, RED, 9), (226, 334, RUST, 5), (108, 334, GREY, 3)))
    scene("lesson-4", "Arcs connect the words of a sentence: each word looks at the others", f'<g transform="translate(0 0)">{card(38, 52, 350, 300)}</g>', arcs,
          *[card(x - n / 2, 184, n, 46, CREAM, INK, 12) + text(x, 214, w_, 21) for x, w_, n in zip(xs, words, (62, 106, 82))], plus(212, 290, 28), face(400, flip=True), bg=SKY)

    scene("lesson-5", "A bridge between a bubble in Spanish and a bubble in English", bubble(380, 60, 150, 96, PAPER, RED, -1, text(455, 120, "hola", 34, RED)),
          bubble(570, 60, 150, 96, PAPER, POS, 1, text(645, 120, "hello", 34, POS)), f'<path d="M392 290Q550 170 712 290" fill="none" stroke="{INK}" stroke-width="9"/>', line([(376, 292), (728, 292)], INK, 10),
          "".join(line([(x, 290), (x, 290 - 60 * (1 - ((x - 552) / 160) ** 2))], GREY, 4) for x in range(424, 700, 32)), f'<path d="M340 350q32 -18 64 0t64 0t64 0t64 0t64 0t64 0t64 0V420H340Z" fill="#8fb4de"/>', face(), bg=CREAM)

    rows = "".join(text(70, 112 + 50 * i, str(i + 1), 21, GREY) + scribble(96, 106 + 50 * i, 130, 1) + "".join(
        f'<circle cx="{262 + 24 * k}" cy="{106 + 50 * i}" r="8" fill="{RED if k == a else PAPER}" stroke="{GREY}" stroke-width="2.5"/>' for k in range(5)) for i, a in enumerate((4, 3, 4, 2, 4)))
    scene("lesson-6", "A survey form with ratings from one to five", card(38, 52, 350, 300), rows, face(400, flip=True), bg=ROSE)

    crowds = []
    for cx, cy, n, c, s in ((450, 130, 15, RED, 34), (620, 120, 12, POS, 28), (560, 215, 10, "#2f7d6d", 24), (450, 290, 12, RUST, 30), (650, 290, 9, "#7a5aa6", 24)):
        crowds += [f'<circle cx="{cx + r.gauss(0, s * .55):.0f}" cy="{cy + r.gauss(0, s * .42):.0f}" r="7" fill="{c}" opacity=".8"/>' for _ in range(n)]
        crowds.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{s * 1.75:.0f}" ry="{s * 1.35:.0f}" fill="none" stroke="{c}" stroke-width="3" stroke-dasharray="3 9" stroke-linecap="round"/>')
    scene("lesson-7", "Comments on a map form five crowds", board, *crowds, face(), bg=SKY)


def social():
    """The card shown when someone shares the link. Open it in a browser at 1200 x 630 and save it as figures/social-card.png."""
    w, h = 1200, 630
    scene("social-card", "What are students telling us? Word counts and BERT in Spanish and English",
          f'<rect width="{w / 2}" height="{h}" fill="{ROSE}"/><rect x="{w / 2}" width="{w / 2}" height="{h}" fill="{SKY}"/>',
          crowd(Random(3), w, h, 40, lambda x, y: x > 1060 and y < 90 or y > 530 and x > 560 or x < 90 or y < 70 and x > 500),
          card(520, 110, 620, 400), face(86, 20, .37), text(556, 206, "What are students", 54, RED, 800, "start"), text(556, 268, "telling us?", 54, RED, 800, "start"),
          text(556, 332, "From counting words to BERT,", 33, INK, 600, "start"), text(556, 374, "in Spanish and English", 33, INK, 600, "start"),
          text(556, 438, "7 short lessons · live graphs", 25, "#625856", 500, "start"), text(556, 474, "open data from Peru and Canada", 25, "#625856", 500, "start"), w=w, h=h)


if __name__ == "__main__":
    hero()
    social()
    lessons()
