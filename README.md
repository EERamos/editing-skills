# editing-skills

Skills de edición de video y texto de Eduardo Ramos, CFA. Todo corre local,
sin APIs de pago. La idea es simple: cada pieza del reel tiene su skill, y
las piezas se encadenan.

Guion → **voz-narracion** (audio + tiempos) → **animation-graph** o
**minimal-graphics** (la escena) → **subtitulos-cineticos** (palabra por
palabra) → **miniaturas** (la portada). Y el texto de todo pasa antes por
**humanizer**, para que suene a persona y no a plantilla.

## Catálogo

| Skill | Qué hace | Entrada | Salida |
|---|---|---|---|
| [animation-graph](skills/animation-graph/) | Línea que se dibuja con contador grande | JSON con series | MP4 1080×1920 |
| [minimal-graphics](skills/minimal-graphics/) | Escalones, un punto que salta, una frase | JSON | MP4 1080×1920 |
| [voz-narracion](skills/voz-narracion/) | Narración en español mexicano con Piper, local | Guion por escenas | WAV + timing.json |
| [subtitulos-cineticos](skills/subtitulos-cineticos/) | Karaoke por palabra, activa en terracota | timing.json | ASS + SRT, quemado opcional |
| [miniaturas](skills/miniaturas/) | Portada y miniatura con número grande | JSON | PNG vertical y horizontal |
| [humanizer](skills/humanizer/) | Quita los tics de texto de IA, en español | Texto | Texto reescrito |

## Reglas de la casa

- Números reales y auditables, con fuente y fecha de corte en pantalla.
- Finanzas lleva disclaimer visible. No es recomendación de inversión.
- Nada de avatar geométrico. El visual es la gráfica, el número o la frase.
- Cero gasto: ni APIs pagadas ni créditos. Si una herramienta cobra, no entra.
- Código propio, escrito desde cero. Lo único de terceros es humanizer
  (MIT, con atribución) y el motor Piper con su voz (ver su SKILL.md).

## Requisitos

Python 3.9+, Pillow, ffmpeg. Para la voz: `pip install piper-tts` y el
modelo `es_MX-ald-medium` (instrucciones en la skill).
