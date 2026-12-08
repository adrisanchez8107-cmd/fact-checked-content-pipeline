# Circuito nuevo (apuntado el 30/9/2026)

**Estado: implantado el 1/10/2026** en `METODO.md` §2.1 (con la tabla de equivalencias) y §4, la
skill `articulo` y los agentes de `.claude/agents/` (`buscador`, `seo`, `saboteador`,
`verificador`, `escritor` y `revisor`; `pasada` e `investigador` retirados). El circuito viejo,
en `historico/2026-09-30-circuito-viejo/`. **Pendiente**: la revisión dirigida (las cinco
preguntas) y la prueba con la 24. Este documento queda como la decisión y su porqué; la regla
está en `METODO.md`

## Por qué se cambia

El piloto midió el circuito actual (16, 18, 19 y 28, `lotes/2026-09/`):

- Entre 3 y 3,7 M de tokens por artículo, con unos 42 agentes
- No cierra: cada revisión encuentra algo nuevo (rondas de diff de la 16: 18, 13, 17 y 12
  cambios; ataques completos a la ficha de la 19: 2, 1, 1 y 1 «grave», cada vez en otro sitio)
- Aun así deja pasar errores: el cierre de la 16 encontró un grave en la caja de respuesta y el
  de la 18, tres

Decisión del autor: **hay que quitar agentes.**

## El circuito, tal como lo definió el autor

Cuatro agentes, cada uno pasa una vez y todos cumplen sus documentos `.md`.

1. **Buscador.** Busca la información en la web y **siempre en dos fuentes** para contrastar. Si
   las dos dicen lo mismo, el dato es correcto y lo usa. Si no dicen lo mismo, hay un fallo y lo
   apunta como fallo
2. **Saboteador.** Interroga al buscador por cada dato: de dónde sacó esa información, por qué,
   cómo lo hizo, dónde está, por qué son iguales las dos fuentes. Lo que pasa el interrogatorio
   queda dado por bueno. Lo que el saboteador encuentra es un **hueco**
3. **Verificador.** Estudia los fallos que apuntó el buscador y los huecos del saboteador.
   Separa los que son falsos y arregla los que son de verdad: para arreglar un fallo busca en más
   fuentes hasta encontrar la información igual en varios sitios
4. **Escritor.** Escribe con sus reglas, sin más misterio

## Lo que añade Claude (el autor pidió apuntarlo con el método, 30/9/2026)

El autor preguntó «¿qué más harías?» y mandó apuntar el método con estos añadidos.

1. **Qué cuenta como «dos fuentes».** Dos webs que coinciden pueden copiarse el dato viejo una
   a otra:
   - Precios, planes y límites: solo el fabricante. La segunda fuente es otra página suya
     (ayuda, condiciones) o una segunda lectura independiente de la misma tabla con el navegador
   - Lo legal: el texto oficial (EUR-Lex, BOE, Boletín de las Cortes) y una segunda página
     oficial
   - Opiniones de usuarios: dos plataformas distintas
   - Si solo existe una fuente, el dato entra marcado «una sola fuente», no como confirmado
2. **Un paso corto antes del buscador**: la búsqueda, el tipo de artículo y la lista de los
   15-25 datos que el artículo va a afirmar, para que el buscador traiga solo eso. Aquí entra el
   SEO (`SEO.md`)
3. **El buscador deja rastro de cada dato**: una fila con la cita literal, la dirección, la
   fecha y cómo lo leyó. Es lo que interroga el saboteador
4. **Comprobación por script después de escribir, sin tokens**: toda cifra, precio y negativa
   del artículo tiene que estar en la lista verificada (`comprobar.py` ya hace buena parte)
5. **Nada de vueltas**: cada agente pasa una vez. Lo que el verificador no confirme en varias
   fuentes sale del artículo o va como «no confirmado»; no hay otra ronda
6. **Un documento corto por agente**, de una o dos páginas, en vez de trozos de `METODO.md`

7. **Un revisor ligero después del escritor, una sola vez**, que mira dos cosas: (a) si el texto
   dice algo que no está en la lista verificada o lo dice más fuerte que la fuente; y (b) el
   artículo contra `LISTA-DE-SALIDA.md`, que resume lo que piden `SEO.md`, `ESTRUCTURA.md` y
   `ESTILO.md`. El escritor aplica una vez y no hay más rondas

**Quién mira cada documento** (el autor, 30/9/2026: el SEO es lo primero y tiene que tener quien
lo compruebe; en el circuito viejo lo hacía el revisor de forma, que desaparece):

| Documento | Lo lee y lo aplica | Lo comprueba después |
|---|---|---|
| `SEO.md` | El paso de SEO (búsqueda, tipo y estructura) y el escritor | El revisor ligero (b), `comprobar.py` en lo programado, y el autor al leer |
| `ESTRUCTURA.md` y `plantillas/tipos/` | El escritor | El revisor ligero (b) y `comprobar.py` |
| `ESTILO.md` | El escritor | El revisor ligero (b) y `comprobar.py` |
| Los datos (la lista verificada) | Buscador, saboteador y verificador | El revisor ligero (a) y `comprobar.py` (toda cifra del texto, en la lista) |

El saboteador del circuito nuevo solo interroga los datos del buscador: no mira SEO, estructura
ni estilo.

**El SEO revisa el artículo escrito** (decisión del autor, 1/10/2026: «yo no puedo captar un error
de SEO al leer»): el agente de SEO, en modo revisión, una pasada a la vez que el revisor, comprueba
que el artículo cumple su plan y `SEO.md`. Lo que encuentre lo aplica el escritor junto con lo del
revisor. Unos 50-80 mil tokens por artículo. El autor solo lee el texto.

**Quién arregla lo que encuentra el revisor ligero** (el autor, 30/9/2026): el escritor, una sola
vez.

- **SEO, estructura o estilo** (un título largo, una sección fuera de orden, un párrafo largo):
  lo corrige el escritor directamente
- **Un dato mal, o dicho más fuerte que la fuente**: lo corrige el escritor con lo que ya está en
  la lista verificada. Si el arreglo necesita un dato que no está en la lista, antes pasa por el
  verificador, que lo busca en varias fuentes; si no lo confirma, la frase sale del artículo o va
  como no confirmada

**El hueco que queda, sabido y aceptado:** después de ese arreglo ningún agente vuelve a revisar.
Lo comprueban `comprobar.py` (que vuelve a pasar solo, sin tokens) y el autor al leer. Es lo que
corta las rondas sin fin del circuito viejo; a cambio, un arreglo mal hecho por el escritor solo
lo ven el script o el autor.

Estimación sin medir: 5 o 6 agentes y entre 0,6 y 0,9 M por artículo.

## Los huecos del circuito nuevo, repasados fase a fase (1/10/2026)

Repaso de lo que cubría cada pieza del circuito viejo y quién lo cubre en el nuevo. Anotado por
orden del autor. Dos puntos son decisión suya (5 y 11).

**Al generar un artículo**

1. **La comprobación previa en `google.es` y la señal de demanda** (filtro de demanda, decisión
   del 28/9/2026). Antes: el investigador en modo criba. Ahora: **el buscador en modo criba**,
   antes del SEO (así quedó implantado el 1/10: el SEO no tiene navegador), desde el Chrome del autor, un agente cada vez y solo para Google (`FALLOS.md` M18 y
   M21)
2. **Pisar otra página y los enlaces entrantes y salientes.** Antes y ahora: **el paso de SEO**
3. **Las negativas** («no tiene plan gratis»): dos fuentes no prueban que algo no exista. **El
   buscador** escribe «Buscado en:» con las páginas que miró; `comprobar.py` ya bloquea la
   negativa sin esa línea (`FALLOS.md` M13)
4. **Un dato con el mismo valor en toda la web.** Antes: el revisor de forma y el saboteador, que
   cotejaban con la web. Ahora: **el verificador** busca cada dato en `web/`, en `borradores/` y
   en `PRECIOS.md`; si choca, dice cuál está bien según la fuente y la otra página se apunta para
   corregir (nunca se alinea con la equivocada, `FALLOS.md` M9)
5. **Los artículos legales** (`METODO.md` §1.6). Antes: saboteador y Grok al generar, y el
   semáforo en ámbar. **Decidido por el autor el 1/10/2026: un saboteador más en los legales**, sobre
   el artículo escrito, una pasada (`METODO.md` §4.9). El ámbar por defecto se queda
6. **La prueba propia** (un plan gratis sin cuenta) **y las opiniones de usuarios**: **el
   buscador**; las opiniones, siempre de dos plataformas
7. **Tope de coste por artículo**: se fija con la prueba (primera referencia, 0,6-0,9 M). Si un
   artículo se pasa, no hay otra ronda: sale con lo comprobado, lo no confirmado marcado arriba, y
   lo lee el autor
8. **Las madres** (casi sin datos propios): paso de SEO, escritor, revisor ligero y script; sin
   buscador, saboteador ni verificador si no afirman datos

**Al publicar y después**

9. **El día de publicar.** Antes: el investigador en modo publicar, el vigía de precios y un
   saboteador por artículo sobre la rama. Ahora: los **precios**, releídos ese día por el agente
   de precios (`precios.md`, que se queda); **lo legal y lo de `VIGILANCIA.md`**, releído por el
   verificador; `sincronizar.py` y `comprobar.py` sin bloqueantes; **un saboteador por artículo sobre la versión de
   la rama, una sola pasada** (lo exige `guarda_push.py`; decisión del autor del 1/10/2026, abajo). La rama,
   la guarda del push, la fila de «Subidas» y el «sube» del autor, como hasta ahora
10. **Los cambios que pidel autor al leer.** Los aplica el escritor; si tocan un dato, antes el
    verificador. Sin más revisión que `comprobar.py` y su relectura
11. **Grok** (`contraste_grok.py`). **Decidido por el autor el 1/10/2026: Grok se queda y lo hace
    él.** Dónde: en lo legal, como hasta ahora, después del verificador y antes del escritor.
    Cómo: el orquestador corre `python contraste_grok.py fichas/NN-nombre.md`, que sin la clave
    de xAI imprime el prompt; el autor lo pega en Grok y trae la respuesta, que se guarda con
    `--respuesta`; lo que diga Grok pasa al verificador, que abre la fuente de cada punto. Nada
    de Grok entra sin abrir la fuente (`FALLOS.md` M5). **Lo que supone:** ese artículo espera a
    que el autor haga el paso; mientras, se puede escribir otro

**Técnico**

12. **Los scripts leen la ficha por sus títulos.** `comprobar.py`, `contraste_grok.py`, el hook
    `.claude/hooks/pasada0.py` y `prueba_humo.py` buscan «## Datos verificados», «## Negativas»
    y «Buscado en:» (comprobado en el código el 1/10/2026). La lista del buscador conserva esos
    títulos y ese formato; si no, los scripts dejan de comprobar sin avisar

**Choque encontrado en el segundo repaso (1/10/2026), decidido por el autor el mismo día (opción 1):** `guarda_push.py`
**bloquea la subida de una página nueva si no hay un saboteador sobre la versión exacta que sube**
(un `lotes/AAAA-MM/NN-sab*.md` con «Commit: <hash>» en la cabecera; informe 62, PR-04). El punto 9
de arriba dice «sin saboteador» el día de publicar: tal como está, la guarda pararía la subida.
**Decisión: el día de publicar lleva un saboteador por artículo sobre la versión de la rama, una
sola pasada y sin rondas** (unos 0,1-0,15 M por artículo). La guarda no se toca. Lo que encuentre
lo arregla el escritor una vez; si toca un dato, antes el verificador.

**Código que nombra a los agentes viejos**, a cambiar al implantar (no se ha tocado):
`comprobar.py` (9 mensajes que dicen «lo mira la pasada D» o el revisor que corresponda),
`guarda_push.py` (la comprobación del saboteador de arriba y sus comentarios) y
`generar_agente_seo.py` (construye `.claude/agents/seo.md`, que cambia de papel).

**Siguen con su dueño y no cambian:** la ronda de precios de los lunes (`RONDA-PRECIOS.md` y su
agente), `VIGILANCIA.md`, `REGISTRO.md` y la constancia, el fichero de lote, la guarda del push.

**Límite de este repaso:** es sistemático, fase a fase, pero no es una prueba. Un revisor puede
encontrar otro hueco; la prueba con un artículo sigue haciendo falta.

## Lo que no cambia

Al implantarlo, las menciones sueltas a los agentes viejos dentro de esos documentos («lo mira
la pasada D», «el revisor de forma») se cambian por el agente nuevo que lo mira, sin tocar la
regla.


Las reglas de escritura, SEO y estilo (`ESTILO.md`, `SEO.md`, `ESTRUCTURA.md`), los scripts
(`comprobar.py`, `sincronizar.py`, la guarda del push), las plantillas de `plantillas/tipos/`,
`CLAUDE.md`, y que el autor lee cada artículo entero antes de decir «sube».

## Lo que falta para usarlo

- ✅ Implantado el 1/10/2026 (`METODO.md` §4, la skill, `.claude/agents/`, `plantilla/`) y revisado
  dos veces ese día
- Probarlo con la 24 (autorizada por el autor) y medir el coste; el coste de referencia, con el
  primer tema sin datos previos
