"""Entrega final. Comprueba una copia aislada de los archivos que irán en el ZIP."""
import ast
import hashlib
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from .calidad import contrato, llama, casos_pendientes
from .entrada import entrada_prueba
from .validacion import CASOS10, pantalla10

RUTAS = {f"final-{nombre}": f"entrega/centro/{nombre}.py" for nombre in
         ("__init__", "__main__", "menu", "operaciones", "validaciones", "pruebas")}
RUTAS["final-readme"] = "entrega/README.md"
DEMO = ("Ana", ("1",), ("2", 8, 2), ("3", 25), ("4",), ("5",))
RECUPERACION = ("Leo", ("1",), ("x",), ("2", 8, 0), ("3", "frío"), ("3", 0), ("5",))


def leer_entrega(raiz, etapa):
    contenidos = {}
    for clave, nombre in RUTAS.items():
        if (etapa == 1 and clave == "final-pruebas") or (etapa < 3 and clave == "final-readme"):
            continue
        archivo = raiz / nombre
        if archivo.resolve() != archivo or not archivo.is_file() or archivo.stat().st_size > 64000:
            raise ValueError(f"Revisa {nombre}. Usa un archivo local de hasta 64 KB.")
        contenidos[clave] = archivo.read_bytes()
    return contenidos


def firmas(contenidos):
    return {k: hashlib.sha256(v).hexdigest() for k, v in contenidos.items()}


def empaquetar(raiz, contenidos):
    # Nunca sustituye una entrega previa.
    for i in range(1, 10001):
        destino = raiz / ("Python-Command-Center" + (f"-{i}" if i > 1 else "") + ".zip")
        try:
            with ZipFile(destino, "x", ZIP_DEFLATED) as z:
                for clave, datos in contenidos.items():
                    z.writestr(RUTAS[clave], datos)
            return destino.name
        except FileExistsError:
            continue
    raise OSError("Hay demasiadas entregas en la carpeta.")


def guia_valida(texto):
    t = texto.lower()
    secciones = re.split(r"(?m)^##\s+", t)
    return (t.startswith("# python command center") and "3.11" in t
            and "entrega" in t and "acciones: 4" in t
            and all(re.search(r"\bpython3? -m centro" + fin + r"(?!\w|\.\w)", t)
                    for fin in ("", r"\.pruebas"))
            and all(any(s.startswith(nombre + "\n") and s.split("\n", 1)[1].strip()
                        for s in secciones[1:]) for nombre in ("requisitos", "ejecución", "pruebas", "ejemplo")))


def probar_entrega(contenidos, etapa, ejecutar, misma_version):
    criterios = [(True, "Entrega final.")]
    fallo = None
    with TemporaryDirectory() as directorio:
        base = Path(directorio)
        (base / "entrega/centro").mkdir(parents=True)
        arboles = {}
        for clave, datos in contenidos.items():
            ruta = base / RUTAS[clave]
            ruta.write_bytes(datos)
            try:
                texto = datos.decode("utf-8-sig")
                if ruta.suffix == ".py":
                    arboles[ruta.stem] = ast.parse(texto)
            except (SyntaxError, UnicodeError) as exc:
                return [(False, f"Revisa {ruta.name} en la línea {getattr(exc, 'lineno', '?')}. Usa UTF-8.")], None

        def probar(args, esperado="", entrada=None):
            nonlocal fallo
            real, aviso = ejecutar(base / "entrega", args, entrada)
            if real == esperado:
                return True
            if fallo is None:
                fallo = (entrada or " ".join(args), esperado or "Sin salida", real if real is not None else aviso)
            return False

        entrada = arboles["__main__"]
        funciones = {"menu": ("saludar", "mostrar_menu"), "operaciones": ("convertir", "calcular"),
                     "validaciones": ("cantidades_validas",)}
        contratos = all(contrato(arboles[m], f) for m, nombres in funciones.items() for f in nombres)
        integradas = (all(llama(entrada, f) for m in ("menu", "operaciones") for f in funciones[m])
                      and llama(arboles["operaciones"], "cantidades_validas"))
        criterios.append((contratos and integradas, "Conserva las cinco funciones documentadas y sus llamadas de la 11."))
        silencio = probar(["-c", "import centro, centro.menu, centro.operaciones, centro.validaciones, centro.__main__"])
        criterios.append((silencio, "Importa en silencio. Revisa los puntos de las importaciones y la condición de arranque."))

        def sesion(caso):
            respuestas = (caso[0], *(v for accion in caso[1:] for v in accion))
            return probar(["-m", "centro"], pantalla10(caso) + "\n", entrada_prueba(respuestas))

        criterios.append((sesion(DEMO), "Prueba las cinco opciones en orden con Ana. Deben quedar cuatro acciones."))
        if etapa >= 2:
            criterios.append((sesion(RECUPERACION), "Después de los errores de Leo conserva el saludo y la conversión."))
            casos = probar(["-m", "centro.pruebas"], "Pruebas correctas.\n")
            pruebas = arboles["pruebas"]
            verificaciones = [n for n in ast.walk(pruebas) if isinstance(n, ast.Assert)]
            usadas = all(any(llama(a.test, f) for a in verificaciones)
                         for f in ("convertir", "calcular", "saludar", "cantidades_validas"))
            expresiones = {ast.unparse(c) for a in verificaciones for c in ast.walk(a.test) if isinstance(c, ast.Call)}
            nuevos = {"convertir(0)", "calcular(8, 2)"} <= expresiones
            criterios.append((casos and usadas and nuevos and not casos_pendientes(pruebas) and len(verificaciones) >= 8,
                              "Ejecuta las seis pruebas de la 11 y añade dos assert para el reparto y la temperatura."))
        if etapa >= 3:
            guia = contenidos["final-readme"].decode("utf-8-sig").replace("\r\n", "\n")
            criterios.append((guia_valida(guia), "Revisa el título, las cuatro secciones, Python 3.11, la carpeta entrega, los dos comandos y Acciones: 4 en el README."))
        if etapa == 4:
            criterios.append((all(sesion(c) for c in CASOS10), "Repite las siete sesiones de la 10 sin depender de archivos externos."))
            criterios.append((misma_version, "Aprueba 12.3 con esta misma versión de los siete archivos."))
    return criterios, fallo


def tecnica12(clave, archivo):
    t = ast.parse(archivo.read_text(encoding="utf8"))
    nodos = list(ast.walk(t))
    if clave == "12.1":
        return llama(t, "len") and any(isinstance(n, ast.List) for n in nodos)
    if clave == "12.2":
        return any(isinstance(n, ast.Name) and n.id == "__name__" for n in nodos)
    if clave == "12.3":
        return any(isinstance(n, ast.ImportFrom) and n.module == "math" for n in nodos)
    if clave == "12.4":
        return llama(t, "append") and llama(t, "len") and any(isinstance(n, ast.For) for n in nodos)
    if clave == "12.5":
        return any(isinstance(n, ast.Continue) for n in nodos) and any(isinstance(n, ast.Try) for n in nodos)
    if clave == "12.6":
        return sum(isinstance(n, ast.Assert) for n in nodos) >= 2 and llama(t, "grupos")
    if clave == "12.7":
        return llama(t, "join")
    if clave == "12.8":
        return llama(t, "endswith") and any(isinstance(n, ast.For) for n in nodos)
    return contrato(t, "resumen") and sum(isinstance(n, ast.Assert) for n in nodos) >= 2
