"""Contrasta la salida real y la técnica pedida en cada laboratorio."""
import ast

OBJETIVOS = {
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
    tree = ast.parse(archivo.read_text(encoding="utf8"))
    def llamada(n):
        return isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'print'
    calls = [n.value for n in tree.body if isinstance(n, ast.Expr) and llamada(n.value)]
    def usa(n, key):
        return any(k.arg == key for k in n.keywords)
    if clave in ("01.1", "01.2", "01.3"):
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
