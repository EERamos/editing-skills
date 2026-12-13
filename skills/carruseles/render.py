#!/usr/bin/env python3
"""Carruseles de Instagram 1080x1350 para Eduardo Ramos, CFA.

PIL + stdlib, sin red. Lee un JSON y escribe slide-01.png, slide-02.png, ...
Uso: python3 render.py spec.json carpeta_salida/
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
MARGIN = 84
CONTENT_W = W - 2 * MARGIN
FOOTER_Y = 1218          # nada de contenido baja de aquí
CONTENT_BOTTOM = 1180

CREAM = (247, 239, 227)
PAPER = (255, 250, 241)
INK = (35, 32, 28)
MUTED = (96, 86, 76)
TERRA = (176, 72, 40)    # terracota
TERRA_DARK = (148, 56, 30)
TEAL = (15, 94, 90)
TEAL_DARK = (11, 74, 71)
CREAM_ON_DARK = (255, 246, 232)

FONT_CANDIDATES = {
    "serif_bold": ["/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"],
    "sans": ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "sans_bold": ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
}


def font(kind, size):
    for path in FONT_CANDIDATES[kind]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Parte en líneas sin cortar palabras. Falla si una palabra no cabe."""
    lines, cur = [], ""
    for word in str(s).split():
        if text_w(draw, word, f) > max_w:
            raise ValueError(f"Palabra demasiado ancha para la caja: {word!r}")
        trial = f"{cur} {word}".strip()
        if text_w(draw, trial, f) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, s, kind, start, min_size, max_w, max_lines, line_ratio=1.12):
    """Baja el tamaño hasta que el texto quepa. Nunca recorta ni desborda."""
    size = start
    while size >= min_size:
        f = font(kind, size)
        try:
            lines = wrap(draw, s, f, max_w)
        except ValueError:
            size -= 4
            continue
        if len(lines) <= max_lines:
            return f, lines, int(size * line_ratio)
        size -= 4
    raise ValueError(
        f"Texto no cabe ni a {min_size}px en {max_lines} líneas: {str(s)[:80]!r}. "
        "Acorta el copy, no fuerces el diseño.")


def draw_lines(draw, x, y, lines, f, fill, line_h):
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        y += line_h
    return y


def checker_strip(draw, y, h=18, cell=36):
    """Franja de cuadros terracota/crema: firma visual de Eduardo."""
    for i, x in enumerate(range(0, W, cell)):
        draw.rectangle([x, y, x + cell, y + h],
                       fill=TERRA if i % 2 == 0 else CREAM)


def header(draw, kicker, dark=False):
    color = CREAM_ON_DARK if dark else TEAL
    f = font("sans_bold", 30)
    kicker = str(kicker).upper()
    if text_w(draw, kicker, f) > CONTENT_W:
        f, lines, _ = fit(draw, kicker, "sans_bold", 30, 20, CONTENT_W, 1)
        kicker = lines[0]
    draw.text((MARGIN, 86), kicker, font=f, fill=color)
    draw.rectangle([MARGIN, 140, MARGIN + 96, 148],
                   fill=CREAM_ON_DARK if dark else TERRA)
    return 196


def footer(draw, idx, total, brand, fuente_corta, dark=False):
    main = CREAM_ON_DARK if dark else INK
    muted = (232, 216, 196) if dark else MUTED
    draw.line([MARGIN, FOOTER_Y, W - MARGIN, FOOTER_Y],
              fill=(232, 216, 196) if dark else (214, 200, 180), width=2)
    f_brand = font("sans_bold", 27)
    draw.text((MARGIN, FOOTER_Y + 26), brand, font=f_brand, fill=main)
    # fuente corta, centrada solo si no choca con marca ni página
    if fuente_corta:
        f_src = font("sans", 24)
        sw = text_w(draw, fuente_corta, f_src)
        brand_w = text_w(draw, brand, f_brand)
        x = (W - sw) / 2
        if x > MARGIN + brand_w + 24 and x + sw < W - MARGIN - 90:
            draw.text((x, FOOTER_Y + 28), fuente_corta, font=f_src, fill=muted)
    f_page = font("sans_bold", 27)
    page = f"{idx}/{total}"
    draw.text((W - MARGIN - text_w(draw, page, f_page), FOOTER_Y + 26),
              page, font=f_page, fill=main)
    # puntos de progreso + flecha de swipe (no en la última)
    dot_y = FOOTER_Y - 34
    total_w = total * 18 - 8
    x0 = (W - total_w) / 2
    for i in range(total):
        fill = (CREAM_ON_DARK if dark else TERRA) if i == idx - 1 else \
               ((200, 180, 158) if dark else (216, 202, 184))
        draw.ellipse([x0 + i * 18, dot_y, x0 + i * 18 + 10, dot_y + 10], fill=fill)
    if idx < total:
        f_arrow = font("sans_bold", 30)
        draw.text((W - MARGIN - text_w(draw, "›", f_arrow), dot_y - 14),
                  "›", font=f_arrow, fill=CREAM_ON_DARK if dark else TERRA)


def base_slide(bg):
    img = Image.new("RGB", (W, H), bg)
    return img, ImageDraw.Draw(img)


def slide_cover(draw, s):
    checker_strip(draw, 0)
    y = header(draw, s.get("kicker", ""), dark=True)
    f, lines, lh = fit(draw, s["titulo"], "serif_bold", 104, 54, CONTENT_W, 5, 1.08)
    y = draw_lines(draw, MARGIN, y + 150, lines, f, CREAM_ON_DARK, lh)
    if s.get("numero"):
        f_num, num_lines, lh_num = fit(draw, s["numero"], "serif_bold", 190, 80,
                                       CONTENT_W, 1, 1.0)
        y += 36
        y = draw_lines(draw, MARGIN, y, num_lines, f_num, (255, 214, 170), lh_num)
    if s.get("subtitulo"):
        f_sub, lines, lh = fit(draw, s["subtitulo"], "sans", 46, 30, CONTENT_W, 4, 1.25)
        y = draw_lines(draw, MARGIN, y + 64, lines, f_sub, CREAM_ON_DARK, lh)
    if y > 980:
        raise ValueError("Portada: el contenido invade la zona del pill. Acorta el copy.")
    f_pill = font("sans_bold", 34)
    label = "Desliza  ›"
    pw = text_w(draw, label, f_pill) + 64
    draw.rounded_rectangle([MARGIN, 1036, MARGIN + pw, 1116], radius=40,
                           outline=CREAM_ON_DARK, width=3)
    draw.text((MARGIN + 32, 1058), label, font=f_pill, fill=CREAM_ON_DARK)
    checker_strip(draw, H - 18)


def slide_dato(draw, s):
    y = header(draw, s.get("kicker", ""))
    accent = TEAL if s.get("acento") == "teal" else TERRA
    f, lines, lh = fit(draw, s["titulo"], "serif_bold", 68, 40, CONTENT_W, 3, 1.12)
    y = draw_lines(draw, MARGIN, y + 84, lines, f, INK, lh)
    num_start = 216 if s.get("barras") else 252
    f_num, num_lines, lh_num = fit(draw, s["numero"], "serif_bold", num_start, 84,
                                   CONTENT_W, 1, 1.0)
    y = draw_lines(draw, MARGIN, y + 52, num_lines, f_num, accent, lh_num)
    if s.get("contexto"):
        f_ctx, lines, lh = fit(draw, s["contexto"], "sans", 44, 30, CONTENT_W, 5, 1.32)
        y = draw_lines(draw, MARGIN, y + 48, lines, f_ctx, INK, lh)
    if s.get("barras"):
        y = draw_bars(draw, y + 56, s["barras"])
    if s.get("nota"):
        f_nota, lines, lh = fit(draw, s["nota"], "sans", 36, 26,
                                CONTENT_W - 56, 3, 1.25)
        box_h = lh * len(lines) + 56
        y = max(y + 48, 1120 - box_h)  # nota anclada a una línea base común
        if y + box_h > CONTENT_BOTTOM:
            raise ValueError("Slide de dato: la nota invade el footer. Acorta el copy.")
        draw.rounded_rectangle([MARGIN, y, W - MARGIN, y + box_h], radius=18,
                               fill=PAPER, outline=(222, 208, 188), width=2)
        draw.rectangle([MARGIN, y + 18, MARGIN + 8, y + box_h - 18], fill=accent)
        draw_lines(draw, MARGIN + 34, y + 28, lines, f_nota, MUTED, lh)
        y += box_h
    if y > CONTENT_BOTTOM:
        raise ValueError("Slide de dato: el contenido invade el footer. Acorta el copy.")


def draw_bars(draw, y, barras):
    """Barras horizontales lineales. valor numérico, etiqueta y texto a mostrar."""
    if not (1 <= len(barras) <= 4):
        raise ValueError("barras: entre 1 y 4 filas.")
    vmax = max(float(b["valor"]) for b in barras)
    if vmax <= 0:
        raise ValueError("barras: los valores deben ser positivos.")
    label_w, value_w = 300, 170
    bar_max = CONTENT_W - label_w - value_w - 32
    f_label, f_val = font("sans_bold", 32), font("sans_bold", 34)
    for b in barras:
        etiqueta, texto = str(b["etiqueta"]), str(b["texto"])
        if text_w(draw, etiqueta, f_label) > label_w:
            raise ValueError(f"Etiqueta de barra demasiado larga: {etiqueta!r}")
        if text_w(draw, texto, f_val) > value_w:
            raise ValueError(f"Valor de barra demasiado largo: {texto!r}")
        draw.text((MARGIN, y + 4), etiqueta, font=f_label, fill=INK)
        bar_w = max(14, bar_max * float(b["valor"]) / vmax)
        color = TEAL if b.get("acento") == "teal" else TERRA
        draw.rounded_rectangle([MARGIN + label_w, y, MARGIN + label_w + bar_w, y + 52],
                               radius=10, fill=color)
        draw.text((MARGIN + label_w + bar_w + 18, y + 3), texto,
                  font=f_val, fill=INK)
        y += 88
    if y > CONTENT_BOTTOM:
        raise ValueError("Las barras invaden el footer.")
    return y


def slide_cta(draw, s, spec):
    checker_strip(draw, 0)
    y = header(draw, s.get("kicker", "Para cerrar"), dark=True)
    f, lines, lh = fit(draw, s["titulo"], "serif_bold", 84, 48, CONTENT_W, 4, 1.1)
    y = draw_lines(draw, MARGIN, y + 90, lines, f, CREAM_ON_DARK, lh)
    if s.get("texto"):
        f_t, lines, lh = fit(draw, s["texto"], "sans", 41, 30, CONTENT_W, 5, 1.28)
        y = draw_lines(draw, MARGIN, y + 36, lines, f_t, CREAM_ON_DARK, lh)
    if s.get("accion"):
        f_a, lines, lh = fit(draw, s["accion"], "sans_bold", 40, 30,
                              CONTENT_W - 64, 2, 1.2)
        box_h = lh * len(lines) + 48
        y += 44
        draw.rounded_rectangle([MARGIN, y, W - MARGIN, y + box_h], radius=20,
                               fill=CREAM_ON_DARK)
        draw_lines(draw, MARGIN + 32, y + 24, lines, f_a, TEAL_DARK, lh)
        y += box_h
    # Fuente y disclaimer siempre visibles en el cierre.
    fuente = s.get("fuente") or spec.get("fuente", "")
    disclaimer = s.get("disclaimer") or spec.get("disclaimer", "")
    bloque = "  ".join(p for p in [fuente, disclaimer] if p)
    if bloque:
        f_b, lines, lh = fit(draw, bloque, "sans", 29, 22, CONTENT_W, 5, 1.3)
        y = max(y + 48, 1120 - lh * len(lines))
        if y + lh * len(lines) > CONTENT_BOTTOM:
            raise ValueError("Cierre: fuente/disclaimer invaden el footer. Acorta el copy.")
        draw_lines(draw, MARGIN, y, lines, f_b, (232, 216, 196), lh)
    checker_strip(draw, H - 18)


def validate(spec):
    slides = spec.get("slides")
    if not isinstance(slides, list) or not (2 <= len(slides) <= 10):
        raise ValueError("spec.slides: lista de 2 a 10 slides (Instagram admite 10).")
    if slides[0].get("tipo") != "cover":
        raise ValueError("La primera slide debe ser tipo 'cover'.")
    if slides[-1].get("tipo") != "cta":
        raise ValueError("La última slide debe ser tipo 'cta' (cierre con fuente).")
    if not spec.get("fuente") or not spec.get("disclaimer"):
        raise ValueError("Faltan 'fuente' o 'disclaimer' en la raíz del spec. "
                         "Sin fuente no hay carrusel.")
    for i, s in enumerate(slides, 1):
        tipo = s.get("tipo")
        if tipo not in ("cover", "dato", "cta"):
            raise ValueError(f"Slide {i}: tipo desconocido {tipo!r}.")
        if not s.get("titulo"):
            raise ValueError(f"Slide {i}: falta 'titulo'.")
        if tipo == "dato" and not s.get("numero"):
            raise ValueError(f"Slide {i}: una slide 'dato' lleva un 'numero' grande.")


def render(spec, outdir):
    validate(spec)
    os.makedirs(outdir, exist_ok=True)
    brand = spec.get("brand", "| Eduardo Ramos, CFA")
    fuente_corta = spec.get("fuente_corta", "")
    slides = spec["slides"]
    paths = []
    for i, s in enumerate(slides, 1):
        tipo = s["tipo"]
        bg = TERRA_DARK if tipo == "cover" else TEAL_DARK if tipo == "cta" else CREAM
        img, draw = base_slide(bg)
        if tipo == "cover":
            slide_cover(draw, s)
        elif tipo == "dato":
            slide_dato(draw, s)
        else:
            slide_cta(draw, s, spec)
        footer(draw, i, len(slides), brand, fuente_corta, dark=(tipo != "dato"))
        path = os.path.join(outdir, f"slide-{i:02d}.png")
        img.save(path, "PNG")
        assert img.size == (W, H)
        paths.append(path)
        print(f"{path}  {W}x{H}  {tipo}")
    return paths


def main(argv):
    if len(argv) != 3:
        print(__doc__.strip())
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    render(spec, argv[2])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
