"""Intérprete acotado para Foundations I. Solo opera sobre valores del curso."""
import ast
import operator
from io import StringIO

MAX = 8192
OPERACIONES = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
               ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
               ast.Pow: operator.pow}
COMPARAR = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt, ast.LtE: operator.le,
            ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Is: operator.is_, ast.IsNot: operator.is_not}
METODOS = {n: getattr(str, n) for n in ("strip", "lstrip", "rstrip", "upper", "lower",
                                        "title", "capitalize", "center", "ljust", "rjust")}
TIPOS = {"int": int, "str": str, "float": float, "bool": bool}
FUNCIONES = {**TIPOS, "len": len, "isinstance": isinstance, "type": type}


class ErrorAlumno(ValueError):
    pass


class FaltaRespuesta(Exception):
    """Suspende la prueba manual hasta que el estudiante responda en la página."""
    def __init__(self, pregunta, salida):
        self.pregunta = pregunta
        self.salida = salida


def ejecutar(codigo, respuestas=(), *, eco=False):
    if not isinstance(codigo, str) or len(codigo) > MAX or "\0" in codigo:
        raise ErrorAlumno("Revisa tu código. El editor admite hasta 8192 caracteres.")
    if not isinstance(respuestas, (list, tuple)) or len(respuestas) > 8 or any(
            not isinstance(r, str) or len(r) > 160 or "\n" in r or "\r" in r for r in respuestas):
        raise ErrorAlumno("Responde con una línea corta por pregunta.")
    salida = StringIO()
    nombres = {}
    linea = 1
    leidas = 0

    def limitar(v):
        if (isinstance(v, str) and len(v) > MAX) or (type(v) is int and v.bit_length() > 256):
            raise ErrorAlumno("El resultado es demasiado grande. Revisa las repeticiones y el ancho.")
        if isinstance(v, complex):
            raise ErrorAlumno("Elige una potencia con resultado real.")
        return v

    def mostrar(*args, **opciones):
        if max(0, len(args)-1) * len(str(opciones.get("sep", " "))) > MAX:
            raise ErrorAlumno("Acorta el separador.")
        print(*args, **opciones, file=salida)
        if salida.tell() > MAX:
            raise ErrorAlumno("La salida supera los 8192 caracteres.")

    def llamar(n):
        nonlocal leidas
        f = n.func
        if isinstance(f, ast.Attribute) and f.attr in METODOS:
            texto = valor(f.value)
            args = [valor(a) for a in n.args]
            if not isinstance(texto, str) or n.keywords:
                raise ErrorAlumno("Usa el método sobre una cadena y pasa los argumentos en orden.")
            if f.attr in ("center", "ljust", "rjust") and args and isinstance(args[0], int) and abs(args[0]) > MAX:
                raise ErrorAlumno("Elige un ancho menor.")
            return limitar(METODOS[f.attr](texto, *args))
        if not isinstance(f, ast.Name) or f.id in nombres:
            raise ErrorAlumno("Revisa el nombre de la función y evita usarlo como variable.")
        args = [valor(a) for a in n.args]
        if f.id == "print":
            opciones = {}
            for k in n.keywords:
                if k.arg not in ("sep", "end") or k.arg in opciones:
                    raise ErrorAlumno("En print puedes indicar sep y end una vez cada uno.")
                opciones[k.arg] = valor(k.value)
            return mostrar(*args, **opciones)
        if n.keywords:
            raise ErrorAlumno("Escribe los argumentos en orden.")
        if f.id == "input":
            if len(args) > 1 or leidas >= 8:
                raise ErrorAlumno("Usa un mensaje por input y hasta ocho lecturas.")
            pregunta = str(args[0]) if args else ""
            if leidas == len(respuestas):
                raise FaltaRespuesta(pregunta, salida.getvalue())
            respuesta = respuestas[leidas]
            leidas += 1
            mostrar(pregunta, end="")
            if eco:
                mostrar(respuesta)
            return respuesta
        if f.id in FUNCIONES:
            # Evita el constructor type(nombre, bases, atributos) y conversiones ajenas al curso.
            if len(args) != (2 if f.id == "isinstance" else 1):
                raise ErrorAlumno("Revisa la cantidad de argumentos de " + f.id + ".")
            return limitar(FUNCIONES[f.id](*args))
        raise ErrorAlumno("Revisa el nombre de la función. Usa las funciones de Foundations I.")

    def valor(n):
        if isinstance(n, ast.Constant) and type(n.value) in (str, int, float, bool, type(None)):
            return limitar(n.value)
        if isinstance(n, ast.Name):
            if n.id in nombres:
                return nombres[n.id]
            if n.id in TIPOS:
                return TIPOS[n.id]
            raise ErrorAlumno("NameError · Define «" + n.id[:36] + "» antes de usarlo o pon el texto entre comillas.")
        if isinstance(n, ast.UnaryOp):
            a = valor(n.operand)
            if isinstance(n.op, ast.Not):
                return not a
            if isinstance(n.op, (ast.USub, ast.UAdd)):
                return -a if isinstance(n.op, ast.USub) else +a
        if isinstance(n, ast.BoolOp):
            for parte in n.values:
                v = valor(parte)
                if bool(v) == isinstance(n.op, ast.Or):
                    return v
            return v
        if isinstance(n, ast.Compare):
            a = valor(n.left)
            for op, derecha in zip(n.ops, n.comparators):
                if type(op) not in COMPARAR:
                    raise ErrorAlumno("Usa un operador de comparación del curso.")
                b = valor(derecha)
                if not COMPARAR[type(op)](a, b):
                    return False
                a = b
            return True
        if isinstance(n, ast.BinOp) and type(n.op) in OPERACIONES:
            a, b = valor(n.left), valor(n.right)
            if isinstance(n.op, ast.Mult) and (isinstance(a, str) or isinstance(b, str)):
                veces = b if isinstance(a, str) else a
                if not isinstance(veces, int) or abs(veces) > MAX:
                    raise ErrorAlumno("Multiplica el texto por un entero pequeño.")
                if len(a if isinstance(a, str) else b) * veces > MAX:
                    raise ErrorAlumno("La repetición genera demasiado texto.")
            if isinstance(n.op, ast.Pow) and (not isinstance(b, (int, float)) or abs(b) > 256):
                raise ErrorAlumno("Elige un exponente de hasta 256 para esta prueba.")
            if isinstance(n.op, ast.Mod) and isinstance(a, str):
                raise ErrorAlumno("Usa + para unir texto o * para repetirlo.")
            return limitar(OPERACIONES[type(n.op)](a, b))
        if isinstance(n, ast.Call):
            return llamar(n)
        raise ErrorAlumno("En este editor usa variables, operaciones y las funciones de Foundations I.")

    try:
        arbol = ast.parse(codigo)
        if sum(1 for _ in ast.walk(arbol)) > 1600:
            raise ErrorAlumno("Reduce el programa a las instrucciones del reto.")
        for instruccion in arbol.body:
            linea = instruccion.lineno
            if isinstance(instruccion, ast.Expr):
                valor(instruccion.value)
            elif (isinstance(instruccion, ast.Assign) and len(instruccion.targets) == 1
                  and isinstance(instruccion.targets[0], ast.Name)):
                nombres[instruccion.targets[0].id] = valor(instruccion.value)
            else:
                raise ErrorAlumno("Usa una asignación por línea o una llamada a una función del curso.")
        return salida.getvalue()
    except SyntaxError as exc:
        raise ErrorAlumno(f"Línea {exc.lineno} · SyntaxError. Revisa comillas, comas y paréntesis.") from exc
    except ErrorAlumno as exc:
        raise ErrorAlumno(f"Línea {linea} · {exc}") from exc
    except ZeroDivisionError as exc:
        raise ErrorAlumno(f"Línea {linea} · ZeroDivisionError. Revisa si el divisor es cero.") from exc
    except ValueError as exc:
        raise ErrorAlumno(f"Línea {linea} · ValueError. Revisa el texto que quieres convertir en número.") from exc
    except (TypeError, OverflowError, RecursionError) as exc:
        raise ErrorAlumno(f"Línea {linea} · {type(exc).__name__}. Revisa los argumentos y las operaciones.") from exc
