#!/usr/bin/env python3
"""Narración en español mexicano para los videos de Eduardo.

Predeterminado: TTS integrado de Muse, voz masculina es-MX
(avocado_v2:MAI_03_es_mx), la voz del video SOXL que Eduardo aprobó.
Piper (--piper) es solo respaldo local: Eduardo calificó su voz de
"pésima" el 2026-12-13 frente a la del SOXL.

Uso:
  python3 narrar.py guion.json salida/
  python3 narrar.py --texto "Hola mundo" salida/
  python3 narrar.py guion.json salida/ --piper

guion.json: {"escenas": [{"id": "hook", "texto": "..."}]}
Salida: WAV por escena, narracion.wav (pausas 0.35 s) y timing.json.
Los tiempos por palabra son reparto proporcional; para karaoke real,
alineación forzada con faster-whisper (ver skill subtitulos-cineticos).
"""
import json, os, subprocess, sys, wave
from pathlib import Path

VOZ = "avocado_v2:MAI_03_es_mx"
PAUSA = 0.35

def duracion_wav(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def a_wav(origen, destino):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(origen),
                    "-ac", "1", "-ar", "24000", str(destino)], check=True)

def sintetizar_tts(texto, destino):
    mp3 = destino.with_suffix(".mp3")
    subprocess.run(["/opt/hatch/bin/tts", "speak", "--language", "es",
                    "--voice", VOZ, "--output", str(mp3), "--text-stdin"],
                   input=texto.encode(), check=True, capture_output=True)
    a_wav(mp3, destino)
    mp3.unlink()

def sintetizar_piper(texto, modelo, destino):
    crudo = destino.with_name(destino.stem + "-piper.wav")
    subprocess.run(["piper", "-m", str(modelo), "-f", str(crudo)],
                   input=texto.encode(), check=True, capture_output=True)
    a_wav(crudo, destino)
    crudo.unlink()

def main():
    args = [a for a in sys.argv[1:] if a != "--piper"]
    usar_piper = "--piper" in sys.argv
    if len(args) >= 2 and args[0] == "--texto":
        escenas = [{"id": "escena-1", "texto": args[1]}]
        salida = Path(args[2] if len(args) > 2 else "salida-voz")
        guion = {}
    else:
        guion = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        escenas = guion["escenas"]
        salida = Path(args[1] if len(args) > 1 else "salida-voz")
    modelo = guion.get("voz") or os.environ.get(
        "PIPER_VOICE", str(Path.home() / "piper-voices/es_MX-ald-medium.onnx"))
    if usar_piper and not Path(modelo).exists():
        sys.exit(f"No existe el modelo Piper: {modelo}")
    salida.mkdir(parents=True, exist_ok=True)
    timing, t = [], 0.0
    for i, e in enumerate(escenas):
        wav = salida / f"{e['id']}.wav"
        if usar_piper:
            sintetizar_piper(e["texto"], modelo, wav)
        else:
            sintetizar_tts(e["texto"], wav)
        d = duracion_wav(wav)
        palabras = e["texto"].split()
        total = sum(len(p) + 1 for p in palabras) or 1
        wt, acc = [], 0
        for p in palabras:
            ini = t + d * acc / total; acc += len(p) + 1
            wt.append({"text": p, "start": round(ini, 3),
                       "end": round(t + d * acc / total, 3)})
        timing.append({"id": e["id"], "text": e["texto"], "file": wav.name,
                       "start": round(t, 3), "duration": round(d, 3), "words": wt})
        t += d + (PAUSA if i < len(escenas) - 1 else 0)
    # concatenar con pausas
    partes, filtros = [], []
    for i, x in enumerate(timing):
        partes += ["-i", str(salida / x["file"])]
        filtros.append(f"[{i}:a]aresample=24000[a{i}]")
    cadena = "".join(f"[a{i}]" for i in range(len(timing)))
    if len(timing) > 1:
        filtros.append(f"{cadena}concat=n={len(timing)}:v=0:a=1[cat]")
        # pausas: silencio entre escenas vía adelay no aplica a concat simple;
        # se insertan con acrossfade de 0 no; usar concat con silencios:
        silencio = salida / "silencio.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                        "-i", "anullsrc=r=24000:cl=mono", "-t", str(PAUSA),
                        str(silencio)], check=True)
        lista = salida / "concat.txt"
        lineas = []
        for i, x in enumerate(timing):
            lineas.append(f"file '{x['file']}'")
            if i < len(timing) - 1:
                lineas.append("file 'silencio.wav'")
        lista.write_text("\n".join(lineas) + "\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                        "-i", str(lista), "-c", "copy",
                        str(salida / "narracion.wav")], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i",
                        str(salida / timing[0]["file"]), "-c", "copy",
                        str(salida / "narracion.wav")], check=True)
    (salida / "timing.json").write_text(json.dumps(
        {"engine": "piper" if usar_piper else "tts-integrado",
         "voice": str(modelo) if usar_piper else VOZ,
         "total_duration": round(t, 3), "scenes": timing},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK {salida}/narracion.wav  {t:.2f}s  escenas={len(timing)}  "
          f"motor={'piper' if usar_piper else 'tts-integrado'}")

if __name__ == "__main__":
    main()
