"""Evidencias locales de las unidades 00–02. El código guardado no viaja al navegador."""
from hashlib import sha256
from itertools import zip_longest

from .criterios import TITULO, SALUDO

INICIO = "Python Command Center"
MARCA = INICIO + " - "
ENTREGAS = {"0": "00", "1": "01", "2.1": "02-1", "2": "02"}


def primer_programa(clave, salida, datos):
    if clave == "0.1":
        marca = salida.removeprefix(MARCA)
        yield (salida.startswith(MARCA) and len(salida.splitlines()) == 1
               and 1 <= len(marca.strip()) <= 24), (
            "Escribe el título y una marca corta en la misma línea. Ejemplo · " + MARCA + "Luz")
    else:
        yield bool(datos.get("0.1", {}).get("ok")), (
            "Primero añade una marca al título y ejecuta python3 comprobar.py 0.1.")
        yield salida == INICIO, "Recupera el título original, con sus mayúsculas y sin la marca."


def punto_partida(datos):
    return datos.get("1", {}).get("version") or datos.get("base01")


def comparar(salida, base):
    if not base:
        yield False, ("Falta la pantalla de partida. Comprueba la entrega 01 antes de editarla "
                      "o ejecuta python3 comprobar.py recuperar para usar una referencia.")
        return
    for n, (antes, ahora) in enumerate(zip_longest(base["salida"].split("\n"), salida.split("\n")), 1):
        if antes == ahora:
            continue
        if ahora is None or antes is None:
            pista = "Falta una línea." if ahora is None else "Aparece una línea extra."
        elif n in (1, 3) and len(antes) != len(ahora):
            pista = f"La barra mide {len(ahora)} en lugar de {len(antes)}."
        elif antes.strip() == ahora.strip():
            pista = "Cambiaron los espacios. Deja el centrado para el reto 2.2."
        else:
            pista = "Conserva los mismos signos y el texto original."
        yield False, f"Línea {n} distinta de la base 01. {pista}"
        return
    yield True, "Las cinco líneas coinciden con la base 01, incluidos los espacios."


def versiones(raiz):
    carpeta = raiz / ".curso" / "versiones"
    if carpeta.resolve() != carpeta:
        raise ValueError("Revisa la carpeta de versiones. No se admiten enlaces.")
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def guardar(archivo, huella, clave, salida):
    """Conserva revisiones distintas y evita guardar una edición posterior a la prueba."""
    codigo = archivo.read_bytes()
    if len(codigo) > 64000 or sha256(codigo).hexdigest() != huella:
        raise ValueError("Revisa el tamaño de main.py o guarda y repite la prueba sin editar.")
    nombre = ENTREGAS[clave] + "-" + huella + ".py"
    ruta = versiones(archivo.parent) / nombre
    if ruta.is_symlink():
        raise ValueError("Revisa la copia local de tu versión.")
    try:
        with ruta.open("xb") as f:
            f.write(codigo)
    except FileExistsError:
        if ruta.read_bytes() != codigo:
            raise ValueError("Revisa la copia local de tu versión.")
    return {"huella": huella, "salida": salida, "origen": "propia"}


def recuperar(raiz, datos):
    """Exporta una copia editable sin sobrescribir nunca main.py ni copias previas."""
    base = datos.get("1", {}).get("version")
    if base:
        firma = base["huella"]
        if len(firma) != 64 or any(c not in "0123456789abcdef" for c in firma):
            raise ValueError("Revisa la huella de la unidad 01.")
        archivo = versiones(raiz) / ("01-" + firma + ".py")
        if archivo.is_symlink() or not archivo.is_file():
            raise ValueError("Falta la copia local. La salida de tu entrega sigue disponible en la guía.")
        codigo = archivo.read_bytes()
        if sha256(codigo).hexdigest() != firma:
            raise ValueError("La copia guardada cambió. Conserva tu main.py.")
        nombre = "recuperada-01"
    else:
        barra = "=" * 36
        filas = [barra, TITULO, barra, "", SALUDO]
        codigo = ("\n".join(f'print("{f}")' if f else "print()" for f in filas) + "\n").encode()
        datos["base01"] = {"origen": "referencia", "salida": "\n".join(filas)}
        nombre = "referencia-01"
    for i in range(1, 1001):
        destino = raiz / (nombre + (f"-{i}" if i > 1 else "") + ".py")
        try:
            with destino.open("xb") as copia:
                copia.write(codigo)
            return destino.name
        except FileExistsError:
            continue
    raise ValueError("Revisa tus copias anteriores antes de crear otra.")
