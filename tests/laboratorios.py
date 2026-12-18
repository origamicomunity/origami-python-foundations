"""Contrasta la salida real y la técnica pedida en cada laboratorio."""
import ast
from .variables import tecnica
from .tipos import tecnica4
from .operadores import tecnica5
from .entrada import tecnica6
from .condicionales import tecnica7
from .bucles import tecnica8
from .funciones import tecnica9
from .entrega import tecnica12
from .calidad import tecnica11
from .validacion import tecnica10

OBJETIVOS = {
    "12.1":"3", "12.2":"__main__", "12.3":"7.0", "12.4":"4", "12.5":"0\n3",
    "12.6":"OK", "12.7":"Ana → 1 → 5", "12.8":"menu.py\npruebas.py", "extra12":"Listo",
    "11.1":"8", "11.2":"7", "11.3":"9.0", "11.4":"5", "11.5":"Inicio",
    "11.6":"True\nFalse", "11.7":"OK", "11.8":"3 casos", "extra11":"Listo",
    "10.1":"7", "10.2":"-2.5", "10.3":"Error", "10.4":"8", "10.5":"0",
    "10.6":"2\n5", "10.7":"Revisar", "10.8":"2", "extra10":"4",
    "09.1": 'Listo\nListo',
    "09.2": 'Uno\nDos',
    "09.3": '===\n=====',
    "09.4": '24',
    "09.5": '10\n9',
    "09.6": 'None\n2',
    "09.7": '11 5',
    "09.8": '9',
    "extra09": 'Ninguna\nB',
    "08.1": '3',
    "08.2": 'A C',
    "08.3": "['X', 'B']",
    "08.4": 'A\nB\nFin',
    "08.5": '1 Abrir\n2 Salir',
    "08.6": '3\n2\n1',
    "08.7": '0\n2\n3',
    "08.8": '2\nB',
    "extra08": '[1, 2, 3]',
    "07.1": 'Revisar\nFin',
    "07.2": 'Calcular',
    "07.3": 'Inicio\nDatos\nFin',
    "07.4": 'Revisar',
    "07.5": 'Adiós',
    "07.6": 'Visitante',
    "07.7": 'Revisar',
    "07.8": 'Revisar',
    "extra07": 'Normal',
    "06.1": 'Inicio\nFin',
    "06.2": 'Ciudad: Lima',
    "06.3": 'Leo\nHola, Leo',
    "06.4": '0042 4',
    "06.5": '10',
    "06.6": '1.5',
    "06.7": '4 3',
    "06.8": 'False',
    "extra06": 'Lima 24',
    "05.1": '13 5 36',
    "05.2": '3.75',
    "05.3": '3 5',
    "05.4": '32',
    "05.5": '10.0',
    "05.6": 'False True',
    "05.7": 'False True',
    "05.8": 'False',
    "extra05": '4 5 True',
    "04.1": "<class 'str'>",
    "04.2": 'ID-007',
    "04.3": '++++',
    "04.4": '1.5',
    "04.5": 'Cupo 12',
    "04.6": 'True False',
    "04.7": "<class 'NoneType'>\nFalse",
    "04.8": '-2 0',
    "extra04": '2.5 kg',
    "03.1": "8",
    "03.2": "nombre Orbita",
    "03.3": "10",
    "03.4": "+++++",
    "03.5": "prueba\nlisto",
    "03.6": "10",
    "03.7": "A B",
    "03.8": "...LAB v2...",
    "extra03": "Norte -> Sur",
    "02.1": "| OK |",
    "02.2": "10",
    "02.3": "------------",
    "02.4": "[======]",
    "02.5": "CENTRAL",
    "02.6": "....OK....",
    "02.7": "---GO---",
    "02.8": "14 14",
    "extra02": "++++++++++\n...LAB....\n++++++++++",
    "01.1": "Centro\nListo\nHola", "01.2": "Abierto\nCerrado",
    "01.3": 'Pulsa "Inicio"', "01.4": "10 + 5\n15", "01.5": "Opciones 5",
    "01.6": "12/11/2026", "01.7": "Modo local\nListo", "01.8": "Inicio\nNone",
    "extra": "1. Saludar – disponible",
}


def evaluar_lab(clave, salida, archivo):
    esperado = OBJETIVOS[clave]
    coincide = salida in (esperado, esperado+"\n")
    mensaje = "La salida coincide."
    if not coincide:
        real = salida.removesuffix("\n")
        if not salida:
            mensaje = "El archivo no muestra texto. Guarda los cambios y revisa los paréntesis de print."
        elif real.replace(" ", "") == esperado.replace(" ", ""):
            mensaje = ("Falta un espacio." if len(real)<len(esperado) else "Comprueba la posición de los espacios.")
            if clave=="01.7":
                mensaje += " Revisa el valor de end al terminar la primera llamada."
        elif real.count("\n") != esperado.count("\n"):
            mensaje = "Revisa los saltos de línea. Cada llamada añade uno salvo que cambies end."
        else:
            numero = next((i for i,(a,b) in enumerate(zip(real.split("\n"),esperado.split("\n")),1) if a!=b),1)
            mensaje = f"La primera diferencia aparece en la línea {numero}. Compara el orden, los signos y las mayúsculas."
    yield coincide, mensaje
    if clave.startswith("12.") or clave == "extra12":
        yield tecnica12(clave, archivo), "Revisa la técnica y los nombres indicados en el laboratorio."
        return
    if clave.startswith("11.") or clave == "extra11":
        yield tecnica11(clave, archivo), "Revisa la técnica, las anotaciones y los nombres del laboratorio."
        return
    if clave.startswith("10.") or clave == "extra10":
        yield tecnica10(clave, archivo), "Revisa la técnica de validación indicada en la consigna."
        return
    if clave.startswith("09.") or clave == "extra09":
        yield tecnica9(clave, archivo), "Revisa el nombre de la función, sus llamadas y la técnica indicada."
        return
    if clave.startswith("08.") or clave == "extra08":
        yield tecnica8(clave, archivo), "Revisa los nombres y las operaciones que pide el laboratorio."
        return
    if clave.startswith("07.") or clave == "extra07":
        yield tecnica7(clave, archivo), "Revisa la sangría, la condición y las ramas de la consigna."
        return
    if clave.startswith("06.") or clave == "extra06":
        yield tecnica6(clave, archivo), "Comprueba la cantidad de lecturas, los nombres y las conversiones indicadas."
        return
    if clave.startswith("05.") or clave == "extra05":
        yield tecnica5(clave, archivo), "Comprueba los nombres, los operadores y el orden de los argumentos de print."
        return
    if clave.startswith("04.") or clave == "extra04":
        yield tecnica4(clave, archivo), "Revisa los nombres y las conversiones de la consigna. Imprime el valor calculado."
        return
    if clave.startswith("03.") or clave=="extra03":
        yield tecnica(clave,archivo), "Revisa los nombres indicados, el orden de las asignaciones y qué variables lee print."
        return
    tree = ast.parse(archivo.read_text(encoding="utf8"))
    def llamada(n):
        return isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'print'
    calls = [n.value for n in tree.body if isinstance(n, ast.Expr) and llamada(n.value)]
    def usa(n, key):
        return any(k.arg == key for k in n.keywords)
    if clave.startswith("02.") or clave=="extra02":
        args = [a for c in calls for a in c.args]
        nodos = [n for a in args for n in ast.walk(a)]
        metodos = [n.func.attr for n in nodos if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        ops = [type(n.op) for n in nodos if isinstance(n,ast.BinOp)]
        medidas = sum(isinstance(n,ast.Call) and getattr(n.func,"id",None)=="len" for n in nodos)
        textos = [n.value for n in nodos if isinstance(n,ast.Constant) and isinstance(n.value,str)]
        if clave=="extra02":
            yield len(calls)==3 and ops.count(ast.Mult)==2 and "center" in metodos, "Usa tres print, dos repeticiones y un centrado."
            return
        yield len(calls)==1, "Usa una sola llamada a print."
        yield {
            "02.1": (len(args)==1 and esperado in textos, "Escribe los espacios dentro de una sola cadena."),
            "02.2": (medidas==1 and "MODO LOCAL" in textos, "Mide MODO LOCAL con len."),
            "02.3": (ast.Mult in ops and "-" in textos, "Repite un guion con *."),
            "02.4": (len(args)==1 and ast.Mult in ops and ast.Add in ops, "Combina + y * en un argumento."),
            "02.5": ("Central" in textos and "upper" in metodos, "Aplica upper a Central."),
            "02.6": ("OK" in textos and "center" in metodos, "Aplica center a OK."),
            "02.7": ("  GO " in textos and {"strip","center"}<=set(metodos), "Conserva la cadena original y usa strip y center."),
            "02.8": (medidas==2 and "center" in metodos and ast.Mult in ops and "INICIO" in textos, "Mide ambas expresiones con len.")
        }[clave]
    elif clave in ("01.1", "01.2", "01.3"):
        cantidad = 4-int(clave[-1])
        yield len(calls) == cantidad, f"Llamadas directas a print esperadas en este ejercicio · {cantidad}."
    elif clave == "01.4":
        yield any(isinstance(x, ast.BinOp) and isinstance(x.op, ast.Add)
                  and all(isinstance(a, ast.Constant) for a in (x.left, x.right))
                  and (x.left.value,x.right.value) in [(10,5),(5,10)]
                  for c in calls for x in c.args), "Calcula 10 + 5 dentro de print sin comillas."
    elif clave == "01.5":
        yield len(calls)==1 and len(calls[0].args)==2 and isinstance(calls[0].args[1],ast.Constant) and calls[0].args[1].value==5, "Entrega dos argumentos en una llamada. Usa el número 5 como segundo valor."
    elif clave == "01.6":
        yield (len(calls)==1 and usa(calls[0],"sep") and
               [getattr(a,'value',None) for a in calls[0].args]==[12,11,2026]), "Pasa los tres números por separado y usa sep."
    elif clave == "01.7":
        yield len(calls)==3 and usa(calls[0],"end"), "Usa tres llamadas y ajusta end en la primera."
    elif clave == "01.8":
        yield any(any(llamada(a) for a in c.args) for c in calls), "Coloca una llamada a print dentro de otra."
    else:
        yield len(calls)==2 and usa(calls[0],"sep") and usa(calls[0],"end") and len(calls[0].args)==2, "Utiliza dos llamadas. La primera debe combinar dos valores con sep y end."
