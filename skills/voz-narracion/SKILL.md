---
name: voz-narracion
description: Narración en español mexicano para reels, local y gratis con Piper. Texto o guion por escenas -> WAV por escena, narración completa y timing.json con tiempos por palabra para sincronizar subtítulos. Sin APIs de pago ni llaves.
---

# voz-narracion

La voz de los videos de Eduardo. Corre en la máquina, sin mandar el texto a
ningún servidor.

## Motor elegido y por qué

Se evaluaron tres opciones gratuitas:

| Motor | Costo | Red | Licencia | Veredicto |
|---|---|---|---|---|
| **Piper** (es_MX-ald-medium) | Gratis | Local, sin red al sintetizar | Motor GPL-3.0; voz: dataset Unlicense, base CC0 | **Elegido.** Funciona aquí, voz mexicana, licencia limpia |
| Kokoro-82M | Gratis | Local | Apache-2.0 código y pesos | Bueno, pero voces en español de calidad C/D y descarga más pesada |
| edge-tts | Gratis | Manda el texto a Microsoft | Cliente LGPL-3.0, servicio no oficial | Descartado: endpoint no oficial, y desde esta red ni siquiera conecta (SSL) |

La voz no es la de Eduardo. Si un día graba la suya, este timing sirve igual.

## Instalación (una vez)

```sh
pip install piper-tts
mkdir -p ~/piper-voices && cd ~/piper-voices
# de huggingface.co/rhasspy/piper-voices, carpeta es/es_MX/ald/medium:
#   es_MX-ald-medium.onnx  y  es_MX-ald-medium.onnx.json
```

## Uso

```sh
python3 narrar.py guion.json salida/
python3 narrar.py --texto "Una frase suelta." salida/
```

`guion.json`: `{"escenas": [{"id": "hook", "texto": "..."}, ...]}`.
Salida: un WAV por escena, `narracion.wav` completo y `timing.json`.

## Límites honestos

- Los tiempos por palabra son un reparto proporcional al largo de cada
  palabra dentro de su escena. Sirven para captions por escena y karaoke
  aproximado; no es alineación fonética real.
- Escribe los números como se dicen: "sesenta y tres por ciento", no "63%".
- Frases cortas suenan mejor. Una idea por escena.
