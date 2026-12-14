---
name: animation-graph
description: 'Vertical animated line-graph reel (1080x1920 MP4) from a JSON spec. Lines draw themselves with a dot at the tip and a big counter counts up with the main series. Use for finance/sports numbers: equity curves, multiples, EPA/xG accumulation, growth stats. Clean-room, no network.'
---

# animation-graph

Own implementation (PIL + ffmpeg, stdlib only). **No network, no downloads,
no third-party code.** Inspired by the concept of animated graph reels; all
code written from scratch for Eduardo.

## Usage
```sh
python3 ~/workspace/custom-skills/animation-graph/render.py spec.json output.mp4
```

## Spec format
```json
{
  "title": "SOXL con 3 señales",
  "subtitle": "Múltiplo del capital, 2010–2026",
  "duration": 7,
  "log_scale": true,
  "unit": "×", "decimals": 2,
  "x_labels": ["2010", "2026"],
  "source": "Fuente: Yahoo Finance · corte 11-dic-2026",
  "disclaimer": "Análisis, no recomendación de inversión",
  "brand": "| Eduardo Ramos, CFA",
  "series": [
    {"name": "Estrategia 3 señales", "color": "#B45F2F", "points": [1, 2.1, 5.4, 63.12]},
    {"name": "SOXL buy & hold", "color": "#1F7A72", "points": [1, 1.8, 4.2, 42.64]},
    {"name": "S&P 500", "color": "#C9982E", "points": [1, 1.4, 2.6, 7.90]}
  ]
}
```
- `points`: y-values, evenly spaced in x. Give the real series (downsampled is fine); never invent points.
  In the example above only the end values (63.12, 42.64, 7.90) are audited; the intermediate
  points just show the format. Replace them with the real series before rendering.
- First series is the hero: biggest line + the counter follows its tip.
- Defaults: cream/terracotta/teal identity, Eduardo brand, disclaimer slot.
- End labels with final values fade in during the last 20%.

## Rules
- Real, audited numbers only; source + cut-off in `source`.
- Finance: keep the disclaimer. Sports: credit the data source.
- Output is a silent MP4; add voiceover/music in a separate ffmpeg step.

## Language consistency rule (Eduardo, 2026-12-13)
On-screen text language must match narration language in EVERY scene,
including series footer, pills, axis labels, source and disclaimer.
English video = all-English text (e.g. "Mistakes That Cost Money · #4",
never "Errores que cuestan dinero · #4"); Spanish video = all-Spanish.
Brand names (Cauce, Eduardo Ramos, CFA) and URL paths are exempt.
QA: scan the 1 fps contact sheet specifically for stray other-language
text, especially final CTA/footer frames, before delivery.
