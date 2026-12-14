---
name: manim-video
description: 'Videos verticales 1080x1920 con Manim para Eduardo Ramos, CFA (crema/terracota/teal, "| Eduardo Ramos, CFA"; cierre Cauce solo en finanzas personales, nunca en Kelly, apuestas ni deportes): transformaciones matemáticas (distribuciones, curvas, geometría) que animation-graph/minimal-graphics no pueden. Narración es-MX del TTS integrado (la voz del SOXL, nunca Piper), captions karaoke por alineación forzada, zonas seguras y QA obligatorios.'
---

# manim-video

Manim (MIT, gratis) para lo que PIL no hace bien: una distribución que se
transforma en otra, una curva que se deforma, geometría que se mueve con
sentido matemático. Para líneas que se dibujan usa `animation-graph`; para
pasos minimalistas, `minimal-graphics`. Esto es para transformaciones.

## Instalación (ya hecha, 2026-12-13)

```sh
python3 -m venv ~/workspace/custom-skills/manim-video/.venv
~/workspace/custom-skills/manim-video/.venv/bin/pip install manim   # 0.22.1
```

Sin LaTeX en esta máquina: usa `Text` (DejaVu Sans), nunca `MathTex`/`Tex`.
Render: `.venv/bin/manim render -qm --format=mp4 --media_dir <dir> escena.py Clase`
(`-qm` con el config de abajo da 1080×1920@30; ~1-2 min por video de 40 s).

## Identidad y zonas seguras (no rediseñar)

Paleta: crema `#FAF3E7`, tinta `#2B241E`, terracota `#B45F2F`, teal `#1F7A72`,
dorado `#C9982E` (tercera serie). Checker terracota/teal arriba y abajo,
marca `| Eduardo Ramos, CFA`, disclaimer visible siempre en finanzas/apuestas.

**Cierre Cauce ("Dale cauce a tu dinero.") solo en piezas de finanzas
personales.** Nunca en Kelly, apuestas ni deportes: Cauce no aparece junto
a apuestas o deporte. Esos videos cierran con la firma discreta
`| Eduardo Ramos, CFA` (como `scene_kelly.py`).

Config Manim: `pixel_width=1080, pixel_height=1920, frame_width=9,
frame_height=16, frame_rate=30` → 120 px por unidad, x∈[-4.5,4.5], y∈[-8,8],
márgenes x∈[-3.97,3.97]. Zonas (px → y Manim):

| Zona | Y px | y Manim | Contenido |
|---|---|---|---|
| Marca | 0–100 | 8.0–7.17 | checker + "\| Eduardo Ramos, CFA" |
| Título | 118–336 | 7.02–5.20 | titular (máx. 2 líneas) |
| Visual | 360–1340 | 5.00–-3.17 | curva, tarjetas, contadores, sellos |
| Caption | 1384–1576 | -3.53–-5.13 | pill fija; captions SOLO aquí |
| Footer | 1616–1740 | -5.47–-6.50 | fuente/supuestos + disclaimer |
| Borde | 1884–1920 | -7.70–-8.0 | checker |

Reglas que ya costaron correcciones (2026-12-13):
- **Todo texto se ajusta a ancho máximo** (`txt(..., max_w=7.9)` en
  `scene_kelly.py`): el `font_size` de Manim desborda el frame vertical si no
  se escala. Títulos, badges, footer, leyendas, notas: siempre con `max_w`.
- Nada cruza de zona: ejes/etiquetas terminan antes de y=-3.17; la pill de
  captions va dibujada en la escena (centro y=-4.33, 7.9×1.6) y el ASS se
  quema dentro (Alignment 2, MarginV 380, márgenes 90, DejaVu Sans 54).
- Transiciones entre escenas: primero sale lo viejo, luego entra lo nuevo
  (si no, notas y ejes se enciman a media transición).

## Flujo completo (orden importa)

1. **Guion por escenas** (`guion.json`, formato de `voz-narracion`): una idea
   por escena, números escritos como se dicen ("tres mil ciento sesenta y
   cuatro"). Números reales auditados con fuente; simulación etiquetada como
   simulación con supuestos en pantalla.
2. **Narración primero** con la skill `voz-narracion` (TTS integrado
   `/opt/hatch/bin/tts`, voz `avocado_v2:MAI_03_es_mx`, la del video SOXL que
   Eduardo aprobó; **Piper está rechazado**, "pésima", nunca primera opción):
   ```sh
   python3 ~/workspace/custom-skills/voz-narracion/narrar.py guion.json trabajo/voz
   ```
3. **Escena Manim temporizada a la narración**: lee `trabajo/voz/timing.json`;
   cada segmento dura `duration + 0.35` (pausa entre escenas; última +0.6 de
   cola). Animaciones con `run_time` fijo + `wait` del resto. Nunca al revés
   (no estirar la voz a la animación).
4. **Captions + mux + QA** con `build.py` de esta skill:
   ```sh
   python3 build.py <manim_silencioso.mp4> trabajo/voz/narracion.wav \
       guion.json salida.mp4 trabajo/build
   ```
   `build.py` hace alineación forzada del audio final (faster-whisper small,
   `word_timestamps=True`, venv `~/workspace/.venv-transcribe`, audio decodificado
   a PCM f32le 16 kHz y pasado como array, el PyAV de ese venv rompe el
   `decode_audio` de faster-whisper), corrige tokens (dígitos partidos
   "2 .431"→"2,431", "3 .7%."→"3.7%", "cause"→"cauce"), recorta la primera
   palabra de cada escena a su inicio real (whisper la estira sobre la pausa),
   genera ASS karaoke (chunk ≤6 palabras, corte en pausa >0.4 s o fin de frase;
   un evento por palabra, activa en terracota, resto en tinta; cada evento
   termina cuando empieza la siguiente palabra, sin encimar chunks), quema
   captions, mezcla la narración y genera las hojas de QA.
   Reutiliza `build/aligned-words.json` si existe: bórralo si cambia el audio.

## QA obligatorio antes de entregar

- Hoja de contacto: ≥3 frames por escena (inicio, mitad, final) revisados
  visualmente, nada encimado, cortado ni fuera de zona. `build.py` la genera
  en `build/qa/contact-sheet.png` (requiere `voz/timing.json` junto a `build/`).
- Sincronía: frames en ≥9 límites de palabra repartidos (`build/qa/sync-sheet.png`
  + `qa-sync.json` con la palabra activa esperada); la palabra en terracota en
  pantalla debe ser la que suena en ese timestamp.
- Si algo falla: corregir y regenerar hojas. Sin esta revisión no se entrega.
- Verificar duración/resolución con ffprobe y que los números en pantalla
  coinciden con la fuente auditada citada en el guion `.md`.

## Spec de entrada

Ver `ejemplo-spec.json`: título, escenas con texto de narración y descripción
visual, fuente y disclaimer. La escena Manim se escribe por video (es código,
no plantilla) reutilizando el chrome/zonas de `scene_kelly.py`.

## Prueba de referencia

`scene_kelly.py` + `proof/` → `~/workspace/your_files/video-kelly-manim.mp4`
(42.3 s): la distribución de banca final se transforma medio → completo →
doble Kelly (medianas $2,431/$3,164/$789, ruina 0.0%/3.7%/47.2%, simulación
etiquetada). Curvas: KDE en log10 de una re-simulación semilla 42 cuyas
medianas reproducen las auditadas exactas; el % de ruina mostrado es el
auditado de `sports-finance-analytics/docs/data/kelly.json`.
Ese MP4 se renderizó con el cierre Cauce anterior: vuelve a renderizarlo
con la escena actual antes de usarlo.

Sin gasto, sin publicar: la publicación siempre necesita aprobación de Eduardo.
