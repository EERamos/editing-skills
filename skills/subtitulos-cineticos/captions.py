#!/usr/bin/env python3
"""Captions cinéticos estilo Eduardo: timing.json -> .ass (karaoke por palabra) + .srt.

Uso: python3 captions.py timing.json salida/ [--burn video.mp4]
El ASS es para video vertical 1080x1920: texto grande abajo, palabra activa en
terracota, resto en tinta sobre crema semitransparente vía borde grueso.
"""
import json, subprocess, sys
from pathlib import Path

def ts_ass(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

def ts_srt(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"

def main():
    timing = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    salida = Path(sys.argv[2] if len(sys.argv) > 2 else "salida-captions")
    salida.mkdir(parents=True, exist_ok=True)
    escenas = timing["scenes"]
    # ASS con karaoke: \k en centésimas por palabra
    lineas = []
    for e in escenas:
        partes = []
        for w in e["words"]:
            cs = max(1, round((w["end"] - w["start"]) * 100))
            partes.append(f"{{\\k{cs}}}{w['text']}")
        lineas.append(f"Dialogue: 0,{ts_ass(e['start'])},"
                      f"{ts_ass(e['start'] + e['duration'])},Cinetico,,0,0,0,,"
                      + " ".join(partes))
    ass = """[Script Info]
Title: Captions cinéticos Eduardo Ramos
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cinetico,DejaVu Sans,64,&H002F5FB4,&H00201A14,&H00E8DFD2,&H00000000,-1,0,0,0,100,100,0,0,1,10,0,2,70,70,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lineas) + "\n"
    (salida/"captions.ass").write_text(ass, encoding="utf-8")
    srt = []
    for i, e in enumerate(escenas, 1):
        srt.append(f"{i}\n{ts_srt(e['start'])} --> "
                   f"{ts_srt(e['start'] + e['duration'])}\n{e['text']}\n")
    (salida/"captions.srt").write_text("\n".join(srt), encoding="utf-8")
    print(f"OK {salida}/captions.ass + captions.srt  escenas={len(escenas)}")
    if "--burn" in sys.argv:
        video = sys.argv[sys.argv.index("--burn") + 1]
        out = salida / (Path(video).stem + "-captions.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video,
                        "-vf", f"ass={salida/'captions.ass'}",
                        "-c:a", "copy", str(out)], check=True)
        print(f"OK {out}")

if __name__ == "__main__":
    main()
