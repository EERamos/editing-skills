---
name: subtitulos-cineticos
description: Subtítulos cinéticos para video vertical estilo Eduardo Ramos. timing.json de voz-narracion -> ASS con karaoke por palabra (activa en terracota) + SRT, y opción de quemarlos en el MP4 con ffmpeg.
---

# subtitulos-cineticos

Palabra por palabra, como en los reels de referencia. La palabra que suena va
en terracota; el resto en tinta. Texto grande, abajo, lejos de la zona que
tapa la interfaz de Instagram/TikTok.

## Uso

```sh
python3 captions.py salida-voz/timing.json salida-captions/
python3 captions.py salida-voz/timing.json salida-captions/ --burn video.mp4
```

Sin `--burn` solo genera `captions.ass` y `captions.srt`. El SRT sirve para
subir subtítulos editables a la plataforma; el ASS es el que se quema.

## Notas

- Los tiempos vienen de `voz-narracion`: reparto proporcional por palabra.
  Se ve bien en frases cortas; en frases largas el karaoke puede adelantarse
  o atrasarse un poco frente a la voz.
- Una idea por escena. Si la escena pasa de unas 12 palabras, pártela.
