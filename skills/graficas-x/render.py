#!/usr/bin/env python3
"""graficas-x: grafica PNG 1600x900 para el feed de X, desde un JSON.

PIL + stdlib. Sin red, sin descargas, sin codigo de terceros.
Identidad Eduardo Ramos, CFA: crema, terracota, teal.

Uso:
    python3 render.py spec.json salida.png
    python3 render.py --ejemplo salida.png     # spec de la final 2022

Tipos: "bars" (barras horizontales, simples o apiladas) y
"curve" (linea con area). La fuente y el disclaimer van DENTRO
de la imagen: si la grafica se comparte sola, se explica sola.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 900
MARGIN = 72

CREAM = (247, 240, 228)
CREAM_DARK = (238, 222, 200)
INK = (32, 26, 20)
TERRA = (180, 95, 47)
TEAL = (31, 122, 114)
MUTED = (110, 96, 82)
COLORS = {"terra": TERRA, "teal": TEAL, "ink": INK, "muted": MUTED,
          "cream_dark": CREAM_DARK}

FONT_CANDIDATES = {
    "black": ["/usr/share/fonts/truetype/noto/NotoSansDisplay-Black.ttf",
              "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "bold": ["/usr/share/fonts/truetype/noto/NotoSansDisplay-Bold.ttf",
             "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "regular": ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
}


def font(kind, size):
    for path in FONT_CANDIDATES[kind]:
        if os.path.exists(path):
            return ImageFont.truetype(path, int(size))
    return ImageFont.load_default()


def text_w(draw, s, f):
    box = draw.textbbox((0, 0), s, font=f)
    return box[2] - box[0]


def fit_font(draw, s, kind, size, max_w, min_size=20):
    """Achica la fuente hasta que `s` quepa en max_w. Falla si no cabe."""
    while size > min_size and text_w(draw, s, font(kind, size)) > max_w:
        size -= 4
    f = font(kind, size)
    if text_w(draw, s, f) > max_w:
        raise ValueError(f"texto no cabe ni a {min_size}px: {s!r} "
                         f"({text_w(draw, s, f)}px > {max_w}px). Acortalo.")
    return f, size


def wrap(draw, s, kind, size, max_w, max_lines, min_size=22):
    """Parte en lineas que quepan; achica la fuente si sobran lineas."""
    while True:
        f = font(kind, size)
        lines, cur = [], ""
        for word in s.split():
            trial = f"{cur} {word}".strip()
            if text_w(draw, trial, f) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        if len(lines) <= max_lines:
            # ninguna linea suelta puede pasarse del ancho
            if all(text_w(draw, ln, f) <= max_w for ln in lines):
                return lines, f, size
        if size <= min_size:
            raise ValueError(f"texto no cabe en {max_lines} lineas x "
                             f"{max_w}px: {s!r}. Acortalo.")
        size -= 4


def draw_bars(draw, spec, x0, y0, x1, y1):
    bars = spec["bars"]
    if not 1 <= len(bars) <= 6:
        raise ValueError("bars: entre 1 y 6 barras (mas no se lee en movil)")
    totals = []
    for b in bars:
        if "segments" in b:
            totals.append(sum(s["value"] for s in b["segments"]))
        else:
            totals.append(b["value"])
    vmax = max(totals)
    if vmax <= 0:
        raise ValueError("bars: el valor maximo debe ser positivo")
    # 20% de aire a la derecha para la etiqueta del total
    scale = (x1 - x0) / (vmax * 1.20)

    legend = spec.get("legend") or []
    legend_h = 52 if legend else 0
    slot = (y1 - y0 - legend_h) / len(bars)
    bar_h = min(96, slot * 0.52)

    for i, (bar, total) in enumerate(zip(bars, totals)):
        top = y0 + i * slot
        label = bar["label"]
        f_lab, _ = fit_font(draw, label, "bold", 36, x1 - x0 - 160)
        draw.text((x0, top), label, font=f_lab, fill=INK)
        if bar.get("note"):
            f_note, _ = fit_font(draw, bar["note"], "regular", 30, 420)
            draw.text((x1, top + 4), bar["note"], font=f_note,
                      fill=MUTED, anchor="ra")
        by = top + 52
        segments = bar.get("segments") or [
            {"value": bar["value"], "color": bar.get("color", "teal"),
             "label": bar.get("segment_label", "")}]
        cx = x0
        for seg in segments:
            seg_w = seg["value"] * scale
            color = COLORS.get(seg.get("color", "teal"), TEAL)
            draw.rectangle([cx, by, cx + seg_w, by + bar_h], fill=color)
            seg_label = seg.get("label", "")
            if seg_label:
                # etiqueta dentro solo si cabe con aire; si no, solo el valor
                f_seg, _ = fit_font(draw, seg_label, "bold", 30,
                                    max(seg_w - 28, 10), min_size=20) \
                    if seg_w > 90 else (None, 0)
                if f_seg and text_w(draw, seg_label, f_seg) <= seg_w - 28:
                    draw.text((cx + seg_w / 2, by + bar_h / 2), seg_label,
                              font=f_seg, fill=CREAM, anchor="mm")
            cx += seg_w
        display = bar.get("display", f"{total:g}")
        f_tot, _ = fit_font(draw, display, "black", 52, 220)
        draw.text((cx + 18, by + bar_h / 2), display, font=f_tot,
                  fill=INK, anchor="lm")

    if legend:
        lx, ly = x0, y1 - 36
        for item in legend:
            color = COLORS.get(item.get("color", "teal"), TEAL)
            draw.rectangle([lx, ly, lx + 30, ly + 30], fill=color)
            f_leg, _ = fit_font(draw, item["label"], "regular", 29, 460)
            draw.text((lx + 42, ly + 15), item["label"], font=f_leg,
                      fill=INK, anchor="lm")
            lx += 42 + text_w(draw, item["label"], f_leg) + 48
            if lx > x1:
                raise ValueError("legend: no cabe en una linea, acorta etiquetas")


def draw_curve(draw, spec, x0, y0, x1, y1):
    pts = spec["points"]  # [[x, y], ...] ya auditados por quien hace el spec
    if len(pts) < 2:
        raise ValueError("curve: hacen falta al menos 2 puntos")
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    pad = (ymax - ymin) * 0.12 or 1
    ymin, ymax = ymin - pad, ymax + pad
    axis_y = y1 - 46

    def px(x):
        return x0 + (x - xmin) / (xmax - xmin or 1) * (x1 - 16 - x0)

    def py(y):
        return axis_y - (y - ymin) / (ymax - ymin) * (axis_y - y0)

    coords = [(px(x), py(y)) for x, y in pts]
    draw.polygon(coords + [(x1, axis_y), (x0, axis_y)],
                 fill=(31, 122, 114, 46))
    # rejilla suave: minimo, cero si cruza, maximo
    fmt = spec.get("y_format", "{:g}")
    grid_vals = {min(ys), max(ys)} | ({0} if min(ys) < 0 < max(ys) else set())
    for val in grid_vals:
        draw.line([x0, py(val), x1, py(val)], fill=CREAM_DARK, width=2)
    draw.line(coords, fill=TEAL, width=7, joint="curve")
    # etiquetas al final, con fondo crema: la linea nunca las tapa
    for val in grid_vals:
        gy, lab, f_lab = py(val), fmt.format(val), font("regular", 27)
        draw.rectangle([x0 - 4, gy - 40, x0 + text_w(draw, lab, f_lab) + 8,
                        gy - 4], fill=CREAM)
        draw.text((x0, gy - 8), lab, font=f_lab, fill=MUTED, anchor="lb")
    # punto final en terracota con su valor: es el numero que se recuerda
    ex, ey = coords[-1]
    draw.ellipse([ex - 13, ey - 13, ex + 13, ey + 13], fill=TERRA)
    end_label = spec.get("end_label", fmt.format(ys[-1]))
    f_end, _ = fit_font(draw, end_label, "black", 48, 340)
    anchor = "rb" if ex > x1 - 200 else "lb"
    draw.text((ex, ey - 24), end_label, font=f_end, fill=TERRA, anchor=anchor)
    for label, x, anchor in ((spec.get("x_first", ""), x0, "la"),
                             (spec.get("x_last", ""), x1, "ra")):
        if label:
            f_x, _ = fit_font(draw, label, "regular", 28, 320)
            draw.text((x, axis_y + 10), label, font=f_x, fill=MUTED,
                      anchor=anchor)


def render(spec, out_path):
    for field in ("title", "headline", "source", "disclaimer"):
        if not spec.get(field):
            raise ValueError(f"spec: falta '{field}' (obligatorio: la grafica "
                             "debe explicarse sola cuando se comparte)")
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img, "RGBA")
    # damero suave arriba a la derecha, como en miniaturas/videos
    paso = 44
    for i in range(6):
        for j in range(3):
            if (i + j) % 2 == 0:
                x, y = W - MARGIN - (i + 1) * paso, 36 + j * paso
                draw.rectangle([x, y, x + paso, y + paso], fill=CREAM_DARK)

    # --- encabezado: kicker + titulo (max 2 lineas) ---
    y = 52
    if spec.get("kicker"):
        f_k, _ = fit_font(draw, spec["kicker"].upper(), "bold", 30, 900)
        draw.text((MARGIN, y), spec["kicker"].upper(), font=f_k, fill=TEAL)
        y += 48
    lines, f_title, title_size = wrap(draw, spec["title"], "bold", 60,
                                      W - 2 * MARGIN - 180, max_lines=2)
    for ln in lines:
        draw.text((MARGIN, y), ln, font=f_title, fill=INK)
        y += int(title_size * 1.18)
    y += 14
    draw.rectangle([MARGIN, y, MARGIN + 240, y + 10], fill=TERRA)
    chart_top = y + 44

    # --- pie: fuente + disclaimer + marca, siempre dentro de la imagen ---
    footer_top = H - 148
    draw.line([MARGIN, footer_top, W - MARGIN, footer_top],
              fill=CREAM_DARK, width=3)
    brand = spec.get("brand", "| Eduardo Ramos, CFA")
    f_brand, _ = fit_font(draw, brand, "bold", 30, 420)
    brand_w = text_w(draw, brand, f_brand)
    draw.text((W - MARGIN, footer_top + 58), brand, font=f_brand,
              fill=INK, anchor="rm")
    foot_text = f"Fuente: {spec['source']}  ·  {spec['disclaimer']}"
    flines, f_foot, foot_size = wrap(
        draw, foot_text, "regular", 27,
        W - 2 * MARGIN - brand_w - 48, max_lines=3, min_size=21)
    fy = footer_top + 20
    for ln in flines:
        draw.text((MARGIN, fy), ln, font=f_foot, fill=MUTED)
        fy += int(foot_size * 1.25)

    # --- numero grande a la izquierda: se lee en el movil sin abrir ---
    chart_bottom = footer_top - 28
    left_w = 430
    mid_y = (chart_top + chart_bottom) / 2
    headline = spec["headline"]
    h_lines, f_head, head_size = wrap(draw, headline, "black", 148,
                                      left_w, max_lines=2, min_size=64)
    block_h = len(h_lines) * head_size * 1.05
    hy = mid_y - block_h / 2 - 46
    for ln in h_lines:
        draw.text((MARGIN, hy), ln, font=f_head, fill=TERRA)
        hy += int(head_size * 1.05)
    if spec.get("headline_label"):
        l_lines, f_hl, hl_size = wrap(draw, spec["headline_label"],
                                       "regular", 33, left_w, max_lines=3)
        hy += 10
        for ln in l_lines:
            draw.text((MARGIN, hy), ln, font=f_hl, fill=INK)
            hy += int(hl_size * 1.25)
    if hy > chart_bottom:
        raise ValueError("headline + headline_label invaden el pie: acorta")

    # --- grafica a la derecha ---
    gx0 = MARGIN + left_w + 56
    kind = spec.get("type", "bars")
    if kind == "bars":
        draw_bars(draw, spec, gx0, chart_top + 6, W - MARGIN, chart_bottom)
    elif kind == "curve":
        draw_curve(draw, spec, gx0, chart_top + 30, W - MARGIN, chart_bottom)
    else:
        raise ValueError(f"type desconocido: {kind!r} (usa 'bars' o 'curve')")

    img.save(out_path)
    return out_path


EJEMPLO_XG = {
    "type": "bars",
    "kicker": "Final del Mundial 2022 · Argentina vs Francia",
    "title": "El xG total esconde el partido",
    "headline": "0.71",
    "headline_label": "xG de Francia sin penales. Argentina: 1.98",
    "bars": [
        {"label": "ARGENTINA · 20 tiros", "display": "2.76",
         "segments": [
             {"value": 1.98, "color": "teal", "label": "sin penal 1.98"},
             {"value": 0.78, "color": "terra", "label": "penal 0.78"}]},
        {"label": "FRANCIA · 10 tiros", "display": "2.27",
         "note": "1er tiro: min 67'",
         "segments": [
             {"value": 0.71, "color": "teal", "label": "0.71"},
             {"value": 1.57, "color": "terra", "label": "2 penales 1.57"}]},
    ],
    "legend": [{"label": "sin penales", "color": "teal"},
               {"label": "penales", "color": "terra"}],
    "source": "StatsBomb (datos abiertos). Tanda de penales excluida; "
              "Argentina ganó 4-2. Segmentos con redondeo.",
    "disclaimer": "El xG estima la calidad de los tiros, no quién mereció ganar.",
}


def main(argv):
    if len(argv) == 3 and argv[1] == "--ejemplo":
        spec, out = EJEMPLO_XG, argv[2]
    elif len(argv) == 3:
        with open(argv[1], encoding="utf-8") as fh:
            spec = json.load(fh)
        out = argv[2]
    else:
        print(__doc__)
        return 2
    render(spec, out)
    print(f"OK {out} ({W}x{H})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
