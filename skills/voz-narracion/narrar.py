#!/usr/bin/env python3
"""Narración en español con Piper (local, gratis). Texto/escenas -> WAV + timing.json.

Uso:
  python3 narrar.py guion.json salida/
  python3 narrar.py --texto "Hola mundo" salida/

guion.json: {"voz": "ruta/al/modelo.onnx", "escenas": [{"id": "hook", "texto": "..."}]}
Sin "voz" busca $PIPER_VOICE o ~/piper-voices/es_MX-ald-medium.onnx.
Requiere el binario `piper` en PATH (pip install piper-tts). Sin red al sintetizar:
el modelo se descarga una sola vez, aparte.
"""
import json, os, subprocess, sys, wave
from pathlib import Path

def duracion_wav(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()

def sintetizar(texto, modelo, destino):
    subprocess.run(["piper", "-m", str(modelo), "-f", str(destino)],
                   input=texto.encode(), check=True, capture_output=True)

def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--texto":
        escenas = [{"id": "escena-1", "texto": sys.argv[2]}]
        salida = Path(sys.argv[3] if len(sys.argv) > 3 else "salida-voz")
        modelo = os.environ.get("PIPER_VOICE", str(Path.home()/"piper-voices/es_MX-ald-medium.onnx"))
    else:
        guion = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        escenas = guion["escenas"]
        salida = Path(sys.argv[2] if len(sys.argv) > 2 else "salida-voz")
        modelo = guion.get("voz") or os.environ.get(
            "PIPER_VOICE", str(Path.home()/"piper-voices/es_MX-ald-medium.onnx"))
    if not Path(modelo).exists():
        sys.exit(f"No existe el modelo de voz: {modelo}\n"
                 "Descarga es_MX-ald-medium.onnx (+ .json) de huggingface.co/rhasspy/piper-voices")
    salida.mkdir(parents=True, exist_ok=True)
    timing, t = [], 0.0
    for e in escenas:
        wav = salida / f"{e['id']}.wav"
        sintetizar(e["texto"], modelo, wav)
        d = duracion_wav(wav)
        palabras = e["texto"].split()
        total = sum(len(p) + 1 for p in palabras) or 1
        wt, acc = [], 0
        for p in palabras:  # reparto proporcional al largo: estimado, no alineación real
            ini = t + d * acc / total; acc += len(p) + 1
            wt.append({"text": p, "start": round(ini, 3),
                       "end": round(t + d * acc / total, 3)})
        timing.append({"id": e["id"], "text": e["texto"], "file": wav.name,
                       "start": round(t, 3), "duration": round(d, 3), "words": wt})
        t += d
    # concatenar con ffmpeg
    lista = salida / "concat.txt"
    lista.write_text("".join(f"file '{x['file']}'\n" for x in timing))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lista), "-c", "copy", str(salida/"narracion.wav")], check=True)
    (salida/"timing.json").write_text(json.dumps(
        {"engine": "piper", "voice": str(modelo), "total_duration": round(t, 3),
         "scenes": timing}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK {salida}/narracion.wav  {t:.2f}s  escenas={len(timing)}")

if __name__ == "__main__":
    main()
