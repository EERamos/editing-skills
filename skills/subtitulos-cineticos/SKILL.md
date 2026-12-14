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

## Zonas seguras y QA de layout (obligatorio, 2026-12-13)

Eduardo detectó subtítulos encimados sobre contadores, sellos y ejes en
video-soxl-final.mp4. Para que no se repita, todo video 1080×1920 reserva
zonas fijas y ningún elemento cruza de zona:

| Zona | Y (px) | Contenido |
|---|---|---|
| Borde/marca | 0–100 | checker, "\| Eduardo Ramos, CFA" |
| Título | 118–336 | titular + subtítulo |
| Visual | 360–1340 | gráfica, barras, tarjetas, contadores, sellos |
| Subtítulo | 1384–1576 | pill con fondo, máx. 3 líneas, padding ≥22px |
| Footer | 1616–1740 | fuente + disclaimer |
| Borde inferior | 1884–1920 | checker |

Reglas:
- El subtítulo va SIEMPRE en su pill dentro de su banda; nunca sobre la
  gráfica, el contador, las barras, el sello ni el footer.
- Contadores grandes, sellos y etiquetas de eje terminan antes de y=1340.
- Las tarjetas que entran animadas se mueven dentro de los márgenes
  (x 64–1016); nada se recorta en el borde del frame.
- Texto que no cabe se parte en dos mitades de escena, no se encoge ni
  se deja cortado a media frase al cambiar de escena.
- QA antes de entregar: extraer ≥3 frames por escena (inicio, mitad con
  subtítulo largo, final) y revisarlos visualmente en una hoja de contacto.
  Si algo se encima o se corta, se corrige y se vuelve a extraer. Sin esta
  revisión no se entrega el video.

## Sincronización obligatoria (2026-12-13)

Eduardo detectó que el cuadro de subtítulos de video-soxl-final-v2.mp4 no
seguía la narración: los captions se habían temporizado por duración de
escena, no por la voz. Regla nueva, sin excepción:

- Los tiempos de caption salen SIEMPRE de la narración real: el
  `timing.json` de voz-narracion al generar, o alineación forzada del audio
  final con faster-whisper (`word_timestamps=True`, venv
  ~/workspace/.venv-transcribe, audio decodificado a PCM f32le 16kHz).
  Nunca estimar por duración de escena ni repartir a ojo.
- Karaoke palabra por palabra: la palabra activa (terracota) es la que suena
  en ese frame según los timestamps; el chunk visible es la frase en curso
  (máx. ~6 palabras, corte en pausas >0.4s).
- Corregir tokens de transcripción antes de quemar (SOXL no "ESO Excel",
  S&P no "SAP", Sharpe, cauce, decimales partidos "63 .1" -> "63.1").
- QA de sincronía antes de entregar: extraer frames en ≥9 límites de
  palabra repartidos por el video y verificar que la palabra activa en
  pantalla es la que suena en ese timestamp. Sin esta revisión no se entrega.

## Formato interactivo y vivo (Eduardo, 2026-12-13)
Eduardo pidió videos más interactivos, "más vivos" y modernos. Estándar:
- Hook-pregunta en los primeros 3 s ("¿Quién mereció ganar?").
- Momento "pausa y adivina" antes del reveal, con encuesta A/B en pantalla.
- Contadores y barras que se construyen paso a paso; comparación
  antes/después tipo wipe; zoom punch en el número clave.
- CTA con pregunta específica (A o B en comentarios) y pantalla final con
  elección del siguiente tema.
- Movimiento en cada escena: nada estático >2 s; entradas pop/escala,
  fondo animado sutil, acento de color por escena, cortes rápidos.
- Diseño de sonido sintetizado libre (whoosh/pop/tick en contadores) y cama
  musical baja, siempre bajo la voz; la voz manda.
- Sin romper: zonas seguras, captions sincronizados por alineación forzada,
  QA de frames + sincronía antes de entregar.

## SIN subtítulos quemados por defecto (Eduardo, 2026-12-13)
Eduardo: los subtítulos no aportan mucho; quitarlos y usar el espacio para
visual más temático e interactivo. Regla nueva para TODOS los videos:
- NO captions quemados por defecto. Esta skill queda OPCIONAL, solo si
  Eduardo lo pide explícito (p. ej. SRT editable para la plataforma).
- La banda liberada (y 1384–1576) se suma al visual: cancha/diagrama más
  grande, tarjetas A/B enormes, contadores, palabra clave cinética grande
  integrada en la escena (no banda de subtítulo).
- La voz lleva la narración; en pantalla solo título, visual, palabra
  clave, fuente/disclaimer. Zonas seguras título/visual/footer se mantienen.
- QA de frames sigue obligatorio (traslapes/recortes); QA de sincronía de
  captions solo aplica si se piden subtítulos.
