#!/usr/bin/env python3
"""Proof scene for manim-video: Kelly distribution transform, vertical 1080x1920.

Reads proof/voz/timing.json (narration durations) so each visual segment lasts
exactly narration + 0.35s pause (last scene +0.6s tail). Numbers are the audited
ones from sports-finance-analytics/docs/data/kelly.json (p=55%, odds 2.00,
$1,000, 1,000 paths x 250 bets, seed 42, ruin = bankroll ever <= $100).
Curves: KDE (log10 final bankroll) of a seed-42 re-simulation whose medians
reproduce the audited $2,431 / $3,164 / $789 exactly; ruin % shown is audited.
"""
import json, random
from pathlib import Path
import numpy as np
from manim import *

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30
config.background_color = "#FAF3E7"

CREAM = "#FAF3E7"; INK = "#2B241E"; TERRA = "#B45F2F"; TEAL = "#1F7A72"; GOLD = "#C9982E"
FONT = "DejaVu Sans"
HERE = Path(__file__).parent
TIMING = json.loads((HERE / "proof/voz/timing.json").read_text())
SEG = []
for i, s in enumerate(TIMING["scenes"]):
    SEG.append(s["duration"] + (0.6 if i == len(TIMING["scenes"]) - 1 else 0.35))

# --- audited data -----------------------------------------------------------
CASES = [
    # label, fraction, median $, ruin %, color
    ("Medio Kelly · 5%", 0.05, 2431, "0.0%", TEAL),
    ("Kelly completo · 10%", 0.10, 3164, "3.7%", GOLD),
    ("Doble Kelly · 20%", 0.20, 789, "47.2%", TERRA),
]

def finals(f):
    rng = random.Random(42); out = []
    for _ in range(1000):
        b = 1000.0
        for _ in range(250):
            b *= (1 + f) if rng.random() < 0.55 else (1 - f)
        out.append(b)
    return np.log10(np.maximum(out, 1.0))

GRID = np.linspace(1.7, 4.45, 160)          # log10 $ : ~$50 .. ~$28k
def kde(vals, bw=0.13):
    d = np.exp(-0.5 * ((GRID[:, None] - vals[None, :]) / bw) ** 2).mean(axis=1)
    return d / (bw * np.sqrt(2 * np.pi))

DENS = [kde(finals(f)) for _, f, *_ in CASES]
DMAX = max(d.max() for d in DENS)

# plot geometry, inside visual zone y in [-3.17, 5.0]
PX0, PX1, PY0, PY1 = -3.45, 3.45, -2.35, 1.55
def px(logv): return PX0 + (logv - GRID[0]) / (GRID[-1] - GRID[0]) * (PX1 - PX0)
def py(dens): return PY0 + dens / DMAX * (PY1 - PY0)

def curve(i, color=None, width=7, fill=0.18):
    pts = [[px(g), py(d), 0] for g, d in zip(GRID, DENS[i])]
    line = VMobject().set_points_smoothly([np.array(p) for p in pts])
    line.set_stroke(color or CASES[i][4], width=width)
    area = VMobject()
    area.set_points_as_corners([np.array([PX0, PY0, 0])] + [np.array(p) for p in pts]
                               + [np.array([PX1, PY0, 0])])
    area.set_fill(color or CASES[i][4], opacity=fill).set_stroke(width=0)
    return VGroup(area, line)

def txt(s, size=40, color=INK, bold=True, max_w=7.9):
    t = Text(s, font=FONT, font_size=size, color=color,
             weight=BOLD if bold else NORMAL)
    if t.width > max_w:
        t.scale(max_w / t.width)
    return t

class KellyManim(Scene):
    def chrome(self):
        # checker strips top/bottom (marca zone 0-100px, bottom 1884-1920px)
        strips = VGroup()
        for y in (7.83, -7.85):
            for i in range(18):
                sq = Square(0.5, fill_color=TERRA if i % 2 else TEAL,
                            fill_opacity=0.9, stroke_width=0)
                sq.move_to([-4.25 + i * 0.5, y, 0]); strips.add(sq)
        brand = txt("| Eduardo Ramos, CFA", 34).move_to([0, 7.35, 0])
        pill = RoundedRectangle(width=7.9, height=1.6, corner_radius=0.28,
                                fill_color="#FFFDF6", fill_opacity=1,
                                stroke_color=INK, stroke_width=2).move_to([0, -4.33, 0])
        footer = VGroup(
            txt("Simulación Monte Carlo · p=55% · cuota 2.00 · 1,000×250 · semilla 42", 27, bold=False),
            txt("Educación, no recomendación de inversión ni de apuestas", 27, TERRA),
        ).arrange(DOWN, buff=0.12).move_to([0, -5.95, 0])
        self.add(strips, brand, pill, footer)

    def axes(self):
        g = VGroup()
        g.add(Line([PX0, PY0, 0], [PX1, PY0, 0], color=INK, stroke_width=3))
        for val, lab in [(100, "$100"), (1000, "$1,000"), (10000, "$10,000")]:
            x = px(np.log10(val))
            g.add(Line([x, PY0, 0], [x, PY0 + 0.14, 0], color=INK, stroke_width=3))
            g.add(txt(lab, 30, bold=False).move_to([x, PY0 - 0.34, 0]))
        g.add(txt("Banca final (escala log) →", 30, bold=False).move_to([0, PY0 - 0.72, 0]))
        # ruin threshold at $100
        x = px(2.0)
        g.add(DashedLine([x, PY0, 0], [x, PY1 - 0.2, 0], color=TERRA, stroke_width=3))
        g.add(txt("ruina\n≤$100", 26, TERRA).move_to([x - 0.55, PY1 - 0.45, 0]))
        return g

    def badge(self, i):
        label, _, median, ruin, color = CASES[i]
        card = RoundedRectangle(width=7.6, height=1.75, corner_radius=0.22,
                                fill_color="#FFFDF6", fill_opacity=1,
                                stroke_color=color, stroke_width=4)
        t1 = txt(label, 40, color, max_w=7.0)
        t2 = txt(f"Mediana ${median:,}   ·   Ruina {ruin}", 46, max_w=7.0)
        return VGroup(card, VGroup(t1, t2).arrange(DOWN, buff=0.14)).move_to([0, 3.55, 0])

    def median_line(self, i):
        x = px(np.log10(CASES[i][2]))
        return DashedLine([x, PY0, 0], [x, PY1 + 0.55, 0],
                          color=CASES[i][4], stroke_width=4)

    def title(self, s, color=INK):
        return txt(s, 58, color).move_to([0, 6.05, 0])

    def construct(self):
        self.chrome()
        # ---- 1 hook: doble curve + ruin stamp
        t = self.title("El doble de lo óptimo\ncasi te arruina")
        ax = self.axes(); cur = curve(2); med = self.median_line(2)
        stamp = VGroup(
            RoundedRectangle(width=4.6, height=1.15, corner_radius=0.18,
                             fill_color=TERRA, fill_opacity=1, stroke_width=0),
            txt("RUINA 47.2%", 54, "#FFFDF6", max_w=4.2)).move_to([0, 3.55, 0])
        self.play(FadeIn(t, shift=DOWN * 0.2), Create(ax), run_time=0.9)
        self.play(Create(cur[1]), FadeIn(cur[0]), Create(med), run_time=1.6)
        self.play(FadeIn(stamp, scale=1.25), run_time=0.6)
        self.wait(max(0.1, SEG[0] - 3.1))
        # ---- 2 setup cards
        t2 = self.title("La simulación")
        cards = VGroup()
        for big, small in [("$1,000", "banca inicial"), ("2.00", "cuota"),
                           ("55%", "acierto real"), ("1,000 × 250", "caminos × apuestas")]:
            c = RoundedRectangle(width=3.65, height=1.9, corner_radius=0.2,
                                 fill_color="#FFFDF6", fill_opacity=1,
                                 stroke_color=TEAL, stroke_width=3)
            cards.add(VGroup(c, VGroup(txt(big, 52, max_w=3.3), txt(small, 30, bold=False, max_w=3.3))
                             .arrange(DOWN, buff=0.1)))
        cards.arrange_in_grid(2, 2, buff=0.35).move_to([0, 0.4, 0])
        note = txt("Apuestas idénticas e independientes, sin costos.\np se asume conocida. Ruina: caer a $100 o menos.",
                   32, bold=False).move_to([0, -2.35, 0])
        self.play(FadeOut(VGroup(cur, med, stamp, ax)), Transform(t, t2), run_time=0.7)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.25) for c in cards],
                              lag_ratio=0.18), run_time=1.8)
        self.play(FadeIn(note), run_time=0.6)
        self.wait(max(0.1, SEG[1] - 3.1))
        # ---- 3-5 distribution transforms medio -> completo -> doble
        ax = self.axes()
        self.play(FadeOut(VGroup(cards, note)),
                  Transform(t, self.title("¿Cuánto apostar?")), run_time=0.35)
        self.play(Create(ax), run_time=0.35)
        cur, med, badge = curve(0), self.median_line(0), self.badge(0)
        self.play(Create(cur[1]), FadeIn(cur[0]), Create(med), FadeIn(badge, shift=DOWN * 0.2),
                  run_time=1.9)
        self.wait(max(0.1, SEG[2] - 2.6))
        for seg_i, case_i in [(3, 1), (4, 2)]:
            ncur, nmed, nbadge = curve(case_i), self.median_line(case_i), self.badge(case_i)
            self.play(Transform(cur, ncur), Transform(med, nmed),
                      Transform(badge, nbadge), run_time=2.2)
            self.wait(max(0.1, SEG[seg_i] - 2.2))
        # ---- 6 cierre: three curves + discreet brand. Never the Cauce close here:
        # Cauce does not appear next to betting, Kelly or sports content.
        self.play(FadeOut(badge), FadeOut(ax), FadeOut(med), Transform(t, self.title("Sobrevivir para\nseguir jugando")),
                  run_time=0.7)
        others = VGroup(curve(0, width=5, fill=0.10), curve(1, width=5, fill=0.10))
        legend = VGroup(*[txt(f"- {c[0]}: mediana ${c[2]:,}, ruina {c[3]}", 34, c[4], max_w=7.9)
                          for c in CASES]).arrange(DOWN, buff=0.16,
                                                   aligned_edge=LEFT).move_to([0, 3.55, 0])
        firma = txt("| Eduardo Ramos, CFA", 34, "#6E6052", bold=False).move_to([0, -2.85, 0])
        self.play(FadeIn(others), FadeIn(legend), run_time=1.2)
        self.play(FadeIn(firma, shift=UP * 0.15), run_time=0.6)
        self.wait(max(0.1, SEG[5] - 2.5))
