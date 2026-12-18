"""Comprueba datos, dependencias y salida sin modificar el archivo del estudiante."""
import ast
import hashlib


CONFIG = dict(nombre="PYTHON COMMAND CENTER", version="1.1", usuario="Rene",
              entorno="Desarrollo", ancho=48)
NUEVA = dict(nombre="ORIGAMI TERMINAL", version="2.0", usuario="Sofia",
             entorno="Producción", ancho=56)
CARGAS = ["herramientas", "configuración", "servicios"]


def pantalla3(etapa, datos=None):
    if datos is None:
        datos = NUEVA if etapa == 4 else CONFIG
    ancho = datos["ancho"]
    barra = "=" * ancho
    titulo = datos["nombre"] + " v" + datos["version"]
    filas = [barra, titulo.center(ancho), barra, "", "INFORMACIÓN DEL SISTEMA", "-" * ancho,
             "Aplicación : " + datos["nombre"], "Versión    : " + datos["version"],
             "Usuario    : " + datos["usuario"], "Entorno    : " + datos["entorno"]]
    if etapa >= 2:
        filas.extend(["", "INICIANDO SISTEMA", "-" * ancho, "Estado     : Iniciando",
                      "Módulos    : 0", "", *["Cargando " + c + "..." for c in CARGAS],
                      "", "Estado     : Operativo", "Módulos    : 3"])
    if etapa >= 3:
        filas.extend(["", barra, "Bienvenido, " + datos["usuario"] + ".",
                      "Tu centro de comandos está listo.", barra])
    return "\n".join(filas)


def firma_programa(archivo, campos=CONFIG):
    """Compara instrucciones ignorando comentarios, formato y los valores configurables."""
    arbol = ast.parse(archivo.read_text(encoding="utf8"))
    for n in arbol.body:
        if (isinstance(n, ast.Assign) and len(n.targets) == 1
                and getattr(n.targets[0], "id", None) in campos and isinstance(n.value, ast.Constant)):
            n.value = ast.Constant(None)
    return hashlib.sha256(ast.dump(arbol).encode()).hexdigest()


def estructura(archivo):
    asignaciones = {}
    impresiones = []
    for n in ast.parse(archivo.read_text(encoding="utf8")).body:
        if isinstance(n, ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0], ast.Name):
            asignaciones.setdefault(n.targets[0].id, []).append(n.value)
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func,"id",None)=="print":
            impresiones.append(n.value)
    return asignaciones, impresiones


def usa(expr, nombre):
    return any(isinstance(n,ast.Name) and n.id==nombre for n in ast.walk(expr))


def literal(datos, nombre, valor):
    valores = datos.get(nombre, [])
    return len(valores)==1 and isinstance(valores[0], ast.Constant) and valores[0].value==valor


def partes(n):
    if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add):
        return partes(n.left)+partes(n.right)
    return [getattr(n,"id",None) if isinstance(n,ast.Name) else (getattr(n,"value",None),)]


def evaluar_variables(clave, salida, archivo, etapa, base=None):
    datos, impresiones = estructura(archivo)
    esperado = pantalla3(etapa).splitlines()
    filas = salida.splitlines()

    def lee(i, nombre):
        return i < len(impresiones) and usa(impresiones[i], nombre)

    def valor(nombre):
        return datos[nombre][0] if len(datos.get(nombre, [])) == 1 else None

    def repite(expr):
        return (isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Mult)
                and usa(expr, "ancho"))

    def marco(i, nombre):
        if i >= len(impresiones) or not impresiones[i].args:
            return False
        expr = impresiones[i].args[0]
        if etapa < 3 and repite(expr):
            return True
        return getattr(expr, "id", None) == nombre and repite(valor(nombre))

    config = NUEVA if etapa == 4 else CONFIG
    faltan = [k for k, v in config.items() if not literal(datos, k, v)]
    yield not faltan, ("Revisa las asignaciones de " + ", ".join(faltan) if faltan
                       else "Configuración centralizada")
    centro = impresiones[1].args[0] if len(impresiones) > 1 and impresiones[1].args else None
    centrado = (isinstance(centro, ast.Call) and getattr(centro.func, "attr", None) == "center"
                and centro.args and getattr(centro.args[0], "id", None) == "ancho")
    titulo = centro.func.value if centrado else None
    if getattr(titulo, "id", None) == "titulo":
        titulo = valor("titulo")
    elif etapa >= 3:
        titulo = None
    yield (titulo is not None and usa(titulo, "nombre") and usa(titulo, "version")
           and marco(0, "barra") and marco(2, "barra") and marco(5, "separador")), (
           "Cabecera dinámica · centra el título con ancho y genera las líneas por repetición.")
    yield (all(lee(i, k) for i, k in enumerate(list(config)[:4], 6))
           and filas[:10] == esperado[:10] and len(impresiones) == len(esperado) and len(filas) == len(esperado)), "Información del sistema · usa las cuatro variables y alinea las etiquetas."
    if etapa >= 2:
        estados = datos.get("estado", [])
        pasos = datos.get("modulos", [])
        inicio = (len(impresiones) >= 22 and len(estados) == 2 and len(pasos) == 4
                  and getattr(estados[0], "value", None) == "Iniciando"
                  and getattr(pasos[0], "value", None) == 0 and lee(13, "estado") and lee(14, "modulos"))
        yield inicio and marco(12, "separador") and filas[10:16] == esperado[10:16], (
            "Estado inicial · muestra estado y modulos antes de la primera carga.")
        yield (inicio and lee(21, "modulos") and all(
            partes(paso) == ["modulos", (1,)]
            and impresiones[i].lineno < paso.lineno < impresiones[i+1].lineno
            for i, paso in enumerate(pasos[1:], 16))), (
            "Contador · escribe modulos = modulos + 1 justo después de cada carga.")
        yield (inicio and pasos[-1].lineno < estados[-1].lineno < impresiones[20].lineno
               and lee(20, "estado") and filas[16:22] == esperado[16:22]), (
            "Reasignación · cambia estado a Operativo tras la tercera carga y muestra ambos valores.")
    if etapa >= 3:
        yield (valor("saludo") is not None and usa(valor("saludo"), "usuario")
               and lee(24, "saludo") and marco(23, "barra") and marco(26, "barra")
               and filas[22:] == esperado[22:]), (
            "Cierre personalizado · usa saludo con usuario entre dos barras.")
    if etapa == 4:
        yield bool(base and base == firma_programa(archivo)), (
            "Cambio de configuración · conserva las instrucciones aprobadas en 3.3." if base
            else "Primero aprueba python3 comprobar.py 3.3 con la configuración original.")
    if len(filas) != len(esperado) or len(impresiones) != len(esperado):
        yield False, "Compara las líneas con el ejemplo. Usa un print por línea, también para las vacías."


def tecnica(clave, archivo):
    d, llamadas=estructura(archivo)
    def lee(i,nombre):
        return len(llamadas)>i and usa(llamadas[i],nombre)
    def paso(n,i=0):
        return d.get(n,[])[i] if len(d.get(n,[]))>i else ast.Constant(None)
    def cambio(n):
        return (len(d.get(n,[]))==2 and len(llamadas)==2 and lee(0,n) and lee(1,n)
                and paso(n).lineno < llamadas[0].lineno < paso(n,1).lineno < llamadas[1].lineno)
    def anterior(n):
        return (len(d.get(n,[]))==2 and getattr(paso("anterior"),"id",None)==n
                and paso(n).lineno < paso("anterior").lineno < paso(n,1).lineno
                and lee(0,"anterior") and lee(0,n))
    if clave=="03.1":
        return literal(d,"ancho",8) and lee(0,"ancho")
    if clave=="03.2":
        return literal(d,"nombre","Orbita") and lee(0,"nombre") and len(llamadas[0].args)==2
    if clave=="03.3":
        return literal(d,"ancho_total",10) and lee(0,"ancho_total")
    if clave=="03.4":
        return literal(d,"ancho",5) and isinstance(getattr(paso("barra"),"op",None),ast.Mult) and usa(paso("barra"),"ancho") and lee(0,"barra")
    if clave=="03.5":
        return cambio("modo")
    if clave=="03.6":
        return (len(d.get("puntos",[]))==2 and getattr(paso("puntos"),"value",None)==7
                and isinstance(getattr(paso("puntos",1),"op",None),ast.Add)
                and usa(paso("puntos",1),"puntos") and lee(0,"puntos"))
    if clave=="03.7":
        return anterior("version")
    if clave=="03.8":
        return (literal(d,"ancho",12) and literal(d,"version","2") and literal(d,"nombre","LAB")
                and partes(paso("titulo"))==["nombre",(" v",),"version"]
                and lee(0,"titulo") and lee(0,"ancho"))
    return anterior("sala")
