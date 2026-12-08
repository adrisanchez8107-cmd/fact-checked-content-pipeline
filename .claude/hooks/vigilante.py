"""
Vigilante: los hooks de Claude Code de este circuito. Un solo programa con varias órdenes.

Desde .claude/settings.json (valen para todos los agentes):
  (sin orden), PreToolUse Write|Edit
      · articulo.md: lo bloquea si la ficha no tiene la lista cerrada o si el texto trae una cifra
        que no está en la lista verificada.
      · ficha.md: en «Datos verificados», «Fallos del buscador» y «Negativas», lo bloquea si una
        fuente («cita» ← dirección) no cargó bien (no está en trabajo/paginas-abiertas.txt), o si
        se menciona una dirección que nadie intentó abrir (tampoco está en paginas-fallidas.txt).
  (sin orden), PostToolUse Write|Edit
      · Después de guardar articulo.md o ficha.md, le devuelve al agente los fallos que queden.
  registrar-lectura, PostToolUse WebFetch
      · Apunta cada página que cargó de verdad en trabajo/paginas-abiertas.txt, con su fecha.
      · Si respondió con error (403 prohibido, 404 no existe…) o llegó casi vacía (menos de
        BYTES_MINIMOS), NO cuenta como abierta: va a trabajo/paginas-fallidas.txt con el motivo.
        Si la respuesta no trae el código, tampoco cuenta: ante la duda, no se da por leída.
  vigilar-lectura, PreToolUse WebFetch
      · Corta los bucles, por agente: la misma página con la misma pregunta, 2 veces como mucho;
        la misma página, 6 preguntas como mucho (leer una página larga por partes con offset no cuenta).

Desde la cabecera de cada agente (solo valen para ese agente):
  solo-escribe <archivo>, PreToolUse Write|Edit
      · Bloquea escribir en cualquier archivo que no sea <archivo> dentro de la carpeta de trabajo.
  al-terminar-buscador, Stop
      · No deja terminar al buscador si algún dato de «Datos que necesita» no aparece en ninguna
        sección de la ficha. A los 3 intentos seguidos sin avanzar le deja terminar, para que no
        se quede en bucle, y lo apunta.

Lee el JSON del hook por la entrada estándar.
"""

import datetime
import glob
import io
import json
import os
import re
import sys

RAIZ = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RAIZ)
import comprobar  # noqa: E402

TRABAJO = os.path.join(RAIZ, comprobar.config().get("carpeta_trabajo", "trabajo"))
LECTURAS = os.path.join(TRABAJO, "paginas-abiertas.txt")
FALLIDAS = os.path.join(TRABAJO, "paginas-fallidas.txt")
BYTES_MINIMOS = 500  # en la prueba del DNI la página buena más pequeña pesaba 6.638 y la vacía, 176
CUENTAS_LECTURA = os.path.join(TRABAJO, ".lecturas-por-agente.json")
MAXIMO_REPETIDA = 2           # la misma página con la misma pregunta: la 2.ª es un reintento; la 3.ª, un bucle
MAXIMO_PREGUNTAS_PAGINA = 6   # en la prueba del DNI, el máximo de un agente en una página fueron 4
FUENTE = re.compile(r"←\s*(https?://[^\s)»>\]]+)")  # «cita» ← dirección: el formato de fila de la ficha
SECCIONES_CON_FUENTES = ("Datos verificados", "Fallos del buscador", "Negativas")
MAXIMO_INTENTOS = 3


def dentro_de_trabajo(ruta):
    ruta = os.path.normcase(os.path.abspath(ruta))
    return ruta.startswith(os.path.normcase(os.path.abspath(TRABAJO)) + os.sep)


def normalizar_url(url):
    url = url.split("#")[0].rstrip(".,;:")
    return url.rstrip("/").lower()


def abiertas():
    if not os.path.exists(LECTURAS):
        return set()
    with io.open(LECTURAS, encoding="utf-8") as f:
        return {normalizar_url(l.split("\t")[-1].strip()) for l in f if l.strip()}


def fallidas():
    """{dirección normalizada: motivo} de las páginas que no cargaron."""
    if not os.path.exists(FALLIDAS):
        return {}
    motivos = {}
    with io.open(FALLIDAS, encoding="utf-8") as f:
        for l in f:
            partes = l.rstrip("\n").split("\t")
            if len(partes) >= 3:
                motivos[normalizar_url(partes[2])] = partes[1]
    return motivos


def resumen(fallos, maximo=15):
    lineas = fallos[:maximo]
    if len(fallos) > maximo:
        lineas.append("… y %d más" % (len(fallos) - maximo))
    return "\n".join(lineas)


def denegar(motivo):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": "deny",
                                             "permissionDecisionReason": motivo}}, ensure_ascii=False))


def contenido_nuevo(herramienta, entrada, ruta):
    """El archivo entero tal como quedaría después de Write o Edit."""
    if herramienta == "Write":
        return entrada.get("content", "")
    actual = comprobar.leer(ruta) if os.path.exists(ruta) else ""
    viejo, nuevo = entrada.get("old_string", ""), entrada.get("new_string", "")
    if entrada.get("replace_all"):
        return actual.replace(viejo, nuevo)
    return actual.replace(viejo, nuevo, 1)


def urls_no_abiertas(texto_ficha):
    """Direcciones que no valen, con su motivo.
    · Una fuente («cita» ← dirección) tiene que haber cargado bien.
    · Cualquier otra dirección (una nota, un «Buscado en:») basta con que se haya intentado abrir,
      aunque no cargara: así se puede avisar de que una página no cargó, pero no inventar direcciones."""
    leidas, motivos = abiertas(), fallidas()
    faltan = []
    for titulo in SECCIONES_CON_FUENTES:
        texto = comprobar.seccion(texto_ficha, titulo) or ""
        fuentes = {normalizar_url(u) for u in FUENTE.findall(texto)}
        for url in comprobar.URL.findall(texto):
            n = normalizar_url(url)
            if n in leidas or (n in motivos and n not in fuentes):
                continue
            linea = url + ("  ← no cargó: " + motivos[n] if n in motivos else "  ← nadie la ha abierto")
            if linea not in faltan:
                faltan.append(linea)
    return faltan


# ---------- órdenes ----------

def general(datos):
    evento = datos.get("hook_event_name")
    herramienta = datos.get("tool_name")
    entrada = datos.get("tool_input") or {}
    ruta = entrada.get("file_path") or ""
    nombre = os.path.basename(ruta)
    if not ruta or not dentro_de_trabajo(ruta) or nombre not in ("articulo.md", "ficha.md"):
        return 0

    if evento == "PreToolUse":
        nuevo = contenido_nuevo(herramienta, entrada, ruta)
        if nombre == "articulo.md":
            fallos = comprobar.comprobar_texto(ruta, nuevo)
            if fallos:
                denegar("BLOQUEADO. Lo que no está en la lista verificada no se afirma:\n" + resumen(fallos))
        else:
            faltan = urls_no_abiertas(nuevo)
            if faltan:
                denegar("BLOQUEADO. Solo puedes poner como fuente («cita» ← dirección) páginas que se han "
                        "abierto con WebFetch y han cargado; y solo puedes mencionar páginas que se han "
                        "intentado abrir. No vale ninguna de estas:\n" + resumen(faltan)
                        + "\nSi una página está bloqueada o vacía, busca el mismo dato en otra página oficial "
                          "que sí cargue. Si no la hay, el dato va a «## Lo que NO se pudo confirmar», "
                          "diciendo qué página no cargó y por qué.")
        return 0

    if evento == "PostToolUse":
        fallos = comprobar.comprobar_texto(ruta) if nombre == "articulo.md" else comprobar.comprobar_ficha(ruta)
        if fallos:
            print(json.dumps({"decision": "block",
                              "reason": "El vigilante ha encontrado esto en " + nombre + ":\n" + resumen(fallos)},
                             ensure_ascii=False))
    return 0


def motivo_de_fallo(respuesta):
    """None si la página cargó; si no, por qué no cuenta como leída."""
    if not isinstance(respuesta, dict) or not isinstance(respuesta.get("code"), int):
        return "la respuesta no dice si cargó (sin código)"
    codigo = respuesta["code"]
    if not 200 <= codigo < 300:
        return ("error %d %s" % (codigo, respuesta.get("codeText") or "")).strip()
    tamano = respuesta.get("bytes")
    if isinstance(tamano, int) and tamano < BYTES_MINIMOS:
        return "casi vacía (%d bytes)" % tamano
    return None


def registrar_lectura(datos):
    url = (datos.get("tool_input") or {}).get("url")
    if not url:
        return 0
    os.makedirs(TRABAJO, exist_ok=True)
    fecha = datetime.date.today().strftime("%d/%m/%Y")
    motivo = motivo_de_fallo(datos.get("tool_response"))
    if motivo:
        with io.open(FALLIDAS, "a", encoding="utf-8") as f:
            f.write(fecha + "\t" + motivo + "\t" + url + "\n")
    else:
        with io.open(LECTURAS, "a", encoding="utf-8") as f:
            f.write(fecha + "\t" + url + "\n")
    return 0


def vigilar_lectura(datos):
    """Antes de cada WebFetch: corta a un agente que da vueltas a la misma página.
    Cuenta por agente (agent_id; el agente principal no lo trae y cuenta como «principal»)."""
    entrada = datos.get("tool_input") or {}
    url = entrada.get("url")
    if not url:
        return 0
    agente = datos.get("agent_id") or "principal"
    pagina = normalizar_url(url)
    offset = entrada.get("offset") or 0
    llamada = json.dumps([offset, (entrada.get("prompt") or "").strip()], ensure_ascii=False)
    os.makedirs(TRABAJO, exist_ok=True)
    cuentas = json.loads(comprobar.leer(CUENTAS_LECTURA)) if os.path.exists(CUENTAS_LECTURA) else {}
    datos_pagina = cuentas.setdefault(agente, {}).setdefault(pagina, {"preguntas": 0, "llamadas": {}})
    repetida = datos_pagina["llamadas"].get(llamada, 0)
    if repetida >= MAXIMO_REPETIDA:
        denegar("BLOQUEADO. Ya has abierto esta página %d veces con la misma pregunta: %s\n"
                "Es un bucle. Si no carga, busca el dato en otra página oficial; si no lo encuentras, "
                "apúntalo en «## Lo que NO se pudo confirmar» con dónde lo buscaste, y sigue." % (repetida, url))
        return 0
    if offset == 0 and datos_pagina["preguntas"] >= MAXIMO_PREGUNTAS_PAGINA:
        denegar("BLOQUEADO. Ya le has hecho %d preguntas a esta página: %s\n"
                "Lo que no hayas sacado de ella no está ahí. Busca el dato en otra página oficial o "
                "apúntalo en «## Lo que NO se pudo confirmar», y sigue. (Para leer una página larga "
                "por partes usa offset: eso no cuenta.)" % (datos_pagina["preguntas"], url))
        return 0
    datos_pagina["llamadas"][llamada] = repetida + 1
    if offset == 0:
        datos_pagina["preguntas"] += 1
    with io.open(CUENTAS_LECTURA, "w", encoding="utf-8") as f:
        json.dump(cuentas, f, ensure_ascii=False)
    return 0


def solo_escribe(datos, permitido):
    ruta = (datos.get("tool_input") or {}).get("file_path") or ""
    if not (dentro_de_trabajo(ruta) and os.path.basename(ruta) == permitido):
        denegar("BLOQUEADO. Este agente solo puede escribir en " + permitido
                + " dentro de la carpeta de trabajo. Has intentado: " + ruta)
    return 0


def datos_del_plan(ficha):
    plan = comprobar.seccion(ficha, "Plan") or ""
    m = re.search(r"Datos que necesita.*?$(.*)", plan, re.M | re.S)
    return [n for n in re.findall(r"^\s*(\d+)\.\s+\S", m.group(1) if m else "", re.M)]


def al_terminar_buscador(datos):
    fichas = glob.glob(os.path.join(TRABAJO, "*", "ficha.md"))
    if not fichas:
        return 0
    ruta = max(fichas, key=os.path.getmtime)  # la ficha en la que está trabajando
    ficha = comprobar.leer(ruta)
    resto = ficha.replace(comprobar.seccion(ficha, "Plan") or "", "")
    faltan = [n for n in datos_del_plan(ficha) if "[" + n + "]" not in resto]
    intentos_ruta = os.path.join(os.path.dirname(ruta), ".intentos-buscador.json")
    if not faltan:
        if os.path.exists(intentos_ruta):
            os.remove(intentos_ruta)
        return 0
    previo = json.loads(comprobar.leer(intentos_ruta)) if os.path.exists(intentos_ruta) else {"intentos": 0, "faltan": []}
    intentos = previo["intentos"] + 1 if previo["faltan"] == faltan else 1
    if intentos >= MAXIMO_INTENTOS:
        with io.open(os.path.join(os.path.dirname(ruta), "REVISAR-buscador.txt"), "w", encoding="utf-8") as f:
            f.write("El buscador terminó sin apuntar estos datos del plan, tras %d intentos sin avanzar: %s\n"
                    % (intentos, ", ".join("[" + n + "]" for n in faltan)))
        os.remove(intentos_ruta) if os.path.exists(intentos_ruta) else None
        return 0
    with io.open(intentos_ruta, "w", encoding="utf-8") as f:
        json.dump({"intentos": intentos, "faltan": faltan}, f)
    sys.stderr.write("Todavía no puedes terminar. Estos datos de «Datos que necesita» no están en ninguna "
                     "sección de la ficha: " + ", ".join("[" + n + "]" for n in faltan)
                     + ". Búscalos; si no los encuentras, apúntalos en «## Lo que NO se pudo confirmar» "
                       "con dónde los buscaste.")
    return 2


def main(argv):
    datos = json.load(io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8"))
    orden = argv[1] if len(argv) > 1 else ""
    if orden == "registrar-lectura":
        return registrar_lectura(datos)
    if orden == "vigilar-lectura":
        return vigilar_lectura(datos)
    if orden == "solo-escribe" and len(argv) > 2:
        return solo_escribe(datos, argv[2])
    if orden == "al-terminar-buscador":
        return al_terminar_buscador(datos)
    return general(datos)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
