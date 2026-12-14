# plantillas, creator kit

Las tres piezas fijas de cada publicación, con la misma identidad y las
mismas reglas. Spec en cada carpeta; los PNG de ejemplo (no van en el
repo) se generan con `python3 generar_ejemplos.py` (Pillow, local, cero gasto).

| Plantilla | Tamaño | Para qué | Ejemplo |
|---|---|---|---|
| [carrusel](carrusel/) | 1080×1350 por slide | Instagram: una idea por slide | 4 slides del backtest SOXL |
| [grafica-x](grafica-x/) | 1600×900 | X: la gráfica que sostiene el hilo | Barras 63.12x vs 42.64x vs 7.90x |
| [miniatura](miniatura/) | 1080×1920 y 1280×720 | Portada del reel / miniatura horizontal | «¿Vender a tiempo o aguantar?» |

## Identidad

- **Firma:** Eduardo Ramos, CFA, arriba a la derecha, discreta, en todas
  las piezas. Sin avatar: el visual es la gráfica, el número o la frase.
- **Paleta** (la misma de `skills/animation-graph` y `skills/miniaturas`):

  | Color | Hex | Uso |
  |---|---|---|
  | Crema | `#FAF3E7` | Fondo |
  | Tinta | `#2B241E` | Titulares y texto |
  | Terracota | `#B45F2F` | Número protagonista, kicker, palabra activa del subtítulo |
  | Teal | `#1F7A72` | Contraste / segunda serie |
  | Dorado | `#C9982E` | Tercera serie (benchmark) |
  | Gris cálido | `#6E6052` | Etiquetas, fuente, firma |

- **Detalle:** franja ajedrez terracota tenue (`#E8CDB6`) en los bordes,
  siempre fuera de la zona segura. Es decoración, nunca lleva texto encima.
- **Tipografía** (local, sin licencias): DejaVu Serif Bold para titulares,
  DejaVu Sans Bold para el número grande y el kicker, DejaVu Sans para
  cuerpo, etiquetas y pie. Tamaños por formato en cada spec.
- **Pie fijo en finanzas:** fuente + fecha de corte + «No es recomendación
  de inversión. Rentabilidad pasada no garantiza resultados futuros.»
  Si no cabe el pie, sobra contenido, no pie.

## Regla de explicación simple

1. **Veredicto primero.** La primera línea dice la conclusión; el cómo
   viene después, y solo tan profundo como haga falta.
2. **Una idea por pieza** (por slide, por gráfica, por escena). Si hay dos
   ideas, son dos piezas.
3. **Español llano primero.** Cada término técnico se define la primera vez
   que aparece, en la misma frase: «caída máxima (drawdown): lo peor que
   se puso desde el pico». La implicación va antes que la fórmula.
4. **El número grande lleva su traducción.** No basta «63.12x»: hay que
   decir «cada $1 se convirtió en $63.12». No basta «Sharpe 0.71»: hay que
   decir «el retorno por unidad de riesgo no mejoró».
5. **El número feo también va en pantalla.** Si la estrategia ganó más
   pero cayó -80.5%, la caída se muestra con el mismo tamaño de letra que
   la ganancia. Nada de maquillaje.
6. **Escalas honestas.** Barras en escala lineal salvo que se avise lo
   contrario en la propia gráfica. Nunca una serie inventada para que se
   vea bonita: si solo hay múltiplos finales, se grafican múltiplos finales.
7. Todo el texto pasa por la skill **humanizer** antes de renderizar.

## Subtítulos: sincronía y QA (resumen)

Las reglas completas viven en `skills/subtitulos-cineticos` y
`skills/voz-narracion`. El resumen que no se negocia:

- **Sincronía contra la narración real.** Los tiempos salen de la voz
  grabada (alineación forzada palabra por palabra), nunca estimados por
  escena ni repartidos a ojo. Si el subtítulo no cae sobre la palabra que
  suena, está mal, aunque se vea bien.
- **Zona segura fija.** El subtítulo vive siempre en la misma banda,
  lejos de la UI de la app (arriba, botones de la derecha, caption de
  abajo) y **jamás encima** de la gráfica, las etiquetas, el número
  grande ni el disclaimer. Si algo se solapa, se mueve la escena, no se
  encoge el subtítulo.
- **Estilo:** palabra activa en terracota, resto en tinta sobre crema,
  texto grande y legible en el teléfono sin zoom.
- **Voz aprobada, no la de default.** La voz local Piper quedó descartada
  como default (Eduardo la calificó de pésima frente a la del primer video
  SOXL). Se usa la voz aprobada en ese primer video o se confirma antes
  de producir.
- **QA cuadro por cuadro antes de mostrar.** Revisar cada escena en
  imagen fija: solapes, texto cortado, números contra la fuente, fuente
  y corte visibles, disclaimer legible. Lo que no pasó QA no se enseña
  «a ver qué opinas»: se corrige primero.

## Datos de los ejemplos

Backtest auditado de finance-analytics (yfinance, corte 11 dic 2026):
estrategia de 3 señales sobre SOXL **63.12x** (CAGR 28.26%, Sharpe 0.71,
caída máxima -80.5%) vs SOXL comprar y aguantar **42.64x** (caída máxima
-90.5%) vs SPY **7.90x**. La lectura honesta que repiten las tres piezas:
salir a tiempo ayudó en retorno y caída, pero el Sharpe no mejoró.
