"""Comprobaciones acumulativas de salida. Se aceptan distintas implementaciones."""
TITULO = "PYTHON COMMAND CENTER"
SALUDO = "Bienvenido a tu centro de comandos."


def evaluar(unidad, salida):
    unidad = str(unidad)
    lineas = salida.splitlines()
    if unidad == "0":
        yield any(l.strip().upper() == TITULO for l in lineas), "Muestra Python Command Center en su propia línea."
        return
    titulos = [i for i, l in enumerate(lineas) if l.strip() == TITULO]
    if sum(l.count(TITULO) for l in lineas)>1:
        yield False, "El título se repite. Conserva solo el que está dentro del marco."
        return
    if not titulos and TITULO in salida:
        yield False, "Encontré el título pegado a otro texto. Revisa el final de la llamada anterior y la del título."
        return
    yield bool(titulos), "Escribe PYTHON COMMAND CENTER en mayúsculas y en su propia línea."
    if not titulos or unidad == "1.1":
        return
    i = titulos[0]
    arriba = lineas[i-1] if i else ""
    abajo = lineas[i+1] if i+1 < len(lineas) else ""
    marco = len(arriba) == 36 and len(set(arriba)) == 1 and arriba[0] in "=-*" and abajo == arriba
    yield marco, ("Dos barras iguales de 36 signos." if marco else
                  f"Usa 36 signos iguales (=, - o *) a cada lado del título. Arriba hay {len(arriba)} y abajo {len(abajo)}.")
    if not marco or unidad == "1.2":
        return
    espacio = i+2 < len(lineas) and lineas[i+2] == ""
    if not espacio and i+2 < len(lineas) and not lineas[i+2].strip():
        yield False, "La cuarta línea contiene espacios. Déjala completamente vacía."
        return
    yield espacio, "Deja una línea vacía después del marco. Prueba print() sin argumentos."
    if not espacio:
        return
    yield i+3 < len(lineas) and lineas[i+3] == SALUDO, f"Escribe «{SALUDO}» justo después de la línea vacía."
    yield i == 1 and len(lineas) == 5, "La pantalla debe tener cinco líneas. Retira las pruebas y los mensajes adicionales."
