"""
Comprobaciones por código, sin IA.

    python comprobar.py ficha trabajo/<tema>/ficha.md
    python comprobar.py texto trabajo/<tema>/articulo.md

ficha: que cada dato de «## Datos verificados» tenga dos fuentes con su dirección y su fecha
       (o diga «Coinciden: una sola fuente»), y que cada negativa diga dónde se buscó.
texto: que la ficha de la misma carpeta tenga la lista cerrada, y que toda cifra del texto
       esté en «## Datos verificados» o en «## Negativas». Lo que no está en la lista no se afirma.

Sale con 0 si todo está bien y con 1 si hay fallos (uno por línea).
"""

import io
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))

URL = re.compile(r"https?://[^\s)»>\]]+")
FECHA = re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b")
LISTA_CERRADA = re.compile(r"^\d{1,2}/\d{1,2}/\d{4} · \d+ verificados", re.M)
# Una cifra: dígitos con separadores de miles o decimales («1.350,24», «57,54», «20», «3,7»)
CIFRA = re.compile(r"(?<![\w/.,])\d+(?:[.,]\d+)*(?![\w/])")


def config():
    with io.open(os.path.join(AQUI, "config.json"), encoding="utf-8") as f:
        return json.load(f)


def leer(ruta):
    with io.open(ruta, encoding="utf-8") as f:
        return f.read()


def seccion(texto, titulo):
    """El texto de una sección «## titulo» hasta el siguiente «## »."""
    m = re.search(r"^## " + re.escape(titulo) + r"\s*$(.*?)(?=^## |\Z)", texto, re.M | re.S)
    return m.group(1) if m else None


def vinetas(bloque):
    return [l.strip() for l in (bloque or "").splitlines() if l.strip().startswith("- ")]


def normalizar(cifra, decimal):
    """«1.350,24» → «1350.24»; «1.900» → «1900»; «57,54» → «57.54» (con decimal ",")."""
    if "." in cifra and "," in cifra:
        decimal = re.findall(r"[.,]", cifra)[-1]  # con los dos, el último es el decimal
    if decimal in cifra:
        # El separador decimal del idioma: lo de antes es la parte entera (con puntos de miles)
        entero, frac = cifra.rsplit(decimal, 1)
        entero = re.sub(r"\D", "", entero)
    else:
        partes = re.split(r"[.,]", cifra)
        if len(partes) > 1 and all(len(p) == 3 for p in partes[1:]):
            entero, frac = "".join(partes), ""  # solo separadores de miles: «1.900»
        elif len(partes) > 1:
            entero, frac = "".join(partes[:-1]), partes[-1]  # decimal en otro formato: «3.7»
        else:
            entero, frac = cifra, ""
    entero = entero.lstrip("0") or "0"
    frac = frac.rstrip("0")
    return entero + "." + frac if frac else entero


def cifras(texto, decimal):
    # Fuera las direcciones y las fechas, que no son datos del texto
    limpio = URL.sub(" ", texto)
    limpio = FECHA.sub(" ", limpio)
    return {normalizar(c, decimal) for c in CIFRA.findall(limpio)}


def comprobar_ficha(ruta):
    fallos = []
    if not os.path.exists(ruta):
        return ["no existe la ficha " + ruta]
    texto = leer(ruta)
    datos = seccion(texto, "Datos verificados")
    if datos is None:
        return ["la ficha no tiene «## Datos verificados»"]
    for v in vinetas(datos):
        corto = v[:70]
        if "Coinciden: una sola fuente" in v:
            if len(URL.findall(v)) < 1 or not FECHA.search(v):
                fallos.append("dato de una sola fuente sin dirección o sin fecha: " + corto)
        else:
            if len(URL.findall(v)) < 2:
                fallos.append("dato sin dos direcciones (o sin «Coinciden: una sola fuente»): " + corto)
            if len(FECHA.findall(v)) < 2:
                fallos.append("dato sin la fecha de cada fuente: " + corto)
            if "Coinciden: sí" not in v:
                fallos.append("dato sin «Coinciden: sí»: " + corto)
        if v.count("«") < 1:
            fallos.append("dato sin cita literal entre «»: " + corto)
    for v in vinetas(seccion(texto, "Negativas")):
        if "Buscado en:" not in v:
            fallos.append("negativa sin «Buscado en:»: " + v[:70])
    return fallos


def comprobar_texto(ruta_texto, contenido=None):
    cfg = config()
    decimal = cfg.get("decimal", ",")
    ficha = os.path.join(os.path.dirname(os.path.abspath(ruta_texto)), "ficha.md")
    if not os.path.exists(ficha):
        return ["no hay ficha.md en la carpeta del texto: sin ficha no se escribe"]
    f = leer(ficha)
    cerrada = seccion(f, "Lista cerrada")
    if cerrada is None or not LISTA_CERRADA.search(cerrada):
        return ["la ficha no tiene la lista cerrada (la escribe el verificador): todavía no se puede escribir"]
    permitidas = cifras((seccion(f, "Datos verificados") or "") + "\n" + (seccion(f, "Negativas") or ""), decimal)
    permitidas |= {normalizar(str(c), decimal) for c in cfg.get("cifras_libres", [])}
    if contenido is None:
        contenido = leer(ruta_texto)
    sobran = sorted(cifras(contenido, decimal) - permitidas, key=lambda x: float(x))
    return ["cifra que no está en la lista verificada: " + c for c in sobran]


def main(argv):
    if len(argv) != 3 or argv[1] not in ("ficha", "texto"):
        print(__doc__)
        return 2
    fallos = comprobar_ficha(argv[2]) if argv[1] == "ficha" else comprobar_texto(argv[2])
    for f in fallos:
        print("✗ " + f)
    if not fallos:
        print("✓ sin fallos")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
