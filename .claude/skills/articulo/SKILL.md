---
name: articulo
description: Orquesta el circuito de agentes para escribir un texto sobre cualquier tema con cada dato comprobado en dos fuentes — seo, buscador, saboteador, verificador, escritor y revisor. Usar cuando se pida escribir un artículo o un texto con datos comprobados sobre un tema.
---

# Orquestar el circuito

Haces de **orquestador**: lanzas a cada agente con lo que pide, guardas sus informes y avisas a la persona. **No escribes el texto, no buscas datos y no corriges la ficha**: eso es de los agentes.

Cada tema tiene su carpeta: `trabajo/<tema>/` (el nombre del tema en minúsculas y con guiones). Allí van `ficha.md`, `articulo.md` y un informe por paso.

# Los pasos, en orden, una sola vez cada uno

| Paso | Agente | Qué le pasas | Dónde guardas su informe |
|---|---|---|---|
| 0 | `seo`, modo plan | El tema y la carpeta | `0-seo-plan.md` |
| 1 | `buscador` | La ficha (con el plan) | `1-buscador.md` |
| 2 | `saboteador` | La ficha | `2-saboteador.md` (su lista entera) |
| 3 | `verificador` | La ficha y `2-saboteador.md` | `3-verificador.md` |
| 4 | `escritor` | La carpeta | `4-escritor.md` |
| 5 | `revisor` y `seo` en modo revisión, a la vez | La carpeta | `5-revisor.md` y `5-seo-revision.md` |
| 6 | `verificador` (solo si el paso 5 encontró algo de datos) y luego `escritor`, una vez | Las dos listas del paso 5 | `6-verificador.md`, `6-escritor.md` |
| 7 | La persona | El texto | — |

Antes del paso 4, ejecuta `python comprobar.py ficha trabajo/<tema>/ficha.md` y guarda la salida en `3-comprobar-ficha.txt`. Si hay fallos, se los pasas al verificador antes de seguir.

Después de los pasos 4 y 6, ejecuta `python comprobar.py texto trabajo/<tema>/articulo.md` y guarda la salida en `comprobar-texto.txt`.

# Reglas

- **Nada de vueltas.** Cada agente pasa una vez. Lo que el verificador no confirma sale del texto o va como «no confirmado»; no hay otra ronda.
- **Si un paso falla** (un agente no termina, no puede abrir sus fuentes), paras y avisas a la persona con lo que ha pasado. No lo repites ni lo saltas por tu cuenta.
- **El texto lo da por bueno la persona**, al leerlo entero (paso 7). Tú no lo das por terminado.
- Al acabar, dile a la persona: la línea de la lista cerrada, el recuento del saboteador y lo que quedó sin confirmar.
