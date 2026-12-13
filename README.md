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
| [manim-video](skills/manim-video/) | Animación matemática vertical estilo 3Blue1Brown | Escena Manim + guion | MP4 1080×1920 con captions |
| [carruseles](skills/carruseles/) | Carrusel de Instagram, un dato por slide | JSON con slides | PNGs 1080×1350 |
| [graficas-x](skills/graficas-x/) | Gráfica para el feed de X + plantilla de hilo | JSON con barras/curva | PNG 1600×900 + hilo |

## Plantillas (creator kit)

Specs y ejemplos reales de las tres piezas fijas de cada publicación,
con la identidad, la regla de explicación simple y el resumen de
sincronía/QA de subtítulos: **[plantillas/](plantillas/)**.

| Plantilla | Tamaño | Ejemplo |
|---|---|---|
| [Carrusel](plantillas/carrusel/) | 1080×1350 por slide | 4 slides del backtest SOXL (63.12x vs 42.64x) |
| [Gráfica para X](plantillas/grafica-x/) | 1600×900 | Barras + caída -80.5%, Sharpe 0.71, CAGR 28.26% |
| [Miniatura](plantillas/miniatura/) | 1080×1920 y 1280×720 | «¿Vender a tiempo o aguantar?» |

Los ejemplos se regeneran con `python3 plantillas/generar_ejemplos.py`.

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
