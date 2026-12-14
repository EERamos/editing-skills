---
name: graficas-x
description: 'Gráfica PNG 1600x900 para el feed de X (barras o curva, número grande legible en móvil, fuente y disclaimer dentro de la imagen) y plantilla de hilo-x en español, voz Eduardo Ramos, CFA. Usar para publicar un análisis de deporte o finanzas ya auditado. No publica nada: entrega la imagen y el hilo para aprobación.'
---

# graficas-x + hilo-x

Una gráfica, un número que se recuerda, un hilo que lo explica.
Identidad de Eduardo: crema `(247,240,228)`, terracota `(180,95,47)`,
teal `(31,122,114)`, tinta `(32,26,20)`, firma `| Eduardo Ramos, CFA`.
Sin red, sin gastar dinero, sin publicar: todo sale como borrador
para que Eduardo lo apruebe.

## Regla de oro: números auditados

- Cada cifra del spec y del hilo viene de un análisis ya verificado
  (repo, notebook, fuente citada). Nada de memoria, nada redondeado
  "a ojo".
- Si un segmento se deriva por resta (total − parte), dilo en la
  fuente: "segmentos con redondeo". Si los segmentos no suman el
  total por redondeo (p. ej. 0.71 + 1.57 = 2.28 vs total 2.27),
  el total manda y la nota de redondeo va en la imagen.
- Ejemplo ilustrativo solo si el disclaimer lo dice en la imagen.

## Gráfica: uso

```sh
python3 ~/workspace/custom-skills/graficas-x/render.py spec.json salida.png
python3 ~/workspace/custom-skills/graficas-x/render.py --ejemplo salida.png
```

Salida: PNG 1600x900 (16:9, el formato que X muestra sin recortar
en el feed). Layout fijo: kicker + título arriba, número grande a
la izquierda (se lee en el móvil sin abrir la imagen), barras o
curva a la derecha, y al pie fuente + disclaimer + firma, siempre
dentro de la imagen. Si la gráfica se comparte sola, se explica sola.

### Spec (JSON)

```json
{
  "type": "bars",
  "kicker": "Final del Mundial 2022 · Argentina vs Francia",
  "title": "El xG total esconde el partido",
  "headline": "0.71",
  "headline_label": "xG de Francia sin penales. Argentina: 1.98",
  "bars": [
    {"label": "ARGENTINA · 20 tiros", "display": "2.76",
     "segments": [{"value": 1.98, "color": "teal", "label": "sin penal 1.98"},
                  {"value": 0.78, "color": "terra", "label": "penal 0.78"}]},
    {"label": "FRANCIA · 10 tiros", "display": "2.27", "note": "1er tiro: min 67'",
     "segments": [{"value": 0.71, "color": "teal", "label": "0.71"},
                  {"value": 1.57, "color": "terra", "label": "2 penales 1.57"}]}
  ],
  "legend": [{"label": "sin penales", "color": "teal"},
             {"label": "penales", "color": "terra"}],
  "source": "StatsBomb (datos abiertos). Tanda de penales excluida; Argentina ganó 4-2. Segmentos con redondeo.",
  "disclaimer": "El xG estima la calidad de los tiros, no quién mereció ganar."
}
```

- `type: "bars"`: 1–6 barras horizontales. Barra simple:
  `{"label", "value", "display", "color", "note"}`. Apilada:
  `segments` con `value/color/label`. Colores: `terra`, `teal`,
  `ink`, `muted`. Teal = lo "normal/bueno", terracota = lo que se
  quiere señalar (penales, caída, el número grande).
- `type: "curve"`: `points: [[x, y], ...]`, `x_first`, `x_last`,
  `end_label`, `y_format` (p. ej. `"{:.0f}%"`). Marca mínimo,
  máximo, el cero si la serie lo cruza, y el punto final en
  terracota con su valor.
- Obligatorios: `title`, `headline`, `source`, `disclaimer`.
  Sin fuente o sin disclaimer, `render.py` se niega a renderizar.
- `headline`: el número de la historia, no el total obvio. En la
  final 2022 el total (2.76–2.27) esconde; el 0.71 cuenta.

### QA de texto (lo hace el código, verifícalo tú también)

- El código achica fuentes hasta que cada texto cabe y **falla**
  si algo no cabe ni al tamaño mínimo: acorta el texto, no fuerces.
  Título máx. 2 líneas, `headline_label` máx. 3, pie máx. 3.
- Etiqueta de segmento solo dentro de la barra si cabe con aire;
  si no, deja solo el valor (la leyenda explica el color).
- Antes de entregar: abre el PNG y míralo. Busca texto cortado en
  el pie, etiquetas tapadas por la curva, totales pegados al borde.
  Prueba mental de móvil: ¿el número grande y el título se leen
  a un tercio del tamaño? Si no, sobra texto.
- Texto alternativo para X: una frase con los números clave,
  p. ej. "Barras de xG: Argentina 2.76 (1.98 sin penal), Francia
  2.27 (0.71 sin penales, 1.57 de dos penales). Fuente: StatsBomb."

## Hilo-x: plantilla

5–7 posts, cada uno ≤ 280 caracteres **contando** la numeración
`1/6`. Verifica con un script antes de entregar; no a ojo.
La gráfica va adjunta al post 1.

| Post | Qué hace | Reglas |
|---|---|---|
| 1 · Hook | El dato raro o el contraste, con los dos números clave | Concreto en la primera línea. Nada de "🧵" ni "hilo:" como arranque si el dato ya engancha. Promete el desglose, no la conclusión |
| 2 · Contexto | Define el término técnico en llano y da el marco (muestra, periodo, tiros) | Término definido la primera vez, como explicando a un amigo listo |
| 3–4 · Desarrollo | Un paso del desglose por post, cada uno con su cifra | Cada post se entiende solo si alguien entra a mitad del hilo. La cifra va antes que la interpretación |
| 5 · El pero | Qué no dice el número, qué quedó fuera y por qué | Aquí va la honestidad: exclusiones (tanda, costos, survivorship), límites del modelo |
| 6 · Cierre + CTA | Fuente/atribución, pregunta al lector, invitación a seguir | Una sola pregunta, respondible con los números del hilo. Sin prometer cadencia que Eduardo no haya aprobado |

### Voz (humanizer, adaptación Eduardo)

- Primero el dato concreto, después la explicación. Frases cortas
  mezcladas con alguna larga.
- Nada de "no es X, es Y" en serie, tríadas forzadas, rayas por
  todos lados, cierres de una línea tipo "eso lo cambia todo",
  ni relleno: "cabe destacar", "en el mundo de", "sumérgete",
  "sin duda", "en resumen" repetido.
- Nunca cambies cifras, fechas, fuentes ni disclaimers al pulir.
  Si una frase no aporta un dato nuevo, se va.
- Emojis: cero o uno en todo el hilo. Hashtags: máximo uno y solo
  si Eduardo lo pide.

### Fuente y disclaimer según el tema

- **Finanzas**: disclaimer en la imagen **y** en el hilo (post del
  pero o el cierre): qué periodo, si incluye costos/comisiones,
  "rentabilidad pasada no garantiza resultados futuros" y "esto
  no es recomendación de inversión". Si es backtest, dilo en el
  hook o en el post 2, no escondido al final.
- **Deporte**: atribución en la imagen y en el cierre del hilo
  (p. ej. "Datos: StatsBomb (datos abiertos)"), más qué quedó
  fuera del cálculo (tanda de penales, prórroga, garbage time).
  Respeta la licencia de la fuente: si prohíbe uso comercial o
  exige atribución con enlace, cúmplelo o no lo uses.

### Entrega

Archivo `.md` con: nota de qué imagen va en el post 1, texto
alternativo, y cada post numerado con su conteo de caracteres.
Nada se publica desde esta skill.
