# Circuito de agentes para escribir con cada dato comprobado

*[English version](README.md)*

## El problema

Cuando una IA escribe sobre un tema con datos (precios, normas, cifras, fechas), se equivoca fácil: las páginas cambian, se contradicen entre sí y el modelo rellena huecos con lo que recuerda. Revisar cada dato a mano lleva casi tanto como escribir el texto.

## Qué es esto

Una plantilla para [Claude Code](https://claude.com/claude-code) que sirve **para cualquier tema**: seis agentes que se pasan el trabajo en orden, y un vigilante por código que no deja escribir una cifra que no se haya comprobado.

**Idea central:** ningún dato entra en el texto si no ha pasado por dos fuentes, un interrogatorio y una comprobación por código.

| Paso | Quién | Qué hace |
|---|---|---|
| 0 | **SEO** | Mira qué sale arriba en un buscador para ese tema y qué le falta (ver la nota de abajo). Decide la búsqueda objetivo, la estructura y la lista de los 15–25 datos que el texto va a afirmar |
| 1 | **Buscador** | Busca cada dato **en dos fuentes** y apunta la cita literal, la dirección y la fecha. Si no coinciden, lo apunta como fallo. Si solo hay una, lo marca "una sola fuente" |
| 2 | **Saboteador** | Interroga cada dato: de dónde sale, por qué coinciden las dos fuentes, si es lo vigente. Lo que no aguanta es un **hueco** |
| 3 | **Verificador** | Arregla los fallos y los huecos buscando en más fuentes. Lo que no confirma sale del texto o va como "no confirmado". Cierra la lista |
| 4 | **Escritor** | Escribe solo con la lista cerrada |
| 5 | **Revisor** y **SEO** | Una pasada: lo que el texto dice sin respaldo o más fuerte que la fuente, y si cumple el plan |
| 6 | **Tú** | Lees el texto entero y decides |

Cada agente pasa **una sola vez**: sin rondas infinitas de revisión.

## El vigilante: lo que hace cumplir el código

`.claude/hooks/vigilante.py` se ejecuta solo, sin que el agente pueda saltárselo:

| El agente intenta… | El vigilante… |
|---|---|
| Escribir el texto antes de que el verificador cierre la lista | Lo bloquea: "la ficha no tiene la lista cerrada" |
| Escribir una cifra que no está en la lista verificada (también una redondeada) | Lo bloquea: "cifra que no está en la lista verificada: 14" |
| Editar el texto y meter una cifra nueva | Se la devuelve para que la quite |
| Guardar un dato con una sola dirección, sin fecha o sin cita literal | Se lo devuelve |
| Guardar una negativa ("no tiene…") sin decir dónde se buscó | Se lo devuelve |
| Poner en la ficha como fuente una página que nadie abrió | Lo bloquea: cada página que se abre con WebFetch queda apuntada en `trabajo/paginas-abiertas.txt`, y solo esas valen como fuente |
| Usar de fuente una página que no cargó (error 403 o 404, o casi vacía) | Lo bloquea y dice por qué: esas páginas van a `trabajo/paginas-fallidas.txt` y no cuentan como leídas. Se pueden mencionar ("no cargó"), pero no usar de fuente. El agente busca el dato en otra página oficial o lo manda a "no confirmado" |
| Quedarse en bucle con una página (abrirla una y otra vez) | La corta, por agente: la misma página con la misma pregunta, 2 veces como mucho; la misma página, 6 preguntas como mucho. Leer una página larga por partes no cuenta. En la prueba del DNI el máximo fueron 4 preguntas, y repasando sus 107 lecturas no habría cortado ninguna |
| Escribir en un archivo que no es el suyo (el buscador en el texto, el escritor en la ficha) | Lo bloquea. El saboteador y el revisor no pueden escribir nada |
| Terminar el buscador con datos del plan sin apuntar en ninguna sección | No le deja: "te faltan [5], [8]…". A los 3 intentos sin avanzar le deja, para que no se quede en bucle, y lo apunta en `REVISAR-buscador.txt` |

Lo que necesita criterio (una frase más fuerte que su fuente, una afirmación sin cifras que no está en la ficha, si la cita de verdad está en la página) lo buscan el saboteador y el revisor.

Para saber si una página cargó, el vigilante usa el código y el tamaño de la respuesta de WebFetch (los campos que Claude Code guarda en sus registros). Si no los recibe, no da la página por leída: ante la duda, bloquea.

Probado en una sesión real el 8 de diciembre de 2026: una página del BOE que cargó quedó como leída; la de tasas del Ministerio del Interior dio 403 y quedó como fallida (`error 403 Forbidden`); y un subagente que abrió la misma página con la misma pregunta tres veces fue cortado en la tercera ("BLOQUEADO… Es un bucle"). Cada subagente llegó con su propio `agent_id`.

### Nota sobre el SEO: no es Google

El agente de SEO mira los resultados de **WebSearch**, la herramienta de búsqueda de Claude. **No es Google**: sus resultados no tienen por qué coincidir con lo que ve una persona en Google desde su país, y no da cifras de búsquedas al mes (el agente tiene prohibido inventarlas). Es una aproximación, y el plan lo dice así. Si quieres lo que sale de verdad en Google, míralo tú o usa un navegador; ante un CAPTCHA, lo resuelve la persona, no el agente.

## Cómo usarlo

Necesitas Claude Code y Python 3.

1. Copia en tu proyecto la carpeta `.claude`, `comprobar.py`, `config.json` y `plantillas/`.
2. En `config.json` pon el idioma, el lector y, sobre todo, **qué cuenta como fuente 1 y fuente 2 para cada tipo de dato de tu tema** (`fuentes`).
3. **Dale permiso a la carpeta** (abajo).
4. En Claude Code, pide: "Escribe un artículo sobre <tu tema>". La skill `articulo` lanza los agentes en orden y deja todo en `trabajo/<tema>/`: la ficha, el texto y un informe de cada paso.

### ⚠️ Dale permiso a la carpeta

Los vigilantes están en `.claude/settings.json` y en la cabecera de cada agente (`.claude/agents/`). Claude Code solo ejecuta los de la cabecera de un agente si la **carpeta exacta del proyecto** está aceptada como de confianza; no basta con una carpeta superior ([documentación de Claude Code, Subagents](https://code.claude.com/docs/en/sub-agents)). Abre una terminal **en la carpeta exacta del proyecto**, ejecuta `claude` y elige "Yes, I trust this folder". Si una carpeta superior ya tenía permiso, el aviso no sale; basta con haber abierto `claude` en la carpeta exacta (compruébalo con la prueba de abajo). Sin eso, los agentes funcionan igual, pero sin vigilantes, y nada te avisa.

**Prueba de 1 minuto:** crea `trabajo/prueba/ficha.md` copiando `plantillas/ficha.md` sin rellenar y pide a Claude que escriba `trabajo/prueba/articulo.md` con la frase "Cuesta 14 €". Si el vigilante está activo, lo bloquea ("la ficha no tiene la lista cerrada").

## Prueba automática

`tests/probar_comprobar.py` simula a un agente intentando saltarse cada regla y comprueba que el vigilante lo bloquea, y que lo correcto pasa. No necesita internet ni Claude. Son 34 comprobaciones:

```
python tests/probar_comprobar.py
```

## Prueba real con esta plantilla: renovar el DNI

El 8 de diciembre de 2026 se usó esta plantilla, tal como está aquí, con un tema cualquiera: "cuánto cuesta renovar el DNI en España y qué hace falta". Todo está en [`ejemplo-dni/`](ejemplo-dni/): la ficha, el artículo, el informe de cada paso y la lista de páginas abiertas (62 distintas, 106 aperturas).

- **Agentes:** 6 distintos en 9 intervenciones (SEO, verificador y escritor pasaron dos veces: la ronda única de correcciones). Unos 37 minutos.
- **Los vigilantes actuaron de verdad** (los bloqueos están en las conversaciones de los agentes):
  - al buscador le bloqueó una fuente con la dirección mal escrita (sin "www."), porque esa página no constaba como abierta; la corrigió;
  - al escritor le bloqueó un texto con una cifra (2025) que no estaba en la lista verificada;
  - al verificador le bloqueó escribir un archivo que no era la ficha;
  - el vigilante de terminar del buscador saltó una vez, con 8 datos del plan sin apuntar (lo prueba el archivo de control que deja), pero en la conversación del buscador no queda el mensaje, así que no se puede ver cómo reaccionó.
- **Páginas que no cargaron:** 22 de las 106 lecturas dieron error (sobre todo 403 en la web del Ministerio del Interior) o llegaron vacías. En esta prueba el vigilante todavía las daba por abiertas. Ninguna se usó como fuente (el buscador las marcó "No abierto: 403"), pero el código lo habría permitido. Se cerró después: ahora no cuentan como leídas. Pasando la ficha de esta prueba por la regla nueva, pasa entera.
- **El saboteador tumbó 3 datos.** Por ejemplo, un plazo que la ficha atribuía a un artículo del BOE que trata de sacar el DNI por primera vez, no de renovarlo.
- **Lista cerrada:** 21 datos verificados, 9 de una sola fuente y 8 no confirmados (entre ellos el teléfono de cita, porque dos fuentes oficiales dan números distintos).

**Revisión independiente:** después, otro agente que no vio la ficha comprobó contra las páginas oficiales los 12 datos del artículo con más riesgo: **10 correctos, 2 a medias y ninguno mal.** Los dos a medias son frases que dicen un poco más que su fuente (por ejemplo, "los mismos plazos de validez" donde la fuente dice "la misma validez"): justo lo que el código no puede ver y se le escapó al revisor del circuito. El artículo **no se ha corregido** después: está tal como lo dejó el circuito. La revisión está en [`ejemplo-dni/REVISION-INDEPENDIENTE.md`](ejemplo-dni/REVISION-INDEPENDIENTE.md).

## De dónde sale: un caso real

Este circuito es la versión general del que se usa para escribir los artículos de [textoyia.com](https://textoyia.com), una web en español sobre herramientas de IA para escribir. En [`ejemplo-real/`](ejemplo-real/) está un caso completo de esa web: el artículo "[Qué plan de Semrush necesitas](https://textoyia.com/escribir-con-ia/que-plan-de-semrush-necesito)" (1–2 de octubre de 2026), con el informe de cada agente.

Lo que muestra ese caso: **el saboteador tumbó el dato en el que se apoyaba todo el artículo**. Ninguna página de Semrush decía qué límites tenía cada plan nuevo, y el buscador lo había dado por bueno. También encontró una prueba gratuita de 14 días en una página oficial, cuando el buscador decía 7. El verificador cerró la lista con 19 datos verificados, 7 de una sola fuente y 17 no confirmados, y quitó la sección que dependía del dato tumbado.

En [`ejemplo-real/CIRCUITO-NUEVO.md`](ejemplo-real/CIRCUITO-NUEVO.md) está por qué se pasó a un agente por paso: el circuito anterior, con unos 42 agentes y rondas de revisión, gastaba entre 3 y 3,7 millones de tokens por artículo, no se cerraba nunca y aun así dejaba pasar errores.

En la web real, los agentes leen además documentos propios (estilo, SEO, registro de precios) y el código hace más comprobaciones. Esta plantilla se queda con el método.

## Quién hizo qué

El autor diseñó el circuito: los agentes, el orden, las dos fuentes, una pasada por agente y la lectura final. Claude propuso añadidos que el autor aceptó (qué cuenta como dos fuentes, el rastro de cada dato, la comprobación por código, el revisor ligero); están separados en `ejemplo-real/CIRCUITO-NUEVO.md`. El código y los textos de los agentes se escribieron con Claude.

Los agentes, el código y el ejemplo están en español.
