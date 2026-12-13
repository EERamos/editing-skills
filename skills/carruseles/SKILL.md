---
name: carruseles
description: Carrusel de Instagram 1080x1350 (PNG por slide) desde un JSON. Portada con gancho, una slide por dato con número grande, cierre con CTA, fuente y disclaimer. Crema, terracota y teal, firma "| Eduardo Ramos, CFA". Sin red, sin publicar.
---

# carruseles

Un dato por slide. El número grande manda, el contexto lo explica en llano
y la nota dice lo que el número no dice. Implementación propia con PIL,
sin red ni código de terceros. **Genera archivos; nunca publica.** Publicar
requiere aprobación de Eduardo, siempre.

## Uso

```sh
python3 ~/workspace/custom-skills/carruseles/render.py spec.json carpeta_salida/
# -> carpeta_salida/slide-01.png ... slide-NN.png  (1080x1350 cada una)
```

Ejemplo completo y probado: `ejemplo-soxl.json` en esta carpeta
(backtest SOXL de 3 señales, 8 slides).

## Spec

```json
{
  "brand": "| Eduardo Ramos, CFA",
  "fuente": "Fuente: Yahoo Finance. Backtest ..., corte al 11 de diciembre de 2026.",
  "fuente_corta": "Fuente: Yahoo Finance",
  "disclaimer": "Es una simulación con datos pasados. No es recomendación de inversión.",
  "slides": [
    {"tipo": "cover", "kicker": "Backtest · SOXL",
     "titulo": "¿Y si no aguantas todo el camino?",
     "subtitulo": "Probé entrar y salir ... Esto salió."},
    {"tipo": "dato", "kicker": "El susto",
     "titulo": "La caída máxima de la estrategia", "numero": "-80.5%",
     "contexto": "De su punto más alto al más bajo, perdió cuatro quintas partes.",
     "nota": "Aguantando SOXL la caída fue peor: -90.5%. ..."},
    {"tipo": "cta", "kicker": "Para cerrar",
     "titulo": "Ganó en retorno. El golpe siguió ahí.",
     "texto": "...", "accion": "Guárdalo si te sirve y dime qué otro backtest quieres ver."}
  ]
}
```

- `cover` (primera, fondo terracota): `kicker`, `titulo` gancho,
  `subtitulo` opcional, `numero` opcional si el gancho es una cifra.
- `dato` (fondo crema): `kicker`, `titulo`, `numero` grande (obligatorio),
  `contexto`, `nota` opcional en tarjeta, `acento`: `"terracota"` (default)
  o `"teal"` para alternar. `barras` opcional (1-4 filas
  `{etiqueta, valor, texto, acento}`) cuando el dato es una comparación;
  escala lineal, etiquetas cortas.
- `cta` (última, fondo teal): `titulo`, `texto`, `accion`. La `fuente` y el
  `disclaimer` de la raíz se imprimen aquí sí o sí; `fuente_corta` va además
  en el footer de cada slide cuando cabe sin chocar.
- 2 a 10 slides (límite de Instagram). Para análisis, 6-8 funciona:
  portada, 4-6 datos, cierre. Sin `fuente` o sin `disclaimer` el render
  se niega a correr.

## Identidad (fija, no se negocia por slide)

- 1080x1350, márgenes de 84 px, footer con firma, fuente corta, página
  `n/total`, puntos de progreso y flecha de swipe (menos en la última).
- Crema `#F7EFE3`, terracota `#B04828`, teal `#0F5E5A`, tinta `#23201C`.
  Portada terracota, datos crema, cierre teal; franja de cuadros
  terracota/crema arriba y abajo en portada y cierre.
- Serif bold para títulos y números, sans para contexto y notas.
  Sin avatar, sin emojis decorativos, sin logos de terceros.

## Copy (humanizer, adaptación Eduardo)

- Español llano, como explicarle a un amigo listo. Primero el dato
  concreto, después la explicación. Término técnico definido en llano
  la primera vez que aparece (CAGR, Sharpe, caída máxima).
- Nada de "no es X, es Y" en serie, tríadas forzadas, rayas por todos
  lados, cierres de una línea que repiten lo ya dicho, ni relleno tipo
  "cabe destacar", "en el mundo de", "sumérgete", "sin duda".
- El gancho promete lo que las slides cumplen. Si el resultado tiene un
  lado feo (una caída de -80.5%), va en el carrusel, no escondido.
- Una idea por slide. Si el contexto necesita dos cifras nuevas, es otra
  slide. La nota aporta un dato o una consecuencia, no una moraleja.
- Cifras exactas como salieron del análisis auditado, con su fecha de
  corte. Nunca redondees en silencio ni completes un hueco con un número
  plausible. Ejemplo ilustrativo se etiqueta como ilustrativo.

## QA de texto (lo hace el render, lo verificas tú)

El render ajusta el tamaño de fuente hacia abajo hasta que cada bloque
cabe en su caja y **falla con error** antes que desbordar: palabra más
ancha que la caja, bloque que invade el footer (nada baja de y=1180),
etiqueta de barra larga, más de 10 slides, falta de fuente/disclaimer.
Si falla, acorta el copy. No bajes márgenes ni fuerces tamaños.

Antes de entregar, abre **cada** PNG y revisa a ojo:

1. Nada cortado, nada encimado, nada pegado al borde; el footer se lee.
2. El número grande se lee de lejos y es el protagonista de su slide.
3. Contraste: crema sobre terracota/teal, tinta sobre crema. La nota
   gris sobre tarjeta crema es el texto más chico; si no se lee en el
   teléfono, sobra nota.
4. Las barras guardan proporción lineal con sus valores.
5. Cifras, fecha de corte, fuente y disclaimer coinciden con el análisis.
6. Orden narrativo: gancho, datos, cierre. La flecha de swipe no aparece
   en la última slide.

## Límites

- Números reales y auditados solamente. Sin fuente no hay carrusel.
- Nada que cueste dinero, nada de publicar ni programar publicación.
  La salida es una carpeta de PNG para que Eduardo decida.
