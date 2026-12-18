"""Unidad 06. Entradas simuladas por stdin y comprobación de la salida sin eco."""
import ast
from .variables import estructura, usa
from .operadores import pantalla5, coincide
from .tipos import pantalla4

SESIONES = [("Ana Sol", 17, 4), ("Leo", 10, 5), ("Inés", 3, 5)]
DATOS = {
    "06.1": [""], "06.2": ["Lima"], "06.3": ["Leo"], "06.4": ["0042"],
    "06.5": ["009"], "06.6": ["0.75"], "06.7": ["19", "4"], "06.8": ["0"],
    "extra06": ["Lima", "4"],
}


def casos(etapa):
    if etapa == 1:
        return [("Nora", 17, 4)]
    return SESIONES if etapa == 4 else [SESIONES[1]]


def entrada_prueba(valores):
    return "".join(str(v) + "\n" for v in valores)


def pantalla6(etapa, datos):
    nombre, a, b = datos
    ficha = pantalla4(4)
    calculadora = pantalla5(4, (a, b))[len(ficha)+1:]
    preguntas = "Piezas: Por grupo: " if etapa >= 2 else ""
    salida = "Nombre: " + ficha.replace("Sofia", nombre) + "\n" + preguntas + calculadora
    if etapa >= 3:
        salida += f"\nInforme de {nombre} | Grupos: {a // b} | Resto: {a % b}"
    return salida


def lecturas(archivo):
    arbol = ast.parse(archivo.read_text(encoding="utf8"))
    llamadas = [n for n in ast.walk(arbol) if isinstance(n, ast.Call)
                and getattr(n.func, "id", None) == "input"]
    return sorted(llamadas, key=lambda n: (n.lineno, n.col_offset))


def evaluar_entrada(archivo, etapa, salidas, misma_version):
    datos, prints = estructura(archivo)
    preguntas = ["Nombre: ", "Piezas: ", "Por grupo: "][:1 if etapa == 1 else 3]
    llamadas = lecturas(archivo)
    yield (len(llamadas) == len(preguntas) and all(
        coincide(n, [f"input({t!r})"]) for n, t in zip(llamadas, preguntas))), (
        "Revisa las llamadas a input en orden y el espacio final de cada mensaje: " + repr(preguntas))

    def valor(nombre):
        valores = datos.get(nombre, [])
        return valores[0] if len(valores) == 1 else None

    def convertido(nombre, mensaje):
        expr = valor(nombre)
        if not isinstance(expr, ast.Call) or getattr(expr.func, "id", None) != "int" or len(expr.args) != 1:
            return False
        fuente = expr.args[0]
        if isinstance(fuente, ast.Name):
            fuente = valor(fuente.id)
        return coincide(fuente, [f"input({mensaje!r})"])

    esperadas = [pantalla6(etapa, d) for d in casos(etapa)]
    filas = [s.removesuffix("\n").split("\n") for s in salidas]
    metas = [s.split("\n") for s in esperadas]
    inicio = len(pantalla4(4).splitlines())
    yield (coincide(valor("usuario"), ['input("Nombre: ")']) and valor("saludo") is not None
           and usa(valor("saludo"), "usuario") and all(f[:inicio] == m[:inicio] for f, m in zip(filas, metas))), (
        "Lee usuario antes de la ficha y úsalo para construir saludo. Conserva el perfil de la unidad 05.")
    if etapa >= 2:
        yield convertido("primero", "Piezas: ") and convertido("segundo", "Por grupo: "), (
            "Convierte con int las respuestas de Piezas y Por grupo y guárdalas en primero y segundo.")
    fin = -1 if etapa >= 3 else None
    yield all(f[inicio:fin] == m[inicio:fin] for f, m in zip(filas, metas)), (
        "Comprueba el orden de las preguntas y conserva los resultados de la calculadora.")
    if etapa >= 3:
        yield (bool(prints) and all(usa(prints[-1], n) for n in ("usuario", "grupos", "resto"))
               and all(f[-1] == m[-1] for f, m in zip(filas, metas))), (
            "Termina con un print que use usuario, grupos y resto en el informe.")
    if etapa == 4:
        for i, (f, m) in enumerate(zip(filas, metas)):
            yield misma_version and f == m, (f"Sesión de {SESIONES[i][0]} · comprueba los resultados."
                if misma_version else "Aprueba 6.3 con este mismo archivo antes de la misión final.")


def tecnica6(clave, archivo):
    datos, prints = estructura(archivo)
    if len(lecturas(archivo)) != len(DATOS[clave]) or not prints:
        return False
    def asigna(nombre, codigo):
        return len(datos.get(nombre, [])) == 1 and coincide(datos[nombre][0], [codigo])
    def utiliza(*nombres):
        return all(any(usa(p, nombre) for p in prints) for nombre in nombres)
    if clave == "06.1":
        return len(prints) == 2 and prints[0].lineno < lecturas(archivo)[0].lineno < prints[1].lineno
    if clave == "06.2":
        return asigna("ciudad", 'input("Ciudad: ")') and utiliza("ciudad")
    if clave == "06.3":
        return asigna("nombre", "input()") and len(prints) == 2 and all(usa(p, "nombre") for p in prints)
    if clave == "06.4":
        return asigna("codigo", "input()") and any(coincide(n, ["len(codigo)"]) for n in ast.walk(prints[0]))
    if clave == "06.5":
        return asigna("n", "int(input())") and utiliza("n")
    if clave == "06.6":
        return asigna("pausa", "float(input())") and utiliza("pausa")
    if clave == "06.7":
        return all(asigna(n, "int(input())") for n in ("total", "grupo")) and utiliza("total", "grupo")
    if clave == "06.8":
        return asigna("n", "int(input())") and coincide(prints[0], ["print(n != 0 and 12 % n == 0)"])
    return asigna("destino", "input()") and asigna("cajas", "int(input())") and utiliza("destino", "cajas")


def empaquetar_terminal(raiz, huella):
    """Conservar solo la versión comprobada y una guía, sin archivos de entorno."""
    from hashlib import sha256
    from io import BytesIO
    from zipfile import ZipFile, ZIP_DEFLATED

    archivo = raiz / "main.py"
    if archivo.is_symlink():
        raise OSError("Usa un main.py local en la carpeta del proyecto.")
    codigo = archivo.read_bytes()
    if sha256(codigo).hexdigest() != huella:
        raise OSError("El archivo cambió. Vuelve a comprobar 6.3 y 6.")
    guia = """# Python Foundations I · Terminal interactiva

Extrae el ZIP en una carpeta nueva. Abre la terminal en la carpeta de main.py.
Necesitas Python 3.11 o posterior. Ejecuta python3 main.py (en Windows, py -3 main.py).
No necesitas la plataforma ni paquetes adicionales.

Escribe tu nombre, la cantidad de piezas y cuántas van en cada grupo.
Usa enteros positivos y pulsa Enter después de cada dato.
Para repetir el informe, vuelve a ejecutar el programa.

| Nombre | Piezas | Por grupo | Grupos completos | Resto |
| --- | --- | --- | --- | --- |
"""
    for nombre, a, b in [*SESIONES, ("Luz", 20, 4)]:
        guia += f"| {nombre} | {a} | {b} | {a // b} | {a % b} |\n"
    guia += """
En Foundations II sigue editando el main.py del repositorio original.
Conserva este ZIP como copia de tu entrega. No incluye el servidor ni el comprobador.
"""
    paquete = BytesIO()
    with ZipFile(paquete, "w", ZIP_DEFLATED) as z:
        z.writestr("main.py", codigo)
        z.writestr("README.md", guia)
    for i in range(1, 10001):
        destino = raiz / ("Terminal-Interactiva" + (f"-{i}" if i > 1 else "") + ".zip")
        try:
            with destino.open("xb") as f:
                f.write(paquete.getvalue())
            return destino.name
        except FileExistsError:
            continue
    raise OSError("Hay demasiadas entregas en esta carpeta.")
