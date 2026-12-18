"""Comprueba datos, dependencias y salida sin modificar el archivo del estudiante."""
import ast
from .criterios import TITULO, SALUDO


def pantalla3(etapa, signo="="):
    ancho = 48 if etapa == 3 else 44
    titulo = TITULO + ("", " v1.0", " v1.1")[etapa-1]
    return "\n".join([signo*ancho, titulo.center(ancho), signo*ancho, "", SALUDO])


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


def evaluar_variables(clave, salida, archivo, etapa):
    datos, prints = estructura(archivo)
    ancho = 48 if etapa==3 else 44
    version = "1.1" if etapa==3 else "1.0"
    filas = salida.splitlines()
    signo = filas[0][:1] if filas else ""
    esperadas = pantalla3(etapa,signo).splitlines()
    yield literal(datos,"ancho",ancho), f"Define ancho una sola vez como el entero {ancho}, sin comillas."
    yield len(prints)==5 and len(filas)==5, "Usa cinco llamadas a print para las cinco líneas de la unidad 02."
    if len(prints)!=5 or len(filas)!=5:
        return
    def barra(c):
        if len(c.args)!=1:
            return False
        expr=c.args[0]
        if isinstance(expr,ast.Name) and len(datos.get(expr.id,[]))==1:
            expr=datos[expr.id][0]
        return (isinstance(expr,ast.BinOp) and isinstance(expr.op,ast.Mult)
                and any(getattr(a,"id",None)=="ancho" for a in (expr.left,expr.right)))
    yield barra(prints[0]) and barra(prints[2]), "Multiplica el símbolo por ancho en las dos barras."
    yield signo in ("=","-","*") and filas[0]==filas[2]==signo*ancho, f"Las barras deben ser iguales y medir {ancho}."
    centro=prints[1].args[0] if len(prints[1].args)==1 else None
    centra=(isinstance(centro,ast.Call) and getattr(centro.func,"attr",None)=="center"
            and len(centro.args)>=1 and getattr(centro.args[0],"id",None)=="ancho")
    yield centra, "Usa .center(ancho) dentro del segundo print."
    yield filas[1]==esperadas[1], f"Revisa el título y sus márgenes. Debe mostrar {esperadas[1].strip()} centrado."
    yield filas[3:]==esperadas[3:], "Conserva la línea vacía y el saludo de la unidad 02."
    if clave!="3.1":
        yield literal(datos,"nombre",TITULO), "Asigna el nombre original sin incluir la versión."
        yield literal(datos,"version",version), f'Usa version = "{version}" una sola vez, sin la v.'
        titulos=datos.get("titulo",[])
        yield (len(titulos)==1 and partes(titulos[0])==["nombre",(" v",),"version"]
               and centra and getattr(centro.func.value,"id",None)=="titulo"), (
            'Construye titulo con nombre, el texto " v" y version usando +. Centra titulo en la segunda línea.')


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
