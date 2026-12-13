#!/usr/bin/env python3
"""Miniatura/portada estilo Eduardo: título + número grande -> PNG vertical y horizontal.

Uso: python3 miniatura.py spec.json salida/
spec: {"titulo": "...", "numero": "63.12×", "subtitulo": "...", "marca": "| Eduardo Ramos, CFA"}
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

CREAM, INK, TERRA, TEAL = (247, 240, 228), (32, 26, 20), (180, 95, 47), (31, 122, 114)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def font(p, s): return ImageFont.truetype(p, s)

def wrap(d, texto, f, ancho):
    lineas, cur = [], ""
    for palabra in texto.split():
        prueba = f"{cur} {palabra}".strip()
        if d.textlength(prueba, font=f) <= ancho: cur = prueba
        else: lineas.append(cur); cur = palabra
    if cur: lineas.append(cur)
    return lineas

def lienzo(W, H, spec, escala):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # ajedrez terracota tenue en los bordes
    paso = int(90 * escala)
    for x in range(0, W, paso):
        for y in (0, H - paso):
            if (x // paso + y // paso) % 2 == 0:
                d.rectangle([x, y, x + paso, y + paso], fill=(238, 222, 200))
    d.text((W - 60 * escala, 70 * escala), spec.get("marca", "| Eduardo Ramos, CFA"),
           font=font(FR, int(36 * escala)), fill=INK, anchor="ra")
    y = int(H * 0.16)
    for linea in wrap(d, spec["titulo"], font(FS, int(96 * escala)), W - 200 * escala):
        d.text((100 * escala, y), linea, font=font(FS, int(96 * escala)), fill=INK)
        y += int(112 * escala)
    if spec.get("numero"):
        d.text((96 * escala, y + 40 * escala), spec["numero"],
               font=font(FB, int(240 * escala)), fill=TERRA)
        y += int(330 * escala)
    if spec.get("subtitulo"):
        for linea in wrap(d, spec["subtitulo"], font(FR, int(48 * escala)), W - 200 * escala):
            d.text((100 * escala, y), linea, font=font(FR, int(48 * escala)), fill=TEAL)
            y += int(60 * escala)
    d.rectangle([100 * escala, H - 130 * escala, 340 * escala, H - 118 * escala], fill=TERRA)
    return img

def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    salida = Path(sys.argv[2] if len(sys.argv) > 2 else "salida-miniatura")
    salida.mkdir(parents=True, exist_ok=True)
    lienzo(1080, 1920, spec, 1.0).save(salida/"portada-vertical.png")
    lienzo(1280, 720, spec, 0.62).save(salida/"miniatura-horizontal.png")
    print(f"OK {salida}/portada-vertical.png + miniatura-horizontal.png")

if __name__ == "__main__":
    main()
