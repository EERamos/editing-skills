# Plantilla: gráfica para X

La imagen que sostiene el hilo: se entiende sola, sin leer el tuit, y
aguanta verse en miniatura en el timeline.

El PNG de ejemplo no está en el repo: se genera en esta carpeta con
`python3 ../generar_ejemplos.py`.

## Spec

| | |
|---|---|
| Lienzo | **1600×900 px** (16:9), PNG, sRGB |
| Margen | 72 px por lado (contenido entre x=72 y x=1528) |
| Zona segura | Nada clave en los 36 px superiores (franja ajedrez). X no recorta el 16:9, pero la vista previa puede tapar esquinas: firma y kicker van dentro del margen, nunca pegados al borde |
| Encabezado | Kicker terracota a la izquierda, «Eduardo Ramos, CFA» a la derecha |
| Titular | DejaVu Serif Bold ~54 px, **una línea** si se puede, dos como máximo. Dice el veredicto con los dos números clave |
| Gráfica | Barras horizontales en escala lineal a la izquierda (~760 px de ancho útil), valor al final de cada barra en DejaVu Sans Bold ~44 px |
| Cifras clave | Columna derecha separada por línea: máx. 3 cifras (valor ~52 px + etiqueta de 1–2 líneas en gris cálido) |
| Pie (finanzas) | Fuente + corte + disclaimer en una o dos líneas, ~26 px, siempre dentro de la imagen (el tuit se comparte sin el hilo) |

## Ejemplo

`ejemplo-grafica-x-soxl.png`, «Vender a
tiempo: 63.12x vs 42.64x de aguantar», barras de la estrategia, SOXL
comprar y aguantar y SPY, con caída máxima -80.5%, Sharpe 0.71 y CAGR
28.26% a la derecha.

## Reglas

- **El titular es la conclusión**, no el tema. No «Backtest de SOXL»,
  sí «Vender a tiempo: 63.12x vs 42.64x de aguantar».
- Máximo 3 series y 3 cifras laterales. La cuarta cifra va en el hilo.
- El número feo (caída, riesgo) entra en la columna derecha, no se
  esconde en el texto del tuit.
- Escala lineal por default; si se usa logarítmica, se escribe en la
  gráfica, junto a las barras.
- Texto alternativo al publicar: describir la gráfica y las cifras para
  quien no la ve (y para que el dato quede indexado).
- QA a tamaño timeline (~600 px de ancho): si el pie no se lee, se sube
  el tamaño o se recorta contenido. Nunca se publica ilegible.
