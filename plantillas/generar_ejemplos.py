#!/usr/bin/env python3
"""Ejemplos del creator kit (plantillas/) con PIL, sin APIs de pago.

Datos reales auditados (finance-analytics, corte 2026-12-11, yfinance):
estrategia 3 senales sobre SOXL 63.12x (CAGR 28.26%, Sharpe 0.71,
max drawdown -80.5%) vs SOXL buy & hold 42.64x (max DD -90.5%) vs SPY 7.90x.
No se inventa ninguna serie temporal: las barras son los multiplos finales.

Uso:  python3 generar_ejemplos.py
Salida: PNGs junto a cada spec (carrusel/, grafica-x/, miniatura/).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent

# Identidad (misma paleta que skills/animation-graph y skills/miniaturas)
CREAM = (250, 243, 231)   # #FAF3E7
INK = (43, 36, 30)        # #2B241E
TERRA = (180, 95, 47)     # #B45F2F
TEAL = (31, 122, 114)     # #1F7A72
GOLD = (201, 152, 46)     # #C9982E
MUTED = (110, 96, 82)     # #6E6052
LINE = (222, 208, 188)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

BRAND = "Eduardo Ramos, CFA"
SOURCE = "Fuente: yfinance · Corte: 11 dic 2026 · Backtest auditado (finance-analytics)"
DISCLAIMER = "No es recomendación de inversión. Rentabilidad pasada no garantiza resultados futuros."


def font(path, size):
    return ImageFont.truetype(path, int(size))


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=f) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, f, fill, maxw, leading):
    for line in wrap(d, text, f, maxw):
        d.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def checker(d, w, y0, rows=2, cell=36):
    """Franja ajedrez terracota tenue (borde de identidad, fuera de la zona segura)."""
    light = (232, 205, 182)
    for r in range(rows):
        for i, x in enumerate(range(0, w, cell)):
            if (i + r) % 2 == 0:
                d.rectangle([x, y0 + r * cell, x + cell, y0 + (r + 1) * cell], fill=light)


def kicker(d, x, y, text, scale=1.0):
    f = font(FB, 30 * scale)
    tw = d.textlength(text, font=f)
    pad_x, h = 22 * scale, 52 * scale
    d.rounded_rectangle([x, y, x + tw + 2 * pad_x, y + h], radius=h / 2, fill=TERRA)
    d.text((x + pad_x, y + h / 2), text, font=f, fill=CREAM, anchor="lm")
    return y + h


def brand(d, w, y, scale=1.0, margin=84):
    d.text((w - margin * scale, y), BRAND, font=font(FR, 32 * scale),
           fill=MUTED, anchor="ra")


def footer(d, x, y, maxw, scale=1.0):
    d.line([x, y, x + maxw, y], fill=LINE, width=max(2, int(3 * scale)))
    y += 22 * scale
    y = text_block(d, x, y, SOURCE, font(FR, 28 * scale), MUTED, maxw, 38 * scale)
    y = text_block(d, x, y, DISCLAIMER, font(FR, 28 * scale), (140, 60, 40), maxw, 38 * scale)
    return y


def bars(d, x, y, maxw, data, scale=1.0):
    """Barras horizontales en escala lineal con el multiplo final de cada serie."""
    top = max(v for _, v, _ in data)
    label_f, val_f = font(FR, 36 * scale), font(FB, 52 * scale)
    for name, value, color in data:
        d.text((x, y), name, font=label_f, fill=INK)
        y += 48 * scale
        bw = maxw * value / top
        d.rounded_rectangle([x, y, x + bw, y + 64 * scale], radius=14 * scale, fill=color)
        d.text((x + bw + 18 * scale, y + 32 * scale), f"{value:.2f}x",
               font=val_f, fill=color, anchor="lm")
        y += 92 * scale
    return y


SOXL_BARS = [
    ("Estrategia 3 señales (entra y sale)", 63.12, TERRA),
    ("SOXL comprar y aguantar", 42.64, TEAL),
    ("SPY (S&P 500)", 7.90, GOLD),
]


# ---------------------------------------------------------------- carrusel
def carrusel():
    W, H, M = 1080, 1350, 84          # margen lateral = zona segura
    CW = W - 2 * M
    out = BASE / "carrusel"

    def slide(n, total=4):
        img = Image.new("RGB", (W, H), CREAM)
        d = ImageDraw.Draw(img)
        checker(d, W, 0)
        checker(d, W, H - 72)
        brand(d, W, 108, margin=M)
        d.text((M, 108), f"{n}/{total}", font=font(FB, 32), fill=TERRA)
        return img, d

    # 1 · Portada: una pregunta + un número
    img, d = slide(1)
    y = kicker(d, M, 190, "FINANZAS · BACKTEST HONESTO")
    y = text_block(d, M, y + 44, "¿Y si hubieras vendido SOXL a tiempo?",
                   font(FS, 84), INK, CW, 100)
    d.text((M, y + 36), "63.12x", font=font(FB, 210), fill=TERRA)
    y = text_block(d, M, y + 290,
                   "Eso multiplicó una estrategia de 3 señales. "
                   "Comprar y aguantar dio 42.64x.",
                   font(FR, 44), INK, CW, 60)
    d.text((M, H - 210), "Desliza →", font=font(FB, 40), fill=TEAL)
    img.save(out / "ejemplo-01-portada.png")

    # 2 · La comparación (barras = múltiplos finales, escala lineal)
    img, d = slide(2)
    y = kicker(d, M, 190, "LA COMPARACIÓN")
    y = text_block(d, M, y + 36, "Cada $1 se convirtió en…",
                   font(FS, 64), INK, CW, 80)
    y = bars(d, M, y + 40, CW - 230, SOXL_BARS)
    y = text_block(d, M, y + 16,
                   "Escala lineal: la barra del SPY se ve chica porque, "
                   "al lado de SOXL, lo es.",
                   font(FR, 34), MUTED, CW, 46)
    footer(d, M, H - 262, CW)
    img.save(out / "ejemplo-02-comparacion.png")

    # 3 · El costo: el número feo también va en pantalla
    img, d = slide(3)
    y = kicker(d, M, 190, "EL COSTO")
    y = text_block(d, M, y + 40, "Ganar más no fue gratis",
                   font(FS, 64), INK, CW, 80)
    stats = [
        ("-80.5%", "caída máxima de la estrategia", TERRA),
        ("-90.5%", "caída máxima de comprar y aguantar", TEAL),
        ("28.26%", "crecimiento anual compuesto (CAGR)", INK),
    ]
    y += 36
    for value, label, color in stats:
        d.text((M, y), value, font=font(FB, 88), fill=color)
        y = text_block(d, M, y + 106, label, font(FR, 38), MUTED, CW, 48)
        y += 22
    footer(d, M, H - 262, CW)
    img.save(out / "ejemplo-03-el-costo.png")

    # 4 · Cierre: lectura honesta + fuente + disclaimer
    img, d = slide(4)
    y = kicker(d, M, 190, "LA LECTURA HONESTA")
    y = text_block(d, M, y + 44,
                   "Salir a tiempo ayudó. Pero el retorno por unidad de "
                   "riesgo (Sharpe 0.71) no mejoró.",
                   font(FS, 56), INK, CW, 72)
    y = text_block(d, M, y + 36,
                   "En simple: la estrategia ganó más y cayó un poco menos, "
                   "pero siguió siendo una montaña rusa. Eso es lo que "
                   "muestra el backtest, sin maquillaje.",
                   font(FR, 40), INK, CW, 56)
    d.text((M, y + 40), BRAND, font=font(FB, 40), fill=TERRA)
    footer(d, M, H - 262, CW)
    img.save(out / "ejemplo-04-cierre.png")


# ---------------------------------------------------------------- grafica-x
def grafica_x():
    W, H, M = 1600, 900, 72
    CW = W - 2 * M
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    checker(d, W, 0, rows=1, cell=36)
    brand(d, W, 64, margin=M)
    y = kicker(d, M, 64, "BACKTEST · SOXL")
    y = text_block(d, M, y + 30, "Vender a tiempo: 63.12x vs 42.64x de aguantar",
                   font(FS, 54), INK, CW, 68)
    # Barras a la izquierda, cifras clave a la derecha
    bars(d, M, y + 36, 760, SOXL_BARS, scale=0.85)
    x2 = M + 1080
    d.line([x2 - 44, y + 44, x2 - 44, y + 400], fill=LINE, width=3)
    stats = [("-80.5%", "caída máxima\n(estrategia)", TERRA),
             ("0.71", "Sharpe: no mejoró\ncon el timing", TEAL),
             ("28.26%", "CAGR de la\nestrategia", INK)]
    sy = y + 32
    for value, label, color in stats:
        d.text((x2, sy), value, font=font(FB, 52), fill=color)
        sy = text_block(d, x2, sy + 64, label.replace("\n", " "),
                        font(FR, 28), MUTED, W - M - x2, 36)
        sy += 18
    footer(d, M, H - 148, CW, scale=0.92)
    img.save(BASE / "grafica-x" / "ejemplo-grafica-x-soxl.png")


# ---------------------------------------------------------------- miniatura
def miniatura_vertical():
    W, H, M = 1080, 1920, 84
    CW = W - 2 * M
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    checker(d, W, 0)
    checker(d, W, H - 72)
    # Zona segura vertical: nada clave arriba de 220 ni abajo de H-340 (UI de la app)
    brand(d, W, 240, margin=M)
    y = kicker(d, M, 330, "SOXL · BACKTEST")
    y = text_block(d, M, y + 48, "¿Vender a tiempo o aguantar?",
                   font(FS, 96), INK, CW, 114)
    d.text((M, y + 70), "63.12x", font=font(FB, 218), fill=TERRA)
    y = text_block(d, M, y + 350,
                   "vs 42.64x comprando y aguantando. Y una caída de -80.5% en el camino.",
                   font(FR, 48), TEAL, CW, 66)
    footer(d, M, H - 460, CW)
    img.save(BASE / "miniatura" / "ejemplo-miniatura-vertical.png")


def miniatura_horizontal():
    W, H, M = 1280, 720, 64
    CW = W - 2 * M
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    checker(d, W, 0, rows=1, cell=32)
    brand(d, W, 56, scale=0.9, margin=M)
    y = kicker(d, M, 56, "SOXL · BACKTEST", scale=0.9)
    y = text_block(d, M, y + 34, "¿Vender a tiempo o aguantar?",
                   font(FS, 76), INK, CW, 92)
    d.text((M, y + 20), "63.12x", font=font(FB, 158), fill=TERRA)
    d.text((M + 690, y + 62), "vs 42.64x\naguantando",
           font=font(FB, 48), fill=TEAL)
    # Esquina inferior derecha libre: ahí va la duración del video
    footer(d, M, H - 142, CW - 220, scale=0.82)
    img.save(BASE / "miniatura" / "ejemplo-miniatura-horizontal.png")


if __name__ == "__main__":
    carrusel()
    grafica_x()
    miniatura_vertical()
    miniatura_horizontal()
    for p in sorted(BASE.rglob("*.png")):
        with Image.open(p) as im:
            print(f"{p.relative_to(BASE)}  {im.size[0]}x{im.size[1]}")
