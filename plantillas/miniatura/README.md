# Plantilla: miniatura / portada

Dos formatos de la misma pieza: portada vertical del reel y miniatura
horizontal. Mismo titular, mismo número; solo cambia la composición.
La skill que las genera desde JSON es `skills/miniaturas`; esta es la spec.

Los PNG de ejemplo no están en el repo: se generan en esta carpeta con
`python3 ../generar_ejemplos.py`.

## Spec

| | Vertical | Horizontal |
|---|---|---|
| Lienzo | **1080×1920 px** (9:16) | **1280×720 px** (16:9) |
| Uso | Portada de reel / TikTok / Shorts | Miniatura de video horizontal |
| Margen lateral | 84 px | 64 px |
| Zona segura | Nada clave arriba de y=220 (UI superior) ni abajo de y=1580 (caption y botones); evitar la franja derecha inferior (botones de acción) para el número y el titular | Esquina inferior derecha libre (≈220×90 px): ahí la plataforma pone la duración |
| Kicker | Pastilla terracota, DejaVu Sans Bold 30 px | Igual, escala 0.9 |
| Titular | DejaVu Serif Bold ~96 px, máx. 3 líneas, en forma de pregunta | DejaVu Serif Bold ~76 px, máx. 2 líneas |
| Número protagonista | DejaVu Sans Bold ~218 px, terracota, que quepa dentro del margen | DejaVu Sans Bold ~158 px; el contraste («vs 42.64x») a su derecha en teal ~48 px, sin tocarlo |
| Subtítulo | DejaVu Sans ~48 px en teal: el contraste y el costo en una frase | El contraste va junto al número; sin subtítulo extra |
| Pie (finanzas) | Fuente + corte + disclaimer, 28 px, por encima de la zona de caption | Fuente + corte + disclaimer, ~23 px, sin invadir la esquina de la duración |

## Ejemplos

- `ejemplo-miniatura-vertical.png`, «¿Vender a tiempo o aguantar?» + 63.12x + «vs 42.64x comprando y
  aguantando. Y una caída de -80.5% en el camino.»
- `ejemplo-miniatura-horizontal.png`, la misma pieza en 16:9, con la esquina de la duración libre.

## Reglas

- **Tres elementos y ya:** pregunta, número, contraste. Si hay un cuarto,
  sobra uno. La miniatura compite en una cuadrícula, no en una galería.
- El número es lo más grande de la pieza, siempre. Si el titular gana,
  la pieza está mal compuesta.
- La pregunta promete lo que el video responde. Nada de clickbait que el
  contenido no pague: el costo (-80.5%) va en la propia portada.
- Sin cara, sin avatar, sin flechas rojas. Identidad crema/terracota/teal
  y firma discreta arriba a la derecha.
- QA en cuadrícula: reducir a ~180 px de ancho y comprobar que el número
  y la pregunta se leen. Y revisar que la UI de la app no tape nada:
  en vertical, simular caption abajo y botones a la derecha.
