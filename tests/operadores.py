"""Unidad 05. Contrasta las fórmulas del panel y su salida con el perfil anterior."""
import ast
from .variables import estructura, firma_programa, usa
from .tipos import pantalla4

NOMBRES = ("suma", "resta", "producto", "division", "grupos", "resto", "potencia",
           "promedio", "mayor", "exacto", "disponible", "revisar")
ETIQUETAS = ("Suma", "Resta", "Producto", "División", "Grupos completos", "Resto",
             "Potencia", "Promedio", "Producto mayor", "Reparto exacto", "Disponible", "Revisar")
FORMULAS = (
    ("primero + segundo", "segundo + primero"), ("primero - segundo",),
    ("primero * segundo", "segundo * primero"), ("primero / segundo",),
    ("primero // segundo",), ("primero % segundo",), ("primero ** segundo",),
    ("(primero + segundo) / 2", "(segundo + primero) / 2", "suma / 2"),
    ("producto > suma", "suma < producto"), ("resto == 0", "0 == resto"),
    ("en_marcha and 8 <= limite", "en_marcha and limite >= 8",
     "8 <= limite and en_marcha", "limite >= 8 and en_marcha"),
    ("not disponible or not exacto", "not exacto or not disponible"),
)


def firma_calculo(archivo):
    return firma_programa(archivo, ("primero", "segundo"))


def operandos(etapa):
    return (17, 4) if etapa == 4 else (10, 5)


def pantalla5(etapa, valores_entrada=None):
    a, b = valores_entrada or operandos(etapa)
    valores = [a + b, a - b, a * b, a / b]
    if etapa >= 2:
        valores.extend([a // b, a % b, a ** b, (a + b) / 2])
    if etapa >= 3:
        exacto = a % b == 0
        valores.extend([a * b > a + b, exacto, True, not exacto])
    lineas = [pantalla4(4), "", "CALCULADORA", "-" * 64, f"Valores: {a} {b}"]
    lineas.extend(f"{t}: {v}" for t, v in zip(ETIQUETAS, valores))
    return "\n".join(lineas)


def coincide(expr, opciones):
    return expr is not None and any(
        ast.dump(expr) == ast.dump(ast.parse(texto, mode="eval").body) for texto in opciones)


def evaluar_operadores(salida, archivo, etapa, base):
    datos, impresiones = estructura(archivo)
    esperado = pantalla5(etapa).splitlines()
    filas = salida.splitlines()
    inicio = len(pantalla4(4).splitlines())
    resultados = inicio + 4

    def valor(nombre):
        vs = datos.get(nombre, [])
        return vs[0] if len(vs) == 1 else None

    def lee(i, nombre):
        return i < len(impresiones) and usa(impresiones[i], nombre)

    def grupo(desde, hasta):
        for i in range(desde, hasta):
            nombre = NOMBRES[i]
            linea = resultados + i
            if not (coincide(valor(nombre), FORMULAS[i]) and lee(linea, nombre)
                    and linea < len(filas) and filas[linea] == esperado[linea]):
                return False, f"Revisa {nombre}, su operación y la línea «{esperado[linea]}»."
        return True, "Operaciones verificadas · " + ", ".join(NOMBRES[desde:hasta])

    yield (filas[:inicio] == esperado[:inicio] and len(impresiones) == len(esperado)
           and len(filas) == len(esperado)), (
        "Conserva la salida de la misión 04 y usa un print por línea, incluidas las vacías.")
    a, b = operandos(etapa)
    yield (coincide(valor("primero"), [str(a)]) and coincide(valor("segundo"), [str(b)])
           and lee(inicio+2, "separador") and lee(inicio+3, "primero") and lee(inicio+3, "segundo")
           and filas[inicio:resultados] == esperado[inicio:resultados]), (
        f"Usa primero = {a} y segundo = {b}. Revisa CALCULADORA, separador y Valores.")
    yield grupo(0, 4)
    if etapa >= 2:
        yield grupo(4, 7)
        yield grupo(7, 8)
    if etapa >= 3:
        yield grupo(8, 10)
        yield grupo(10, 12)
    if etapa == 4:
        yield bool(base and firma_calculo(archivo) == base), (
            "Cambia solo primero y segundo respecto de 5.3." if base else
            "Aprueba primero python3 comprobar.py 5.3 con 10 y 5.")


# Los laboratorios verifican las expresiones, además de la salida de Python.
LABS = {
    "05.1": ({"a": 9, "b": 4}, ["a + b", "a - b", "a * b"]),
    "05.2": ({"total": 15, "partes": 4, "cuota": "total / partes"}, ["cuota"]),
    "05.3": ({"total": 23, "tamano": 6}, ["total // tamano", "total % tamano"]),
    "05.4": ({"base": 2, "rondas": 5}, ["base ** rondas"]),
    "05.5": ({"a": 14, "b": 6}, ["(a + b) / 2"]),
    "05.6": ({"resto": 2, "limite": 8}, ["resto == 0", "8 <= limite"]),
    "05.7": ({"activa": True, "limite": 6}, ["activa and 8 <= limite", "not activa or 8 > limite"]),
    "05.8": ({"a": 12, "b": 0}, ["b != 0 and a % b == 0"]),
    "extra05": ({"piezas": 29, "caja": 6}, ["piezas // caja", "piezas % caja", "piezas % caja != 0"]),
}


def tecnica5(clave, archivo):
    datos, prints = estructura(archivo)
    nombres, argumentos = LABS[clave]
    if len(prints) != 1 or len(prints[0].args) != len(argumentos):
        return False
    for nombre, valor in nombres.items():
        if len(datos.get(nombre, [])) != 1 or not coincide(datos[nombre][0], [str(valor)]):
            return False
    return all(coincide(expr, [texto]) for expr, texto in zip(prints[0].args, argumentos))
