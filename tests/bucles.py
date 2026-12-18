"""Unidad 08. Cada caso es una sesión continua de la terminal."""
import ast
from .condicionales import OPCIONES, pantalla7
from .entrada import entrada_prueba
from .tipos import pantalla4
from .variables import usa

SESIONES = [
    ("Leo", ("5",)),
    ("Ana Sol", ("1",), ("4",), ("5",)),
    ("Inés", ("x",), ("3", 25), ("5",)),
    ("Luz", ("1",), ("1",), ("5",)),
    ("Nora", ("2", 17, 4), ("3", -2.5), ("5",)),
    ("Eva", ("2", 8, 0), ("",), ("5",))
]


def pantalla8(etapa, sesion):
    nombre, *acciones = sesion
    perfil = "Nombre: " + pantalla4(4).replace("Sofia", nombre)
    texto = perfil
    historial = []
    for accion in acciones:
        texto += pantalla7(3, (nombre, *accion)).removeprefix(perfil)
        if accion[0] in ("1", "2", "3", "4"):
            historial.append(OPCIONES[int(accion[0])-1])
    if etapa >= 3:
        texto += f"\nAcciones: {len(historial)}\nÚltima: {historial[-1] if historial else 'Ninguna'}"
    return texto


def nodos(arbol, tipo):
    return [n for n in ast.walk(arbol) if isinstance(n, tipo)]


def agrega(arbol, nombre):
    return any(n.func.attr == "append" and usa(n.func.value, nombre)
               for n in nodos(arbol, ast.Call) if isinstance(n.func, ast.Attribute))


def estructura(arbol):
    listas = [n.value for n in arbol.body if isinstance(n, ast.Assign)
              and isinstance(n.value, ast.List) and usa(n, "opciones")]
    etiquetas = any(tuple(getattr(e, "value", None) for e in lista.elts) == OPCIONES
                    for lista in listas)
    bucles = [n for n in arbol.body if isinstance(n, ast.While) and usa(n, "input")]
    cuerpo = bucles[0] if bucles else arbol
    menu = any(usa(n.iter, "enumerate") and usa(n.iter, "opciones") and usa(n, "print")
               for n in cuerpo.body if isinstance(n, ast.For))
    registro = (agrega(cuerpo, "historial") and usa(arbol, "len")
                and any(usa(n, "historial") for n in nodos(arbol, ast.Subscript)))
    return etiquetas and menu, bool(bucles), registro


def probar_bucles(archivo, etapa, ejecutar, misma_version):
    casos = ([SESIONES[0], ("Ana Sol", ("1",)), ("Inés", ("x",))]
             if etapa == 1 else SESIONES[:6 if etapa == 4 else etapa+1])
    resultados = []
    fallo = None
    for sesion in casos:
        entradas = (sesion[0], *(v for accion in sesion[1:] for v in accion))
        salida, aviso = ejecutar(archivo, entrada_prueba(entradas))
        esperado = pantalla8(etapa, sesion)
        ok = salida is not None and salida.removesuffix("\n") == esperado
        resultados.append(ok)
        if not ok and fallo is None:
            fallo = (entradas, esperado, aviso if salida is None else salida)
        if salida is None:
            return [(False, f"Respuestas {entradas} · {aviso}")], fallo
    menu, bucle, registro = estructura(ast.parse(archivo.read_text(encoding="utf8")))
    criterios = [
        (not fallo, f"Revisa la sesión {fallo[0]}." if fallo else "Sesiones completas."),
        (menu, "Usa la lista opciones y genera las cinco etiquetas con for y enumerate.")]
    if etapa >= 2:
        criterios.append((bucle, "Muestra el menú y lee la elección dentro del while."))
    if etapa >= 3:
        vigente = etapa != 4 or misma_version
        criterios.append((registro and vigente, "Usa append, len e historial[-1] para el resumen."
                          if vigente else "Aprueba 8.3 con este mismo archivo antes de la misión."))
    criterios.extend([
        (resultados[0], "Permite salir de inmediato con 5."),
        (resultados[1], "Conserva el saludo." if etapa == 1 else "Saluda y muestra la información sin repetir el perfil."),
        (resultados[2], "Descarta la opción desconocida sin convertirla a entero.")])
    if etapa >= 3:
        criterios.append((resultados[3], "Guarda ambas aperturas de Saludar."))
    if etapa == 4:
        criterios.append((resultados[4] and resultados[5],
                          "Conserva la calculadora y la conversión. Cuenta abrir Calcular incluso con divisor cero."))
    return criterios, fallo


def tecnica8(clave, archivo):
    arbol = ast.parse(archivo.read_text(encoding="utf8"))
    if clave == "08.1":
        return bool(nodos(arbol, ast.List)) and usa(arbol, "opciones") and usa(arbol, "len")
    if clave == "08.2":
        return sum(usa(n, "datos") for n in nodos(arbol, ast.Subscript)) >= 2
    if clave == "08.3":
        return agrega(arbol, "historial") and any(isinstance(n.ctx, ast.Store)
                                                 for n in nodos(arbol, ast.Subscript))
    if clave == "08.6":
        return any(usa(n.test, "n") and usa(n, "print") for n in nodos(arbol, ast.While))
    if clave == "08.8":
        return any(usa(n, "input") and agrega(n, "historial") and nodos(n, ast.Break)
                   for n in nodos(arbol, ast.While)) and usa(arbol, "len")
    for bucle in nodos(arbol, ast.For):
        if clave == "08.4" and usa(bucle.iter, "opciones") and usa(bucle, "print"):
            return True
        if clave == "08.5" and usa(bucle.iter, "enumerate") and usa(bucle.iter, "opciones"):
            return True
        if clave == "08.7" and usa(bucle.iter, "range") and nodos(bucle, ast.Continue) and nodos(bucle, ast.Break):
            return True
        if clave == "extra08" and usa(bucle.iter, "range") and agrega(bucle, "turnos"):
            return True
    return False
