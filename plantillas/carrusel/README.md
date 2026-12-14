# Plantilla: carrusel

Instagram, vertical 4:5. Una idea por slide; el carrusel completo cuenta
una sola historia: pregunta → comparación → costo → lectura honesta.

Los PNG de ejemplo no están en el repo: se generan en esta carpeta con
`python3 ../generar_ejemplos.py`.

## Spec

| | |
|---|---|
| Lienzo | **1080×1350 px** por slide, PNG, sRGB |
| Slides | 4 a 7. Menos de 4 no alcanza para el costo; más de 7 se abandona |
| Margen lateral | 84 px (contenido entre x=84 y x=996) |
| Zona segura | Nada clave en los 72 px de arriba ni de abajo (ahí va la franja ajedrez) ni en los 90 px inferiores del centro (puntos del carrusel de Instagram) |
| Encabezado fijo | `n/total` en terracota a la izquierda, «Eduardo Ramos, CFA» a la derecha, y≈108 |
| Kicker | Pastilla terracota, DejaVu Sans Bold 30 px, mayúsculas, texto crema |
| Titular | DejaVu Serif Bold 56–84 px, tinta, máx. 3 líneas |
| Número protagonista | DejaVu Sans Bold 180–220 px, terracota |
| Cuerpo | DejaVu Sans 38–44 px, tinta; etiquetas en gris cálido |
| Pie (finanzas) | Línea divisoria + fuente/corte + disclaimer, 28 px, desde y≈1088 |

## Estructura que funciona

1. **Portada**, una pregunta que se entiende sin contexto + un solo
   número grande + «Desliza →». Nada de fuente ni disclaimer aquí: van
   donde están los datos. (`ejemplo-01-portada.png`)
2. **La comparación**, barras horizontales en escala lineal, valor al
   final de cada barra, y una frase que traduzca la escala («la barra del
   SPY se ve chica porque, al lado de SOXL, lo es»).
   (`ejemplo-02-comparacion.png`)
3. **El costo**, el número feo con el mismo protagonismo: caída máxima,
   peor racha, lo que duela. (`ejemplo-03-el-costo.png`)
4. **La lectura honesta**, veredicto en titular, explicación en simple
   debajo, firma y pie completo. Sin llamada a la acción de venta; como
   mucho, invitar a guardar o a ver el análisis completo.
   (`ejemplo-04-cierre.png`)

Slides extra (si hacen falta) van entre la comparación y el costo:
el método en simple, un ejemplo con $100, qué NO dice el dato.

## Reglas

- Si un slide necesita dos titulares, son dos slides.
- El texto de un slide se lee en menos de 5 segundos en el teléfono.
- Mismo encabezado y mismo kicker en todos los slides: el lector sabe
  dónde está sin mirar el contador.
- Nombres de archivo en orden: `01-portada.png`, `02-…`, etc., para que
  subirlos sea arrastrar la carpeta.
- QA: ver los slides en fila (contact sheet) y cada uno a tamaño real.
  Solapes con el pie y texto pegado al borde son los fallos típicos.
