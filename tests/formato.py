"""Unidad 02. Comprueba la salida y las expresiones de la cabecera."""
import ast
from .criterios import TITULO, SALUDO


def pantalla(ancho):
    barra = "=" * ancho
    return "\n".join([barra, TITULO.center(ancho), barra, "", SALUDO])


def repeticion(nodo, ancho):
    if not isinstance(nodo, ast.BinOp) or not isinstance(nodo.op, ast.Mult):
        return False
    for signo, veces in [(nodo.left, nodo.right), (nodo.right, nodo.left)]:
        if (isinstance(signo, ast.Constant) and signo.value in ("=", "-", "*")
                and isinstance(veces, ast.Constant) and veces.value == ancho):
            return True
    return False


def evaluar_formato(clave, salida, archivo, ancho):
    filas = salida.splitlines()
    yield len(filas) == 5, "Conserva las cinco líneas de la unidad 01. Quita los mensajes de diagnóstico."
    if len(filas) != 5:
        return
    arriba, titulo, abajo, blanco, saludo = filas
    yield blanco == "" and saludo == SALUDO, "Conserva una línea vacía y el saludo exacto de 1.3."
    yield titulo.strip() == TITULO, "Conserva PYTHON COMMAND CENTER en mayúsculas."
    marco = len(arriba) == ancho and arriba == abajo and len(set(arriba)) == 1 and arriba[0] in "=-*"
    yield marco, f"Dos barras iguales de {ancho} signos (=, - o *). Ahora miden {len(arriba)} y {len(abajo)}."
    arbol = ast.parse(archivo.read_text(encoding="utf8"))
    llamadas = [n.value for n in arbol.body if isinstance(n, ast.Expr)
                and isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") == "print"]
    def argumento(i):
        if len(llamadas)>i and len(llamadas[i].args)==1:
            return llamadas[i].args[0]
    yield all(repeticion(argumento(i), ancho) for i in (0,2)), (
        f"En la primera y tercera llamada a print repite un signo con * y el entero {ancho}.")
    if clave != "2.1":
        expr = argumento(1)
        centrado = (isinstance(expr, ast.Call) and getattr(expr.func, "attr", "") == "center"
                    and expr.args and getattr(expr.args[0], "value", None) == ancho)
        yield bool(centrado), f"En el segundo print aplica .center({ancho}) al título."
        yield titulo == TITULO.center(ancho), (
            f"Centra el título sin márgenes manuales. Su línea mide {len(titulo)} y debe medir {ancho}, incluidos los espacios finales.")
