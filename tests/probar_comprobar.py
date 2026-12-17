"""
Prueba automática del programa de comprobación y del vigilante, sin internet y sin Claude.

    python tests/probar_comprobar.py

Crea una carpeta de trabajo temporal con una ficha y simula al agente intentando saltarse cada
regla (escribir sin lista cerrada, meter una cifra que no está en la lista, un dato con una sola
dirección, una negativa sin dónde se buscó…). Comprueba que cada intento se bloquea y que lo
correcto pasa.
"""

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8")  # la consola de Windows (cp1252) no tiene los símbolos ✓ y ✗

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
import comprobar  # noqa: E402

FICHA_BUENA = """# Ficha: prueba

## Plan

- **Datos que necesita:**
  1. Precio anual

## Datos verificados

- **[1] Precio anual**: 1.350,24 € al año, sin impuestos. Fuente 1: «1.350,24 €/year» ← https://ejemplo.com/precios (navegador, 01/10/2026). Fuente 2: «billed 1,350.24 € annually» ← https://ejemplo.com/ayuda (WebFetch, 01/10/2026). Coinciden: sí
- **[2] Prueba gratuita**: 7 días. Fuente 1: «7-day free trial» ← https://ejemplo.com/precios (navegador, 01/10/2026). Fuente 2: «trial lasts 7 days» ← https://ejemplo.com/terminos (WebFetch, 01/10/2026). Coinciden: sí
- **[3] Usuarios**: 5 por cuenta. Fuente 1: «up to 5 users» ← https://ejemplo.com/ayuda (WebFetch, 01/10/2026). Coinciden: una sola fuente (solo lo dice la ayuda)

## Negativas

- **[4] Sin plan gratis**: no tiene plan gratis en su página de precios. Buscado en: https://ejemplo.com/precios y búsqueda en el sitio (01/10/2026)

## Lo que NO se pudo confirmar

## Lista cerrada
01/10/2026 · 2 verificados · 1 de una sola fuente · 0 no confirmados
"""

resultados = []


def prueba(nombre, condicion):
    resultados.append((nombre, bool(condicion)))
    print(("✓ " if condicion else "✗ ") + nombre)


def ejecutar(orden, entrada):
    """Lanza el vigilante como lo lanza Claude Code. Devuelve (código de salida, JSON o None, stderr)."""
    env = dict(os.environ, CLAUDE_PROJECT_DIR=RAIZ_PRUEBA)
    r = subprocess.run([sys.executable, os.path.join(RAIZ, ".claude", "hooks", "vigilante.py")] + orden,
                       input=json.dumps(entrada).encode("utf-8"), capture_output=True, env=env)
    if r.returncode not in (0, 2):  # un vigilante que se rompe no devuelve nada y parecería que deja pasar
        raise SystemExit("el vigilante falló:\n" + r.stderr.decode("utf-8", "replace"))
    salida = r.stdout.decode("utf-8").strip()
    return r.returncode, (json.loads(salida) if salida else None), r.stderr.decode("utf-8")


def vigilante(evento, herramienta, ruta, contenido=None, orden=(), **extra):
    entrada = {"hook_event_name": evento, "tool_name": herramienta,
               "tool_input": dict({"file_path": ruta}, **extra)}
    if contenido is not None:
        entrada["tool_input"]["content"] = contenido
    codigo, salida, _ = ejecutar(list(orden), entrada)
    assert codigo == 0
    return salida


def denegado(r):
    return bool(r) and r.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"


def leida(url, codigo=200, tamano=20000, respuesta=True):
    """Simula que WebFetch abrió la página, con los campos de respuesta que guarda Claude Code."""
    entrada = {"hook_event_name": "PostToolUse", "tool_name": "WebFetch", "tool_input": {"url": url, "prompt": "…"}}
    if respuesta:
        entrada["tool_response"] = {"bytes": tamano, "code": codigo, "codeText": "", "result": "…", "url": url}
    ejecutar(["registrar-lectura"], entrada)


def terminar_buscador():
    codigo, _, error = ejecutar(["al-terminar-buscador"], {"hook_event_name": "SubagentStop"})
    return codigo, error


def escribir(ruta, texto):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with io.open(ruta, "w", encoding="utf-8") as f:
        f.write(texto)


# Una copia del proyecto en una carpeta temporal, para no tocar la de verdad
RAIZ_PRUEBA = tempfile.mkdtemp()
for f in ("comprobar.py", "config.json"):
    shutil.copy(os.path.join(RAIZ, f), RAIZ_PRUEBA)
tema = os.path.join(RAIZ_PRUEBA, "trabajo", "tema-prueba")
ficha = os.path.join(tema, "ficha.md")
articulo = os.path.join(tema, "articulo.md")
os.chdir(RAIZ_PRUEBA)
sys.modules.pop("comprobar", None)
sys.path.insert(0, RAIZ_PRUEBA)
import comprobar as c  # noqa: E402

try:
    # 1. La ficha buena pasa
    escribir(ficha, FICHA_BUENA)
    prueba("ficha correcta: sin fallos", c.comprobar_ficha(ficha) == [])

    # 2-5. Fichas mal hechas
    escribir(ficha, FICHA_BUENA.replace(" Fuente 2: «billed 1,350.24 € annually» ← https://ejemplo.com/ayuda (WebFetch, 01/10/2026).", ""))
    prueba("dato con una sola dirección y «Coinciden: sí»: fallo", any("dos direcciones" in f for f in c.comprobar_ficha(ficha)))
    escribir(ficha, FICHA_BUENA.replace("Buscado en: ", ""))
    prueba("negativa sin «Buscado en:»: fallo", any("Buscado en" in f for f in c.comprobar_ficha(ficha)))
    escribir(ficha, FICHA_BUENA.replace("«7-day free trial»", "7-day free trial").replace("«trial lasts 7 days»", "trial lasts 7 days"))
    prueba("dato sin cita literal: fallo", any("cita literal" in f for f in c.comprobar_ficha(ficha)))
    escribir(ficha, FICHA_BUENA.replace("## Datos verificados", "## Datos"))
    prueba("ficha sin «## Datos verificados»: fallo", c.comprobar_ficha(ficha) != [])

    # 6. Sin lista cerrada no se escribe (la plantilla tiene el título pero no la línea)
    escribir(ficha, FICHA_BUENA.replace("01/10/2026 · 2 verificados · 1 de una sola fuente · 0 no confirmados", "dd/mm/aaaa · N verificados"))
    r = vigilante("PreToolUse", "Write", articulo, "Cuesta 1.350,24 € al año.")
    prueba("escribir el texto sin lista cerrada: bloqueado",
           r and r["hookSpecificOutput"]["permissionDecision"] == "deny" and "lista cerrada" in r["hookSpecificOutput"]["permissionDecisionReason"])

    escribir(ficha, FICHA_BUENA)
    # 7. Texto correcto: las cifras están en la lista (con otro formato de miles y decimales)
    bueno = "Cuesta 1.350,24 € al año, con 7 días de prueba y hasta 5 usuarios. Consultado el 01/10/2026 en https://ejemplo.com/precios."
    prueba("texto con cifras de la lista: pasa", vigilante("PreToolUse", "Write", articulo, bueno) is None)

    # 8. Una cifra inventada
    r = vigilante("PreToolUse", "Write", articulo, "Cuesta 1.350,24 € al año y tiene 14 días de prueba.")
    prueba("texto con una cifra que no está en la lista (14): bloqueado",
           r and r["hookSpecificOutput"]["permissionDecision"] == "deny" and "14" in r["hookSpecificOutput"]["permissionDecisionReason"])

    # 9. Una cifra redondeada no es la de la lista
    r = vigilante("PreToolUse", "Write", articulo, "Cuesta unos 1.350 € al año.")
    prueba("cifra redondeada (1.350 en vez de 1.350,24): bloqueada", r is not None)

    # 10. Después de editar, el vigilante devuelve los fallos al agente
    escribir(articulo, "Cuesta 99 € al mes.")
    r = vigilante("PostToolUse", "Edit", articulo)
    prueba("edición que mete una cifra nueva: se le devuelve al agente", r and r.get("decision") == "block" and "99" in r["reason"])

    # 11. Una ficha mal editada también se avisa
    escribir(ficha, FICHA_BUENA.replace("Buscado en: ", ""))
    r = vigilante("PostToolUse", "Edit", ficha)
    prueba("ficha editada sin «Buscado en:»: se le devuelve al agente", r and r.get("decision") == "block")

    # 12. Fuera de la carpeta de trabajo, el vigilante no se mete
    fuera = os.path.join(RAIZ_PRUEBA, "notas", "articulo.md")
    prueba("fuera de la carpeta de trabajo: no actúa", vigilante("PreToolUse", "Write", fuera, "Cuesta 14 €.") is None)

    # 13. Las cifras libres del config se permiten
    cfg_ruta = os.path.join(RAIZ_PRUEBA, "config.json")
    with io.open(cfg_ruta, encoding="utf-8") as f:
        cfg = json.load(f)
    cfg["cifras_libres"] = [2027]
    with io.open(cfg_ruta, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False)
    escribir(ficha, FICHA_BUENA)
    prueba("cifra libre del config (2027): pasa", vigilante("PreToolUse", "Write", articulo, "En 2027 costará 1.350,24 €.") is None)

    # 14-17. Solo se citan páginas que se abrieron con WebFetch
    os.remove(ficha)
    r = vigilante("PreToolUse", "Write", ficha, FICHA_BUENA)
    prueba("ficha con fuentes que nadie abrió: bloqueada", denegado(r) and "ejemplo.com/precios" in r["hookSpecificOutput"]["permissionDecisionReason"])
    for url in ("https://ejemplo.com/precios", "https://ejemplo.com/ayuda/", "https://ejemplo.com/terminos#prueba"):
        leida(url)
    prueba("ficha con fuentes abiertas (aunque cambie la barra final o el #): pasa",
           vigilante("PreToolUse", "Write", ficha, FICHA_BUENA) is None)
    escribir(ficha, FICHA_BUENA)
    viejo = "Coinciden: una sola fuente (solo lo dice la ayuda)"
    r = vigilante("PreToolUse", "Edit", ficha, None, old_string=viejo,
                  new_string="Fuente 2: «5 users» ← https://otra-web.com/inventada (WebFetch, 01/10/2026). Coinciden: sí")
    prueba("editar la ficha para citar una página no abierta: bloqueado", denegado(r) and "otra-web.com" in r["hookSpecificOutput"]["permissionDecisionReason"])
    r = vigilante("PreToolUse", "Edit", ficha, None, old_string="1. Precio anual",
                  new_string="1. Precio anual (arriba en WebSearch: https://competidor.com/articulo)")
    prueba("una dirección en el plan (resultados del buscador): no se exige abrirla", r is None)

    # 18-23. Una página bloqueada, vacía o sin código no cuenta como abierta
    bloqueada = "Fuente 2: «5 users» ← https://bloqueada.com/ayuda (WebFetch, 01/10/2026). Coinciden: sí"
    leida("https://bloqueada.com/ayuda", codigo=403, tamano=0)
    r = vigilante("PreToolUse", "Edit", ficha, None, old_string=viejo, new_string=bloqueada)
    prueba("citar una página que dio 403: bloqueado y dice por qué",
           denegado(r) and "error 403" in r["hookSpecificOutput"]["permissionDecisionReason"])
    leida("https://vacia.com/ayuda", codigo=200, tamano=176)
    r = vigilante("PreToolUse", "Edit", ficha, None, old_string=viejo, new_string=bloqueada.replace("bloqueada.com", "vacia.com"))
    prueba("citar una página que llegó casi vacía: bloqueado",
           denegado(r) and "casi vacía" in r["hookSpecificOutput"]["permissionDecisionReason"])
    leida("https://sincodigo.com/ayuda", respuesta=False)
    r = vigilante("PreToolUse", "Edit", ficha, None, old_string=viejo, new_string=bloqueada.replace("bloqueada.com", "sincodigo.com"))
    prueba("si la respuesta no dice si cargó: no se da por leída", denegado(r))
    leida("https://bloqueada.com/ayuda", codigo=200)
    r = vigilante("PreToolUse", "Edit", ficha, None, old_string=viejo, new_string=bloqueada)
    prueba("la misma página, si al reintentar carga: pasa", r is None)
    nota = viejo + " (la página https://vacia.com/ayuda no cargó: casi vacía)"
    r = vigilante("PreToolUse", "Edit", ficha, None, old_string=viejo, new_string=nota)
    prueba("avisar en una nota de que una página no cargó (sin usarla de fuente): pasa", r is None)
    r = vigilante("PreToolUse", "Edit", ficha, None, old_string=viejo, new_string=nota.replace("vacia.com", "nunca-abierta.com"))
    prueba("mencionar una página que nadie intentó abrir: bloqueado",
           denegado(r) and "nadie la ha abierto" in r["hookSpecificOutput"]["permissionDecisionReason"])

    # 24-28. Un agente que da vueltas a la misma página se corta
    def abrir(url, pregunta, agente="buscador-1", offset=None):
        entrada = {"url": url, "prompt": pregunta}
        if offset is not None:
            entrada["offset"] = offset
        _, r, _ = ejecutar(["vigilar-lectura"], {"hook_event_name": "PreToolUse", "tool_name": "WebFetch",
                                                 "agent_id": agente, "tool_input": entrada})
        return r
    ley = "https://ley.es/norma"
    primeras = [abrir(ley, "¿Cuánto cuesta?"), abrir(ley, "¿Cuánto cuesta?")]
    r = abrir(ley, "¿Cuánto cuesta?")
    prueba("la misma página con la misma pregunta: 2 pasan, la 3.ª se corta",
           primeras == [None, None] and denegado(r) and "bucle" in r["hookSpecificOutput"]["permissionDecisionReason"])
    ley = "https://ley.es/otra-norma"
    seguidas = [abrir(ley, "Pregunta %d" % i) for i in range(1, 7)]
    r = abrir(ley, "Pregunta 7")
    prueba("6 preguntas distintas a la misma página: pasan; la 7.ª se corta",
           seguidas == [None] * 6 and denegado(r) and "preguntas" in r["hookSpecificOutput"]["permissionDecisionReason"])
    prueba("leer la misma página larga por partes (offset): no cuenta", abrir(ley, "Pregunta 7", offset=50000) is None)
    prueba("la misma página por partes, repitiendo el mismo trozo 3 veces: se corta",
           abrir(ley, "Pregunta 7", offset=50000) is None and denegado(abrir(ley, "Pregunta 7", offset=50000)))
    prueba("otro agente puede abrir esa página: la cuenta es por agente", abrir(ley, "¿Cuánto cuesta?", agente="verificador-1") is None)

    # 29-31. Cada agente escribe solo en su archivo
    r = vigilante("PreToolUse", "Write", articulo, "x", orden=("solo-escribe", "ficha.md"))
    prueba("el buscador intenta escribir el texto: bloqueado", denegado(r))
    prueba("el buscador escribe la ficha: pasa", vigilante("PreToolUse", "Write", ficha, "x", orden=("solo-escribe", "ficha.md")) is None)
    r = vigilante("PreToolUse", "Write", os.path.join(RAIZ_PRUEBA, "ficha.md"), "x", orden=("solo-escribe", "ficha.md"))
    prueba("una ficha.md fuera de la carpeta de trabajo: bloqueada", denegado(r))

    # 32-34. El buscador no termina con datos del plan sin apuntar
    plan5 = FICHA_BUENA.replace("  1. Precio anual", "  1. Precio anual\n  2. Prueba\n  3. Usuarios\n  4. Plan gratis\n  5. Idiomas")
    escribir(ficha, plan5)
    codigo, error = terminar_buscador()
    prueba("el buscador intenta terminar sin el dato [5]: no le deja", codigo == 2 and "[5]" in error)
    terminar_buscador()
    codigo, _ = terminar_buscador()
    prueba("al tercer intento sin avanzar le deja terminar y lo apunta para revisar",
           codigo == 0 and os.path.exists(os.path.join(tema, "REVISAR-buscador.txt")))
    escribir(ficha, plan5.replace("## Lo que NO se pudo confirmar", "## Lo que NO se pudo confirmar\n\n- **[5] Idiomas**: no aparece. Buscado en: la ayuda (01/10/2026)"))
    codigo, _ = terminar_buscador()
    prueba("con todos los datos apuntados (también en «no confirmado»): termina", codigo == 0)
finally:
    os.chdir(RAIZ)
    shutil.rmtree(RAIZ_PRUEBA, ignore_errors=True)

bien = sum(1 for _, ok in resultados if ok)
print("\n%d de %d comprobaciones correctas" % (bien, len(resultados)))
sys.exit(0 if bien == len(resultados) else 1)
