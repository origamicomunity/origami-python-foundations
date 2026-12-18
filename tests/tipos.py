"""Práctica 04. Verifica la salida y cómo se construyen los valores."""
import ast
from .variables import estructura, literal, usa, NUEVA, pantalla3, firma_programa

INICIAL = dict(version="2.0", ancho_texto="056", limite_texto="05", pausa_texto="1.50")
FINAL = dict(version="2.10", ancho_texto="064", limite_texto="08", pausa_texto="0.75")


def firma_perfil(archivo):
    return firma_programa(archivo, INICIAL)


def pantalla4(etapa):
    perfil = FINAL if etapa == 4 else INICIAL
    ancho = int(perfil["ancho_texto"])
    datos = dict(NUEVA, version=perfil["version"], ancho=ancho)
    filas = pantalla3(4, datos).splitlines()
    if etapa >= 2:
        limite, pausa = int(perfil["limite_texto"]), float(perfil["pausa_texto"])
        filas.extend(["", "AJUSTES DE SESIÓN", "-" * ancho,
                      f"{limite} operaciones · {pausa} s de pausa"])
    if etapa >= 3:
        filas.insert(14, "En marcha  : False")
        filas.extend(["En marcha  : True", "Último comando : None", "Hay comando    : False"])
    return "\n".join(filas)


def llamada(expr, funcion, *args):
    if not isinstance(expr, ast.Call) or getattr(expr.func, "id", None) != funcion:
        return False
    return [getattr(n, "id", None) for n in expr.args] == list(args)


def contiene(expr, funcion, *args):
    return expr is not None and any(llamada(n, funcion, *args) for n in ast.walk(expr))


def evaluar_tipos(salida, archivo, etapa, base):
    datos, impresiones = estructura(archivo)
    perfil = FINAL if etapa == 4 else INICIAL
    esperado = pantalla4(etapa).splitlines()
    filas = salida.splitlines()
    estado = etapa >= 3

    def valor(nombre):
        valores = datos.get(nombre, [])
        return valores[0] if len(valores) == 1 else None

    def depende(expr, nombre):
        return expr is not None and usa(expr, nombre)

    def lee(i, nombre):
        return i < len(impresiones) and usa(impresiones[i], nombre)

    def conversion(nombre, funcion):
        texto = nombre + "_texto"
        return literal(datos, texto, perfil[texto]) and llamada(valor(nombre), funcion, texto)

    yield (literal(datos, "version", perfil["version"]) and depende(valor("titulo"), "version")
           and filas[1:2] == esperado[1:2]), "Conserva version como texto y úsala en titulo."
    yield (conversion("ancho", "int") and all(depende(valor(n), "ancho") for n in ("barra", "separador"))
           and lee(1, "ancho") and lee(1, "titulo") and filas[:3] == esperado[:3]), (
           "Guarda ancho = int(ancho_texto) antes de construir barra, separador y el centrado.")
    cierre = 27 + int(estado)
    yield (filas[:cierre] == esperado[:cierre] and len(filas) == len(esperado)
           and len(impresiones) == len(esperado) and lee(24 + int(estado), "saludo")
           and len(datos.get("modulos", [])) == 4), (
           "Conserva el arranque y el saludo de Sofia. Usa un print por línea y revisa las líneas vacías.")
    if etapa >= 2:
        yield conversion("limite", "int") and conversion("pausa", "float"), (
            "Convierte limite_texto con int y pausa_texto con float. Revisa los valores de entrada.")
        resumen = valor("resumen")
        yield (isinstance(resumen, ast.BinOp) and isinstance(resumen.op, ast.Add)
               and contiene(resumen, "str", "limite") and contiene(resumen, "str", "pausa")
               and lee(cierre + 3, "resumen") and filas[cierre:cierre+4] == esperado[cierre:cierre+4]), (
               "Construye resumen con str(limite), str(pausa) y +. Comprueba las unidades y el punto medio.")
    if estado:
        cambios = datos.get("en_marcha", [])
        yield (len(cambios) == 2 and getattr(cambios[0], "value", None) is False
               and getattr(cambios[1], "value", None) is True and lee(14, "en_marcha")
               and lee(32, "en_marcha") and filas[32:33] == esperado[32:33]
               and impresiones[19].lineno < cambios[1].lineno < impresiones[21].lineno), (
               "Usa en_marcha = False al inicio y True al pasar a Operativo, antes de imprimir el estado final.")
        yield (literal(datos, "ultimo", None) and lee(33, "ultimo") and len(impresiones) > 34
               and contiene(impresiones[34], "isinstance", "ultimo", "str")
               and filas[33:] == esperado[33:]), (
               "Inicializa ultimo con None y muestra isinstance(ultimo, str) dentro del último print.")
    if etapa == 4:
        yield bool(base and firma_perfil(archivo) == base), (
            "Cambia solo los cuatro textos del perfil aprobado en 4.3." if base
            else "Aprueba primero python3 comprobar.py 4.3 con el perfil inicial.")


def tecnica4(clave, archivo):
    datos, prints = estructura(archivo)

    def valor(nombre):
        vs = datos.get(nombre, [])
        return vs[0] if len(vs) == 1 else None

    def convierte(nombre, funcion, texto):
        expr = valor(nombre)
        return (isinstance(expr, ast.Call) and getattr(expr.func, "id", None) == funcion
                and len(expr.args) == 1 and getattr(expr.args[0], "value", None) == texto)

    if not prints:
        return False
    p = prints[0]
    if clave == "04.1":
        return literal(datos, "dato", "08") and contiene(p, "type", "dato")
    if clave == "04.2":
        return literal(datos, "codigo", "007") and usa(p, "codigo") and any(
            isinstance(n, ast.Add) for n in ast.walk(p))
    if clave == "04.3":
        return (literal(datos, "texto", "04") and llamada(valor("n"), "int", "texto")
                and usa(p, "n") and any(isinstance(n, ast.Mult) for n in ast.walk(p)))
    if clave == "04.4":
        return convierte("pausa", "float", "0.75") and usa(p, "pausa")
    if clave == "04.5":
        return (literal(datos, "n", 12) and contiene(valor("etiqueta"), "str", "n")
                and usa(p, "etiqueta") and isinstance(getattr(valor("etiqueta"), "op", None), ast.Add))
    if clave == "04.6":
        return (literal(datos, "dato", "0") and contiene(p, "bool", "dato")
                and any(isinstance(n, ast.Call) and getattr(n.func, "id", None) == "bool"
                        and contiene(n, "int", "dato") for n in ast.walk(p)))
    if clave == "04.7":
        return (literal(datos, "ultimo", None) and contiene(p, "type", "ultimo")
                and len(prints) == 2 and contiene(prints[1], "isinstance", "ultimo", "str"))
    if clave == "04.8":
        barra = valor("barra")
        return (convierte("ancho", "int", "-2") and isinstance(getattr(barra, "op", None), ast.Mult)
                and usa(barra, "ancho") and contiene(p, "len", "barra") and usa(p, "ancho"))
    return convierte("peso", "float", "2.50") and contiene(p, "str", "peso") and any(
        isinstance(n, ast.Add) for n in ast.walk(p))
