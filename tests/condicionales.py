"""Unidad 07. Prueba cada ruta en una ejecución independiente de main.py."""
import ast
from .entrada import entrada_prueba, pantalla6
from .tipos import pantalla4
from .variables import usa

CASOS = [
    ("Ana Sol", "1"), ("Leo", "5"), ("Inés", "x"), ("Ana Sol", "2", 17, 4),
    ("Leo", "2", 8, 0), ("Inés", "3", 25), ("Ana Sol", "4"), ("Leo", "2", 0, 4),
    ("Luz", "2", -1, 4), ("Nora", "3", -2.5), ("Nora", "")
]
OPCIONES = ("Saludar", "Calcular", "Convertir temperatura", "Consultar información", "Salir")
ETAPAS = {1: (1, 5), 2: (1, 2, 5), 3: (1, 2, 3, 4, 5), 4: (1, 2, 3, 4, 5)}
DATOS07 = {"07.2":["2"], "07.4":["1"], "07.5":["5"], "07.6":[""],
           "07.7":["8","0"], "07.8":["2","0"], "extra07":["5"]}
ALTERNATIVAS = {
    "07.2": [(("5",), "")],
    "07.4": [(("0",), "Exacto")],
    "07.5": [(("1",), "Hola"), (("x",), "Inválida")],
    "07.6": [(("Ana Sol",), "Ana Sol")],
    "07.7": [(("12","3"), "4"), (("-1","2"), "Revisar")],
    "07.8": [(("2","4"), "2"), (("1",), "Otra")],
    "extra07": [(("0",), "Revisar"), (("5.5",), "Especial")]
}


def pantalla7(etapa, caso):
    nombre, opcion, *datos = caso
    perfil = "Nombre: " + pantalla4(4).replace("Sofia", nombre)
    menu = ["MENÚ"] + [f"{i}. {OPCIONES[i-1]}" for i in ETAPAS[etapa]]
    prefijo = perfil + "\n\n" + "\n".join(menu) + "\nOpción: "
    if opcion == "1":
        return prefijo + f"Hola, {nombre}."
    if opcion == "2":
        a, b = datos
        if a < 0 or b <= 0:
            return prefijo + "Piezas: Por grupo: Revisa las cantidades."
        return prefijo + pantalla6(3, (nombre, a, b)).removeprefix(perfil + "\n")
    if opcion == "3":
        return prefijo + f"Celsius: Fahrenheit: {datos[0] * 9 / 5 + 32}"
    if opcion == "4":
        return prefijo + "ORIGAMI TERMINAL v2.10\n8 operaciones · 0.75 s de pausa"
    if opcion == "5":
        return prefijo + "Hasta pronto."
    return prefijo + "Opción inválida."


def cadena(nodo):
    ramas = []
    while isinstance(nodo, ast.If):
        ramas.append(nodo)
        if len(nodo.orelse) != 1 or not isinstance(nodo.orelse[0], ast.If):
            break
        nodo = nodo.orelse[0]
    return ramas


def estructura_menu(archivo, etapa):
    arbol = ast.parse(archivo.read_text(encoding="utf8"))
    ramas = max((cadena(n) for n in arbol.body if isinstance(n, ast.If)), key=len, default=[])
    if len(ramas) != len(ETAPAS[etapa]) or not ramas[-1].orelse:
        return {}
    resultado = {}
    for rama in ramas:
        t = rama.test
        if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)
                and usa(t, "opcion")):
            return {}
        etiqueta = next((v.value for v in (t.left, t.comparators[0]) if isinstance(v, ast.Constant)), None)
        resultado[etiqueta] = ast.Module(body=rama.body, type_ignores=[])
    return resultado if set(resultado) == set(map(str, ETAPAS[etapa])) else {}


def probar_menu(archivo, etapa, ejecutar, misma_version):
    resultados = []
    fallo = None
    for caso in CASOS[:(0, 3, 5, 7, 11)[etapa]]:
        salida, aviso = ejecutar(archivo, entrada_prueba(caso))
        esperado = pantalla7(etapa, caso)
        ok = salida is not None and salida.removesuffix("\n") == esperado
        resultados.append(ok)
        if not ok and fallo is None:
            fallo = (caso, esperado, salida if salida is not None else aviso)
        if salida is None and ("SyntaxError" in aviso or "IndentationError" in aviso or
                               "tres segundos" in aviso or not archivo.is_file()):
            return [(False, aviso)], fallo
    ramas = estructura_menu(archivo, etapa)
    criterios = [(True, "Sesiones probadas por separado."),
                 (bool(ramas) and (etapa != 4 or misma_version),
                  "Usa una cadena if, elif y else comparando opcion con cada etiqueta de texto."
                  if etapa != 4 or misma_version else "Aprueba 7.3 con este mismo archivo antes de la misión."),
                 (resultados[0], "Saluda a la persona de la ficha con Hola, su nombre y un punto."),
                 (resultados[1], "La opción 5 debe despedirse sin pedir números."),
                 (resultados[2] and (etapa < 4 or resultados[10]), "Atiende las opciones desconocidas con el else final.")]
    if etapa >= 2:
        calc = ramas.get("2")
        anidada = calc is not None and any(isinstance(n, ast.If) and n.orelse for n in calc.body)
        criterios.extend([
            (resultados[3] and (etapa < 4 or resultados[7]), "Conserva la calculadora y el informe. Cero piezas es válido."),
            (anidada and resultados[4] and (etapa < 4 or resultados[8]),
             "Valida las cantidades con un if y un else interiores antes de calcular.")])
    if etapa >= 3:
        info = ramas.get("4")
        conversion = ramas.get("3")
        deriva = conversion is not None and any(
            isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "fahrenheit" for t in n.targets)
            and usa(n.value, "celsius") for n in conversion.body)
        criterios.extend([
            (resultados[5] and (etapa < 4 or resultados[9]) and conversion is not None
             and usa(conversion, "float") and deriva,
             "Lee celsius con float y muestra fahrenheit en la opción 3."),
            (resultados[6] and info is not None and usa(info, "titulo") and usa(info, "resumen"),
             "En la opción 4 muestra titulo y resumen sin pedir otros datos.")])
    if fallo:
        caso, _, salida = fallo
        detalle = "Respuestas de la primera prueba fallida · " + repr(caso)
        if "Error." in salida:
            detalle += " · " + salida
        criterios[0] = (False, detalle)
    return criterios, fallo


def tecnica7(clave, archivo):
    arbol = ast.parse(archivo.read_text(encoding="utf8"))
    ramas = [n for n in arbol.body if isinstance(n, ast.If)]
    if len(ramas) != 1:
        return False
    rama = ramas[0]
    if clave in ("07.1", "07.3"):
        return (usa(rama.test, "resto" if clave == "07.1" else "activo")
                and len(rama.body) == (1 if clave == "07.1" else 2)
                and arbol.body[-1] is not rama)
    if clave in ("07.5", "extra07"):
        rutas = cadena(rama)
        return len(rutas) == 2 and bool(rutas[-1].orelse)
    if clave == "07.2":
        return usa(rama.test, "opcion") and isinstance(rama.test, ast.Compare)
    if clave == "07.7":
        return isinstance(getattr(rama.test, "op", None), ast.And) and bool(rama.orelse)
    if clave == "07.8":
        return bool(rama.orelse) and any(isinstance(n, ast.If) and n.orelse for n in rama.body)
    return bool(rama.orelse) and usa(rama.test, "nombre" if clave == "07.6" else "resto")
