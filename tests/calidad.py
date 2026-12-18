"""Unidad 11. Las importaciones del alumno se ejecutan solo en subprocesos."""
import ast
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

from .entrada import entrada_prueba
from .validacion import CASOS10, pantalla10

ARCHIVOS11 = ("main", "operaciones", "menu", "validaciones", "pruebas")


def archivos11(etapa):
    return ARCHIVOS11[:(0, 2, 4, 5, 5)[etapa]]


def huella11(raiz, etapa):
    firma = {}
    for nombre in archivos11(etapa):
        ruta = raiz / (nombre + ".py")
        if ruta.is_symlink() or not ruta.is_file() or ruta.stat().st_size > 64000:
            return None
        firma[nombre] = hashlib.sha256(ruta.read_bytes()).hexdigest()
    return firma


def importa(t, nombre):
    return any((isinstance(n, ast.ImportFrom) and n.module == nombre)
               or (isinstance(n, ast.Import) and any(a.name == nombre for a in n.names))
               for n in ast.walk(t))


def contrato(t, nombre):
    f = next((f for f in t.body if isinstance(f, ast.FunctionDef) and f.name == nombre), None)
    return bool(f and ast.get_docstring(f) and f.returns and all(a.annotation for a in f.args.args))


def llama(t, nombre):
    return any(isinstance(n, ast.Call) and ast.unparse(n.func).split(".")[-1] == nombre
               for n in ast.walk(t))


def casos_pendientes(t):
    # Inspecciona los casos pedidos sin ejecutar instrucciones del estudiante.
    casos = {"convertir(25)", "convertir(-40)", "calcular(8, 0)", "calcular(0, 4)",
             "cantidades_validas(-1, 2)", "saludar('Ana')"}
    for n in t.body:
        if not isinstance(n, ast.Assert):
            continue
        for c in ast.walk(n.test):
            if isinstance(c, ast.Call):
                nombre = ast.unparse(c.func).split(".")[-1]
                casos.discard(nombre + "(" + ", ".join(map(ast.unparse, c.args)) + ")")
    return sorted(casos)


def probar_calidad(archivo, etapa, ejecutar, misma_version):
    resultados = [(True, "Proyecto modular.")]
    fallo = None
    arboles = {}
    if not huella11(archivo.parent, etapa):
        return [(False, "Comprueba los archivos del reto junto a main.py. Usa archivos locales de hasta 64 KB.")], None
    with TemporaryDirectory() as d:
        carpeta = Path(d)
        for nombre in archivos11(etapa):
            ruta = nombre + ".py"
            try:
                texto = (archivo.parent / ruta).read_text(encoding="utf8")
                arboles[nombre] = ast.parse(texto)
            except (SyntaxError, UnicodeError) as error:
                return [(False, f"Revisa {ruta} en la línea {getattr(error, 'lineno', '?')}. Guarda en UTF-8.")], None
            (carpeta / ruta).write_text(texto, encoding="utf8")
        resultados.append((True, "Archivos y sintaxis."))

        def probar(codigo, esperado="", entrada=None, programa="verificar.py"):
            nonlocal fallo
            fichero = carpeta / programa
            if codigo is not None:
                fichero.write_text(codigo, encoding="utf8")
            real, aviso = ejecutar(fichero, entrada)
            if real == esperado:
                return True
            if fallo is None:
                fallo = (codigo or entrada or programa, esperado or "Sin salida", real if real is not None else aviso)
            return False

        modulos = "operaciones" if etapa == 1 else "operaciones, menu, validaciones, main"
        silencio = probar("import " + modulos)
        resultados.append((silencio, "Importa sin imprimir ni leer. Desde 11.2 protege el arranque de main.py."))
        op = arboles["operaciones"]
        principal = arboles["main"]
        usa_op = (importa(principal, "operaciones") and llama(principal, "convertir")
                  and llama(principal, "calcular"))
        calculos = probar("""from operaciones import convertir, calcular
assert convertir(-40) == -40 and convertir(25) == 77 and convertir(2.5) == 36.5
assert calcular(8, 2) == [10, 6, 16, 4, 4, 0, 64, 5]
assert calcular(0, 4) == [4, -4, 0, 0, 0, 0, 0, 2]
assert calcular(8, 0) is None and calcular(-1, 2) is None and calcular(3, -1) is None
""")
        resultados.append((usa_op and calculos, "Importa operaciones en main.py y conserva los retornos de convertir y calcular."))
        contratos = [(op, "convertir"), (op, "calcular")]
        if etapa >= 2:
            contratos.extend([(arboles["menu"], "saludar"), (arboles["menu"], "mostrar_menu"),
                              (arboles["validaciones"], "cantidades_validas")])
            integradas = (importa(principal, "menu") and importa(op, "validaciones")
                          and llama(op, "cantidades_validas") and llama(principal, "saludar")
                          and llama(principal, "mostrar_menu"))
            arranque = any(isinstance(n, ast.If) and isinstance(n.test, ast.Compare)
                           and "__name__" in ast.unparse(n.test) and "__main__" in ast.unparse(n.test)
                           for n in principal.body)
            auxiliares = probar("""from menu import mostrar_menu, saludar
from validaciones import cantidades_validas
assert cantidades_validas(0, 2) is True and cantidades_validas(1, 2) is True
assert cantidades_validas(-1, 2) is False and cantidades_validas(2, 0) is False
assert cantidades_validas(3, -1) is False and saludar("Ana") == "Hola, Ana."
mostrar_menu(["Abrir", "Salir"])
""", "\nMENÚ\n1. Abrir\n2. Salir\n")
            resultados.append((integradas and arranque and auxiliares,
                               "Revisa el menú, el arranque protegido y la regla de cantidades en validaciones.py."))
        sin_copias = not any(isinstance(n, ast.FunctionDef) and n.name in {f for _, f in contratos}
                             for n in ast.walk(principal))
        pendientes = [f for t, f in contratos if not contrato(t, f)]
        resultados.append((sin_copias and not pendientes, "Retira definiciones duplicadas de main.py. Anota parámetros y retorno y añade docstrings. " + ", ".join(pendientes)))
        sesiones = True
        for caso in CASOS10:
            datos = (caso[0], *(v for accion in caso[1:] for v in accion))
            if not probar(None, pantalla10(caso) + "\n", entrada_prueba(datos), "main.py"):
                sesiones = False
                break
        resultados.append((sesiones, "Conserva las siete sesiones de la 10, incluidos avisos, espacios e historial."))
        if etapa >= 3:
            pruebas = arboles["pruebas"]
            pendientes = casos_pendientes(pruebas)
            correctas = probar(None, "Pruebas correctas.\n", programa="pruebas.py")
            cobertura = (sum(isinstance(n, ast.Assert) for n in pruebas.body) >= 6
                         and all(importa(pruebas, m) for m in ("operaciones", "menu", "validaciones")))
            resultados.append((correctas and cobertura and not pendientes,
                               "Escribe seis assert al nivel superior con las funciones importadas. "
                               "Imprime Pruebas correctas. al final." +
                               (" Revisa " + ", ".join(pendientes) if pendientes else "")))
        if etapa == 4:
            resultados.append((misma_version, "Aprueba 11.3 con estos mismos cinco archivos."))
    return resultados, fallo


def tecnica11(clave, archivo):
    t = ast.parse(archivo.read_text(encoding="utf8"))
    nodos = list(ast.walk(t))
    if clave == "11.1":
        return any(isinstance(n, ast.FunctionDef) and n.name == "doble" and ast.get_docstring(n) for n in nodos)
    if clave == "11.2":
        return contrato(t, "total")
    if clave == "11.3":
        return importa(t, "math") and any(isinstance(n, ast.Attribute) and n.attr == "sqrt" for n in nodos)
    if clave == "11.4":
        return any(isinstance(n, ast.ImportFrom) and n.module == "math" and any(a.name == "ceil" for a in n.names) for n in nodos)
    if clave == "11.5":
        return any(isinstance(n, ast.If) and "__name__" in ast.unparse(n.test) and "__main__" in ast.unparse(n.test) for n in nodos)
    if clave == "11.6":
        return contrato(t, "valido") and any(isinstance(n, ast.Return) for n in nodos)
    cantidad = {"11.7": 2, "11.8": 3, "extra11": 3}[clave]
    return sum(isinstance(n, ast.Assert) for n in nodos) >= cantidad and (clave != "extra11" or contrato(t, "mitad"))
