"""Unidad 09. Comprueba los retornos fuera del menú y la sesión completa."""
import ast
from pathlib import Path
from tempfile import TemporaryDirectory
from .bucles import SESIONES, pantalla8, nodos
from .entrada import entrada_prueba
from .variables import usa

PRUEBAS = [
    ("mostrar_menu", 'mostrar_menu(["Abrir", "Salir"])', "\nMENÚ\n1. Abrir\n2. Salir\n",
     "Recorre la lista recibida en mostrar_menu. Incluye la línea vacía y el título."),
    ("saludar", 'print([saludar("Eva"), saludar("Ana Sol")])', "['Hola, Eva.', 'Hola, Ana Sol.']\n",
     "Devuelve el saludo con el nombre recibido y un punto final."),
    ("convertir", 'print([convertir(25) == 77, convertir(0) == 32, convertir(-40) == -40, convertir(2.5) == 36.5])',
     "[True, True, True, True]\n", "Devuelve el número en Fahrenheit sin leer ni imprimir."),
    ("calcular", 'print(calcular(11, 3) == [14, 8, 33, 11/3, 3, 2, 1331, 7])\n'
     'print(calcular(0, 4) == [4, -4, 0, 0, 0, 0, 0, 2])', "True\nTrue\n",
     "Devuelve una lista con las ocho operaciones en orden. Cero piezas es válido."),
    ("calcular", 'print([calcular(5, 0), calcular(-1, 2), calcular(5, -2)])', "[None, None, None]\n",
     "Devuelve None antes de calcular si a < 0 o b <= 0.")
]
SESIONES09 = [SESIONES[i] for i in (1, 2, 4, 5, 0, 3)]


def llamadas(arbol, nombre):
    return [n for n in nodos(arbol, ast.Call) if getattr(n.func, "id", None) == nombre]


def usa_resultados(bucle, requeridas):
    # Una llamada suelta a convertir o calcular pierde el valor devuelto.
    descartadas = {expr.value for expr in nodos(bucle, ast.Expr)}
    for nombre in requeridas:
        llamadas_menu = llamadas(bucle, nombre)
        if not llamadas_menu:
            return False
        if nombre != "mostrar_menu" and all(c in descartadas for c in llamadas_menu):
            return False
    return True


def probar_funciones(archivo, etapa, ejecutar, misma_version, sesiones=SESIONES09):
    if not archivo.is_file():
        return [(False, "Falta main.py.")], None
    try:
        arbol = ast.parse(archivo.read_text(encoding="utf8"))
    except SyntaxError as exc:
        return [(False, f"{type(exc).__name__} en la línea {exc.lineno}. Revisa la definición y su sangría.")], None
    funciones = {n.name: n for n in arbol.body if isinstance(n, ast.FunctionDef)}
    pruebas = PRUEBAS[:(0, 2, 3, 5, 5)[etapa]]
    criterios = [(True, "Pruebas de funciones y sesiones.")]
    fallo = None
    # Solo el subproceso con límite de tiempo y salida ejecuta código de estudiante.
    with TemporaryDirectory() as carpeta:
        prueba = Path(carpeta) / "prueba.py"
        for nombre, llamada, esperado, pista in pruebas:
            funcion = funciones.get(nombre)
            if not funcion:
                criterios.append((False, f"Define {nombre} al margen izquierdo antes de usarla."))
                continue
            if usa(funcion, "input"):
                criterios.append((False, f"Recibe los datos de {nombre} por parámetro. Deja input en el menú."))
                continue
            if nombre != "mostrar_menu" and usa(funcion, "print"):
                criterios.append((False, f"Usa return dentro de {nombre} y deja print en el menú."))
                continue
            prueba.write_text(ast.unparse(funcion) + "\n" + llamada, encoding="utf8")
            real, aviso = ejecutar(prueba)
            criterios.append((real == esperado, pista))
            if real != esperado and fallo is None:
                fallo = (llamada, esperado, real if real is not None else aviso)
                criterios[0] = (False, f"Prueba aislada de {nombre}. " + (aviso if real is None else "Revisa los parámetros y el retorno."))
    requeridas = {p[0] for p in pruebas}
    integradas = any(usa_resultados(b, requeridas) for b in nodos(arbol, ast.While))
    criterios.append((integradas, "Llama a las funciones desde el while y utiliza los resultados que devuelven."))
    correctas = True
    for sesion in sesiones[:(0, 1, 2, 4, 6)[etapa]]:
        entradas = (sesion[0], *(dato for accion in sesion[1:] for dato in accion))
        real, aviso = ejecutar(archivo, entrada_prueba(entradas))
        esperado = pantalla8(4, sesion)
        if real is None or real.removesuffix("\n") != esperado:
            correctas = False
            if fallo is None:
                fallo = (entradas, esperado, real if real is not None else aviso)
                criterios[0] = (False, f"Respuestas {entradas}. " + (aviso if real is None else "Compara las salidas."))
            break
    criterios.append((correctas, "Conserva la salida del menú, el informe y el historial de la unidad 08."))
    if etapa == 4:
        criterios.append((misma_version, "Aprueba 9.3 con esta versión de main.py antes de la misión."))
    return criterios, fallo


def tecnica9(clave, archivo):
    arbol = ast.parse(archivo.read_text(encoding="utf8"))
    nombres = {"09.1":"inicio", "09.2":"mostrar", "09.3":"barra", "09.4":"sumar",
               "09.5":"subir", "09.6":"repartir", "09.7":"par", "09.8":"doble", "extra09":"ultima"}
    nombre = nombres[clave]
    funciones = {n.name:n for n in arbol.body if isinstance(n, ast.FunctionDef)}
    exterior = ast.Module(body=[n for n in arbol.body if not isinstance(n, ast.FunctionDef)], type_ignores=[])
    f = funciones.get(nombre)
    usos = llamadas(exterior, nombre)
    if not f or not usos:
        return False
    parametros = {"09.1":0, "09.2":1, "09.3":1, "09.4":2, "09.5":1, "09.6":2,
                  "09.7":2, "09.8":1, "extra09":1}
    if len(f.args.args) != parametros[clave]:
        return False
    if clave == "09.1":
        return len(usos) == 2 and usa(f, "print")
    if clave == "09.2":
        return bool(nodos(f, ast.For)) and usa(f, "elementos")
    if clave == "09.3":
        return bool(f.args.defaults and any(k.arg == "ancho" for u in usos for k in u.keywords))
    if not nodos(f, ast.Return) or usa(f, "print"):
        return False
    if clave == "09.4":
        return usa(exterior, "total") and usa(f, "a") and usa(f, "b")
    if clave == "09.5":
        return usa(f, "n") and usa(exterior, "n")
    if clave == "09.6":
        return len(usos) >= 2 and bool(nodos(f, ast.If)) and bool(nodos(f, ast.FloorDiv))
    if clave == "09.7":
        return bool(nodos(f, ast.List) and any(isinstance(n.ctx, ast.Store) for n in nodos(exterior, ast.Tuple)))
    if clave == "09.8":
        return ("siguiente" in funciones and bool(nodos(funciones["siguiente"], ast.Return))
                and any(llamadas(c, "doble") for c in llamadas(exterior, "siguiente")))
    return len(usos) >= 2 and bool(nodos(f, ast.If))
