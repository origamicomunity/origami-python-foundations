"""Unidad 10. El programa debe volver al menú sin contar intentos fallidos."""
import ast
from .bucles import nodos
from .condicionales import OPCIONES, pantalla7
from .entrada import entrada_prueba
from .funciones import probar_funciones, SESIONES09
from .tipos import pantalla4
from .variables import usa

CASOS10 = [
    ("Ana", ("3", "frío"), ("3", 25), ("5",)),
    ("Leo", ("3", ""), ("1",), ("5",)),
    ("Inés", ("2", "ocho"), ("2", 8, "2.5"), ("5",)),
    ("Luz", ("2", 8, 0), ("2", 0, 4), ("2", -1, 2), ("5",)),
    ("Eva", ("x",), ("3", "2,5"), ("2", 8, 0), ("3", -2.5), ("2", ""), ("5",)),
    ("Nora", ("2", 17, 4), ("2", 6, -2), ("4",), ("5",)),
    ("Sol", ("5",))
]
PISTAS = [
    "Tras una temperatura mal escrita vuelve al menú. Prueba de nuevo con 25.",
    "Enter sin texto también puede producir ValueError. Conserva el saludo.",
    "Protege ambos int. Si falla Piezas, no pidas Por grupo.",
    "Acepta cero piezas y omite repartos rechazados en el historial.",
    "Conserva solo la conversión válida tras varios errores.",
    "Mantén el informe y la consulta aunque falle el reparto intermedio.",
    "Al salir sin usar herramientas la última acción es Ninguna."
]


def pantalla10(sesion):
    nombre, *acciones = sesion
    perfil = "Nombre: " + pantalla4(4).replace("Sofia", nombre)
    texto, historial = perfil, []
    for accion in acciones:
        op, *datos = accion
        if op in ("2", "3") and isinstance(datos[-1], str):
            prefijo = pantalla7(3, (nombre, "5")).removesuffix("Hasta pronto.")
            texto += prefijo.removeprefix(perfil)
            if op == "3":
                texto += "Celsius: Temperatura inválida."
            else:
                texto += "Piezas: " + ("Por grupo: " if len(datos) == 2 else "") + "Usa números enteros."
            continue
        texto += pantalla7(3, (nombre, *accion)).removeprefix(perfil)
        if op == "2" and (datos[0] < 0 or datos[1] <= 0):
            continue
        if op in ("1", "2", "3", "4"):
            historial.append(OPCIONES[int(op)-1])
    return texto + f"\nAcciones: {len(historial)}\nÚltima: {historial[-1] if historial else 'Ninguna'}"


def protege(arbol, tipo):
    return any(usa(ast.Module(body=t.body, type_ignores=[]), tipo)
               and any(getattr(h.type, "id", "") == "ValueError" for h in t.handlers)
               for t in nodos(arbol, ast.Try))


def probar_validacion(archivo, etapa, ejecutar, misma_version):
    # Conserva las funciones y las sesiones válidas de 09. El historial de rechazo cambia.
    previos, fallo = probar_funciones(archivo, 3, ejecutar, False, sesiones=SESIONES09[:3])
    if not all(ok for ok, _ in previos):
        motivo = next(t for ok,t in previos if not ok)
        return [(False, motivo)], fallo
    arbol = ast.parse(archivo.read_text(encoding="utf8"))
    tecnica = protege(arbol, "float") and (etapa == 1 or protege(arbol, "int"))
    criterios = [(True, "Sesiones de recuperación."),
                 (tecnica, "Protege las conversiones con try y except ValueError.")]
    cantidad = [0, 2, 3, 4, 7][etapa]
    for sesion, pista in zip(CASOS10[:cantidad], PISTAS):
        entradas = (sesion[0], *(v for accion in sesion[1:] for v in accion))
        salida, aviso = ejecutar(archivo, entrada_prueba(entradas))
        esperado = pantalla10(sesion)
        ok = salida is not None and salida.removesuffix("\n") == esperado
        criterios.append((ok, pista))
        if not ok and fallo is None:
            fallo = (entradas, esperado, salida if salida is not None else aviso)
            criterios[0] = (False, f"Respuestas {entradas}. " + (aviso if salida is None else pista))
    if etapa == 4 and not misma_version and not fallo:
        criterios[0] = (False, "Aprueba 10.3 con esta versión de main.py antes de la misión.")
    return criterios, fallo


DATOS10 = {"10.1":["007"], "10.2":["-2.5"], "10.3":["x"], "10.4":["4"],
           "10.5":["0"], "10.6":["x","2","5"], "10.7":["8","0"], "10.8":["3","x","0"],
           "extra10":["x","-1","4"]}
ALTERNATIVAS10 = {
    "10.1": [(("-2",), "-2")], "10.2": [(("4",), "4.0")],
    "10.3": [(("8",), "8")], "10.4": [(("",), "Error")],
    "10.5": [(("x",), "None"), (("7",), "7")],
    "10.6": [(("1","x","x"), "1")], "10.7": [(("0","3"), "0"), (("5","2"), "2")],
    "10.8": [(("x","x","x"), "0")], "extra10": [(("0","2","0"), "0\n2\n0")]
}


def tecnica10(clave, archivo):
    t = ast.parse(archivo.read_text(encoding="utf8"))
    if not usa(t, "input"):
        return False
    if clave in ("10.1", "10.2"):
        return usa(t, "int" if clave == "10.1" else "float")
    if clave == "10.7":
        return bool(nodos(t, ast.If) and nodos(t, ast.FloorDiv))
    if not protege(t, "int"):
        return False
    if clave == "10.4":
        return any(n.orelse for n in nodos(t, ast.Try))
    if clave == "10.5":
        return any(f.name == "entero" and nodos(f, ast.Return) for f in nodos(t, ast.FunctionDef))
    if clave in ("10.6", "10.8", "extra10"):
        return bool(nodos(t, ast.For) and nodos(t, ast.Continue) and
                    (clave != "10.8" or (usa(t, "len") and nodos(t, ast.List))))
    return True
