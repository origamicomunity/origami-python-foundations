"""Ejecuta main.py localmente. La web recibe criterios, nunca el código del alumno."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from threading import Timer
from functools import partial
from tests.entrega import leer_entrega, firmas, probar_entrega, empaquetar
from tests.calidad import probar_calidad, huella11
from tests.validacion import DATOS10, ALTERNATIVAS10, probar_validacion
from tests.funciones import probar_funciones
from tests.bucles import probar_bucles
from tests.condicionales import DATOS07, ALTERNATIVAS, probar_menu
from tests.entrada import DATOS, casos, entrada_prueba, pantalla6, evaluar_entrada, empaquetar_terminal
from tests.operadores import evaluar_operadores, pantalla5, firma_calculo
from tests.tipos import evaluar_tipos, pantalla4, firma_perfil
from tests.variables import evaluar_variables, pantalla3, firma_programa
from tests import piloto, repositorio
from tests.formato import evaluar_formato, pantalla
from tests.criterios import evaluar, TITULO, SALUDO
from tests.laboratorios import OBJETIVOS, evaluar_lab

ALTERNATIVAS = {**ALTERNATIVAS, **ALTERNATIVAS10, "08.8": [(("5",), "0"), (("X", "5"), "1\nX")]}
BASE = Path(__file__).resolve().parent
REGISTRO = BASE / ".curso" / "resultados.json"


def ejecutar_bucle(archivo, entrada, args=None):
    """Interrumpe también un bucle que llena la terminal antes del límite de tiempo."""
    limite = 65536
    orden = [sys.executable, "-B", *(args or [str(archivo)])]
    with subprocess.Popen(orden, cwd=archivo if args else BASE, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as proceso:
        reloj = Timer(3, proceso.kill)
        reloj.start()
        try:
            try:
                with proceso.stdin:
                    proceso.stdin.write((entrada or "").encode("utf8"))
            except BrokenPipeError:
                pass
            texto = proceso.stdout.read(limite + 1)
            if len(texto) > limite:
                proceso.kill()
                return None, "Demasiada salida. Comprueba que el while pide una opción en cada vuelta."
            proceso.wait()
            if not reloj.is_alive():
                return None, "El programa sigue activo después de tres segundos. Revisa la salida del while."
        finally:
            reloj.cancel()
        salida = texto.decode("utf8", errors="replace").replace("\r\n", "\n")
        if proceso.returncode:
            return None, diagnostico(salida)
        return salida, "El programa termina sin errores."


def ejecutar(archivo, entrada=None, limitar=False):
    if sys.version_info < (3, 11):
        return None, "Usa Python 3.11 o posterior."
    if not archivo.is_file():
        return None, f"Falta el archivo {archivo.name}."
    if limitar:
        return ejecutar_bucle(archivo, entrada)
    try:
        proceso = subprocess.run([sys.executable, str(archivo)], cwd=BASE,
                                 capture_output=True, input=entrada,
                                 stdin=subprocess.DEVNULL if entrada is None else None,
                                 timeout=3, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return None, "El programa sigue activo después de tres segundos."
    if proceso.returncode:
        return None, diagnostico(proceso.stderr)
    return proceso.stdout, "El programa termina sin errores."


def diagnostico(error):
    print(error)
    if "name 'Print'" in error:
        return "NameError. Escribe print con p minúscula."
    for tipo, aviso in [("IndentationError", "Usa cuatro espacios por nivel y alinea cada else con su if."),
                        ("SyntaxError", "Revisa las comillas y los paréntesis."),
                        ("IndexError", "Verifica la longitud de la lista antes de consultar una posición."),
                        ("NameError", "Revisa las comillas del texto y comprueba que asignaste cada nombre antes de leerlo."),
                        ("ZeroDivisionError", "Revisa el divisor de /, // o %. Si usas and, comprueba primero que sea distinto de cero."),
                        ("EOFError", "Faltan respuestas. Revisa si usas un input de más o una prueba de otra unidad."),
                        ("ValueError", "Revisa el texto antes de convertir. int espera dígitos enteros y float admite punto decimal."),
                        ("TypeError", "Comprueba los tipos. Usa un entero para repetir o centrar y str para unir números con texto.")]:
        if tipo in error:
            return tipo + ". " + aviso
    return "Corrige el error que muestra la terminal."


def escribir_registro(datos):
    REGISTRO.parent.mkdir(exist_ok=True)
    temporal = REGISTRO.with_suffix(".tmp")
    temporal.write_text(json.dumps(datos, indent=2), encoding="utf8")
    temporal.replace(REGISTRO)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("unidad", choices=["entorno", "ver", "recuperar", "sincronizar", "0.1", "0", "1", "1.1", "1.2", "1.3", "2", "2.1", "2.2", "2.3", "3", "3.1", "3.2", "3.3", "4", "4.1", "4.2", "4.3", "5", "5.1", "5.2", "5.3", "6", "6.1", "6.2", "6.3", "7", "7.1", "7.2", "7.3", "8", "8.1", "8.2", "8.3", "9", "9.1", "9.2", "9.3", "10", "10.1", "10.2", "10.3", "11", "11.1", "11.2", "11.3", "12", "12.1", "12.2", "12.3", "lab"])
    parser.add_argument("lab", nargs="?", choices=[*OBJETIVOS,"1"])
    args = parser.parse_args()
    if args.unidad=="entorno":
        requisitos=[(sys.version_info >= (3,11),"Python 3.11+")]
        requisitos.extend(((BASE/f).is_file(), f) for f in ("main.py","plataforma.json","visualizer/server.py",*[f"labs/{k}.py" for k in OBJETIVOS]))
        for ok,nombre in requisitos:
            print("✓" if ok else "Falta",nombre)
        return int(not all(ok for ok,_ in requisitos))
    if args.unidad=="ver" and args.lab=="1":
        salida,aviso=ejecutar(BASE/"main.py")
        print(salida if salida is not None else aviso)
        return int(salida is None)
    if args.unidad=="ver" or args.lab=="1":
        parser.error("Usa python3 comprobar.py ver 1")
    if (args.unidad=="lab") != bool(args.lab):
        parser.error("Ejemplo de laboratorio · python3 comprobar.py lab 01.4")
    objetivo = "lab-"+args.lab if args.lab else args.unidad
    archivo = BASE / ("labs/"+args.lab+".py" if args.lab else "main.py")
    huella = hashlib.sha256(archivo.read_bytes()).hexdigest() if archivo.is_file() else None
    sesion = {"6.1": 1, "6.2": 2, "6.3": 3, "6": 4}.get(objetivo)
    bucles = {"8.1": 1, "8.2": 2, "8.3": 3, "8": 4}.get(objetivo)
    funciones = {"9.1": 1, "9.2": 2, "9.3": 3, "9": 4}.get(objetivo)
    validacion = {"10.1": 1, "10.2": 2, "10.3": 3, "10": 4}.get(objetivo)
    entrega = {"12.1": 1, "12.2": 2, "12.3": 3, "12": 4}.get(objetivo)
    calidad = {"11.1": 1, "11.2": 2, "11.3": 3, "11": 4}.get(objetivo)
    if calidad:
        huella = huella11(BASE, calidad)
    menu = calidad or validacion or funciones or bucles or {"7.1": 1, "7.2": 2, "7.3": 3, "7": 4}.get(objetivo)
    datos = json.loads(REGISTRO.read_text(encoding="utf8")) if REGISTRO.exists() else {}
    if objetivo == "sincronizar":
        ok = repositorio.sincronizar(BASE, datos)
        escribir_registro(datos)
        return int(not ok)
    if objetivo == "recuperar":
        try:
            nombre = piloto.recuperar(BASE, datos)
            escribir_registro(datos)
        except (ValueError, OSError) as error:
            print("No se pudo recuperar la versión.", error)
            return 1
        print("Abre", nombre, "junto a main.py. Tu archivo original sigue intacto.")
        return 0
    ejecutar_prueba = partial(ejecutar, limitar=bool(calidad or validacion or funciones or bucles or (args.lab or "").startswith(("08.", "extra08", "09.", "extra09", "10.", "extra10", "11.", "extra11", "12.", "extra12"))))
    if entrega:
        salida, aviso, fallo = None, "", None
        try:
            contenidos = leer_entrega(BASE, entrega)
            huella = firmas(contenidos)
            anterior = datos.get("12.3", {})
            misma = anterior.get("ok") and anterior.get("huella") == huella
            criterios_menu, fallo = probar_entrega(contenidos, entrega,
                lambda carpeta, args, entrada: ejecutar_bucle(carpeta, entrada, args), bool(misma))
        except (ValueError, OSError) as error:
            huella = None
            criterios_menu = [(False, str(error))]
    elif menu:
        anterior = datos.get("11.3" if calidad else "10.3" if validacion else "9.3" if funciones else "8.3" if bucles else "7.3", {})
        aprobado = anterior.get("ok", False) and anterior.get("huella") == huella
        criterios_menu, fallo = (probar_calidad if calidad else probar_validacion if validacion else probar_funciones if funciones else probar_bucles if bucles else probar_menu)(archivo, menu, ejecutar_prueba, aprobado)
        salida, aviso = None, ""
    elif sesion:
        salidas = []
        for caso in casos(sesion):
            entrada = entrada_prueba(caso[:1] if sesion == 1 else caso)
            salida, aviso = ejecutar_prueba(archivo, entrada)
            if salida is None:
                aviso = f"Sesión de {caso[0]} · {aviso}"
                break
            salidas.append(salida)
    else:
        valores = ["A", "B", "5"] if args.lab == "08.8" else DATOS10.get(args.lab, DATOS07.get(args.lab, DATOS.get(args.lab)))
        entrada = entrada_prueba(valores) if valores is not None else None
        salida, aviso = ejecutar_prueba(archivo, entrada)
    formato = objetivo in ("2.1","2.2","2.3","2")
    ancho = 44 if objetivo in ("2","2.3") else 36
    claves = (["1.1", "1.2", "1"] if objetivo in ("1", "1.3") else ["1.1","1.2"] if objetivo=="1.2" else [objetivo])
    if formato:
        # El ancho de 44 no acredita la comparación de 36 ni el centrado anterior.
        claves = ["2" if objetivo == "2.3" else objetivo]
    partida = piloto.punto_partida(datos)
    etapa = {"3.1":1, "3.2":2, "3.3":3, "3":4}.get(objetivo)
    perfil = {"4.1":1, "4.2":2, "4.3":3, "4":4}.get(objetivo)
    calculo = {"5.1":1, "5.2":2, "5.3":3, "5":4}.get(objetivo)
    if sesion:
        anterior = datos.get("6.3", {})
        misma_version = anterior.get("ok", False) and anterior.get("huella") == huella
    if calculo:
        base = datos.get("5.3", {}).get("firma")
    if perfil:
        base = datos.get("4.3", {}).get("firma")
    if etapa:
        claves = [objetivo]
        base = datos.get("3.3", {}).get("firma")
    esperado_lab = OBJETIVOS.get(args.lab)
    for clave in claves:
        criterios = criterios_menu if menu or entrega else [(salida is not None, aviso)]
        if salida is not None and clave in ("0.1", "0"):
            criterios.extend(piloto.primer_programa(clave, salida.removesuffix("\n"), datos))
        elif salida is not None:
            if clave == "2.1":
                criterios.extend(piloto.comparar(salida.removesuffix("\n"), partida))
            criterios.extend(evaluar_lab(args.lab, salida, archivo) if args.lab else
                              evaluar_entrada(archivo, sesion, salidas, misma_version) if sesion else
                              evaluar_operadores(salida, archivo, calculo, base) if calculo else
                              evaluar_tipos(salida, archivo, perfil, base) if perfil else
                              evaluar_variables(clave, salida, archivo, etapa, base) if etapa else
                              evaluar_formato(clave, salida, archivo, ancho) if formato else evaluar(clave, salida))
        if args.lab in ALTERNATIVAS and all(ok for ok, _ in criterios):
            for respuestas, meta in ALTERNATIVAS[args.lab]:
                real, mensaje = ejecutar_prueba(archivo, entrada_prueba(respuestas))
                if real is None or real.removesuffix("\n") != meta:
                    criterios.append((False, f"Revisa la otra rama con {respuestas}. Se espera {meta!r}."))
                    salida = real if real is not None else mensaje
                    esperado_lab = meta
                    break
        aprobado = all(ok for ok, _ in criterios)
        anterior = datos.get(clave, {})
        version = anterior.get("version")
        if aprobado and clave in piloto.ENTREGAS:
            try:
                version = piloto.guardar(archivo, huella, clave, salida.removesuffix("\n"))
                if clave == "2.1":
                    version.update(base=partida["origen"], original=partida["salida"])
            except (ValueError, OSError) as error:
                criterios.append((False, "No se pudo guardar la versión. " + str(error)))
                aprobado = False
        datos[clave] = dict(huella=huella, ok=aprobado, intentos=anterior.get("intentos", 0)+1,
                           pendientes=[t for ok, t in criterios if not ok],
                           criterios=criterios)
        if anterior.get("commit") and (clave != claves[-1] or anterior.get("huella") == huella):
            datos[clave]["commit"] = anterior["commit"]
        if version:
            datos[clave]["version"] = version
        if clave == "2.1" and partida and salida is not None:
            datos[clave].update(base=partida["origen"], esperado=partida["salida"],
                                obtenido=salida.removesuffix("\n")[:500])
    if etapa:
        datos[clave]["practica"] = "arranque"
        if etapa == 3 and aprobado:
            datos[clave]["firma"] = firma_programa(archivo)
    if perfil == 3 and aprobado:
        datos[clave]["firma"] = firma_perfil(archivo)
    if calculo == 3 and aprobado:
        datos[clave]["firma"] = firma_calculo(archivo)
    if (entrega == 4 or sesion == 4) and aprobado:
        try:
            nombre_zip = empaquetar_terminal(BASE, huella) if sesion == 4 else empaquetar(BASE, contenidos)
            datos[clave]["archivo_zip"] = nombre_zip
            print("Entrega preparada ·", nombre_zip)
            if sesion == 4:
                print("Python Foundations I · Extrae el ZIP en otra carpeta y sigue README.md.")
                print("Para Foundations II conserva el main.py original y continúa en la unidad 07.")
        except OSError as error:
            aprobado = datos[clave]["ok"] = False
            datos[clave]["pendientes"].append("No se pudo guardar el ZIP. " + str(error))
            criterios[0] = (False, datos[clave]["pendientes"][-1])
    if (menu or entrega) and fallo:
        caso, esperado, obtenido = fallo
        print("Sesión", caso, "\nEjemplo válido\n" + esperado + "\nTu salida\n" + obtenido[:2000])
        datos[clave].update(esperado=esperado, obtenido=obtenido[:2000])
    if not aprobado and salida is not None:
        barra = "=" * 36
        esperado = (esperado_lab if args.lab else pantalla5(calculo) if calculo else pantalla4(perfil) if perfil else pantalla3(etapa) if etapa else pantalla(ancho) if formato else
                    "Python Command Center" if objetivo=="0" else TITULO if objetivo=="1.1" else
                    "\n".join([barra, TITULO, barra]+([] if objetivo=="1.2" else ["", SALUDO])))
        if objetivo == "2.1" and partida:
            esperado = partida["salida"]
        if objetivo == "0.1":
            esperado = piloto.MARCA + "Luz"
        if sesion:
            for caso, salida in zip(casos(sesion), salidas):
                esperado = pantalla6(sesion, caso)
                if salida.removesuffix("\n") != esperado:
                    break
            print("Sesión de prueba ·", caso[0])
        print("Ejemplo válido\n"+esperado+"\nTu salida\n"+(salida or "Sin texto"))
        if "obtenido" not in datos[clave]:
            datos[clave].update(esperado=esperado, obtenido=salida[:2000] if etapa or perfil or calculo or sesion else salida[:500])
    for ok, texto in criterios:
        print("✓" if ok else "· Revisa →", texto)
    escribir_registro(datos)
    if aprobado and clave == "0.1":
        print("Marca comprobada. Restaura el título original y ejecuta python3 comprobar.py 0.")
    if aprobado and clave in piloto.ENTREGAS:
        print("Versión guardada en .curso/versiones ·", piloto.ENTREGAS[clave])
    destino = "los archivos del proyecto" if calidad or entrega else archivo.name
    print("Checkpoint superado." if aprobado else f"Ajusta {destino} y vuelve a comprobar.")
    lab_inicial = args.lab and (args.lab.startswith(("01.", "02.")) or args.lab in ("extra", "extra02"))
    if aprobado and (clave in repositorio.RETOS or lab_inicial):
        ok = repositorio.sincronizar(BASE, datos, clave, archivo, huella)
        if "repositorio" in datos:
            escribir_registro(datos)
        return int(not ok)
    return int(not aprobado)


if __name__ == "__main__":
    sys.exit(main())
