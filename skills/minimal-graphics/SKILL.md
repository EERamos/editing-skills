---
name: minimal-graphics
description: 'Minimal vertical animation (1080x1920 MP4) from a JSON spec. Steps rise one by one, a dot hops up them, an orbit draws around the dot at the top, one quiet line of text. Use for simple concepts: compound interest, habits, Kelly, gradual progress. Clean-room, no network.'
---

# minimal-graphics

Own implementation (PIL + ffmpeg, stdlib only). **No network, no downloads,
no third-party code.** Inspired by the concept of minimal line-art reels;
all code written from scratch for Eduardo.

## Usage
```sh
python3 ~/workspace/custom-skills/minimal-graphics/render.py spec.json output.mp4
```

## Spec format
```json
{
  "text": "Cada paso se siente chico…",
  "text_end": "…hasta que miras atrás.",
  "steps": 7,
  "step_labels": ["$1,000", "$1,400", "$2,000", "$2,800", "$4,000", "$5,600", "$16,000"],
  "duration": 6,
  "variant": "cream",
  "disclaimer": "Ejemplo ilustrativo",
  "brand": "| Eduardo Ramos, CFA"
}
```
- `variant`: `"cream"` (Eduardo terracotta/cream/teal, default) or `"bw"` (black/white line art).
- `text` shows from the start; `text_end` swaps in near the end (optional).
- `step_labels`: optional small label under each step top.
- Timeline: steps rise staggered, dot hops with parabolic arcs, orbit + satellite draw at the top.

## Rules
- If labels carry numbers, they must be real or clearly labelled illustrative.
- Output is a silent MP4; add voiceover/music in a separate ffmpeg step.
