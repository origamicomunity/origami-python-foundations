"""Puente de una petición del aula local. El servidor elige el destino y la sesión."""
import io
import json
import re
import subprocess
import sys
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from tests import criterios, formato, piloto, repositorio as repo
from tests.ejecucion_web import ErrorAlumno, FaltaRespuesta, ejecutar
from tests.variables import evaluar_variables, firma_programa
from tests.tipos import evaluar_tipos, firma_perfil
from tests.operadores import evaluar_operadores, firma_calculo
from tests.entrada import casos, DATOS, evaluar_entrada
from tests.laboratorios import OBJETIVOS, evaluar_lab

PASOS = tuple(repo.RETOS_WEB)
FIRMAS = {"3": firma_programa, "4": firma_perfil, "5": firma_calculo}
LABS = {"lab-" + k: k for k in OBJETIVOS if re.fullmatch(r"0[1-6]\.[1-8]|extra(?:0[2-6])?", k)}
BASE = Path(__file__).resolve().parent
INICIO = 'print("Python Command Center")\n'


def github(ruta):
    try:
        p = subprocess.run(["gh", "api", "--hostname", "github.com", ruta],
                           capture_output=True, timeout=20, check=True)
        return json.loads(p.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise ErrorAlumno("GitHub no confirmó el acceso. Revisa la cuenta, el repositorio y la conexión.") from exc


def preparar(base, nombre):
    if nombre == "demo":
        remoto = base / "practica.git"
        if not remoto.exists():
            repo.git(base, "init", "--bare", "-b", "main", str(remoto))
        origen, rama, identidad = str(remoto), "main", "local"
        usuario, correo = "Estudiante", "estudiante@example.test"
    else:
        if not re.fullmatch(r"[A-Za-z0-9-]{1,39}/[A-Za-z0-9_.-]{1,100}", nombre) or nombre.split("/")[1] in (".", ".."):
            raise ErrorAlumno("Usa la dirección de tu repositorio personal en GitHub.")
        cuenta = github("user")
        usuario = cuenta["login"]
        if usuario.lower() != nombre.split("/")[0].lower() or usuario.lower() == "origamicomunity":
            raise ErrorAlumno(f"Autorizaste a {usuario}. Elige un repositorio de esa cuenta o cambia de sesión.")
        remoto = github("repos/" + nombre)
        if (remoto["full_name"].lower() != nombre.lower() or remoto["owner"]["id"] != cuenta["id"]
                or remoto["archived"] or not remoto["permissions"]["push"]):
            raise ErrorAlumno("Elige un repositorio propio con permiso de escritura.")
        origen = "https://github.com/" + remoto["full_name"] + ".git"
        rama = remoto["default_branch"]
        identidad = [cuenta["id"], remoto["id"]]
        correo = f'{cuenta["id"]}+{usuario}@users.noreply.github.com'
    raiz = base / sha256(nombre.lower().encode()).hexdigest()
    if (raiz / repo.CONFIG).is_file():
        conf = cargar(raiz)
        if conf.get("identidad") != identidad or conf["origen"] != origen or conf["rama"] != rama:
            raise ErrorAlumno("Cambió el repositorio o su rama. Revisa el destino antes de continuar.")
        return raiz
    with TemporaryDirectory(dir=base) as temporal:
        carpeta = Path(temporal)
        repo.git(carpeta, "init", "-b", rama)
        repo.git(carpeta, "config", "user.name", usuario)
        repo.git(carpeta, "config", "user.email", correo)
        if nombre != "demo":
            repo.git(carpeta, "config", "credential.helper", "")
            repo.git(carpeta, "config", "--add", "credential.helper", "!gh auth git-credential")
        repo.git(carpeta, "remote", "add", "origin", origen)
        conf = repo.preparar(carpeta)
        conf.update(identidad=identidad, usuario=usuario)
        repo.guardar(carpeta, conf)
        carpeta.rename(raiz)
    return raiz


def cargar(raiz):
    conf = json.loads((raiz / repo.CONFIG).read_text(encoding="utf8"))
    repo.validar(raiz, conf)
    return conf


def codigo_aprobado(raiz, commit, ruta):
    return subprocess.check_output(["git", "show", commit + ":" + ruta], cwd=raiz, timeout=8)


def etapa(clave):
    return int(clave[-1]) if "." in clave else 4


def simular(codigo, clave):
    # Los casos pertenecen al comprobador. Los datos de la prueba libre no acreditan una entrega.
    if clave.startswith("6"):
        salidas = []
        for caso in casos(etapa(clave)):
            valores = caso[:1] if clave == "6.1" else caso
            try:
                salidas.append(ejecutar(codigo, [str(x) for x in valores]))
            except ErrorAlumno as exc:
                raise ErrorAlumno(f"Sesión de {caso[0]} · {exc}") from exc
        return salidas
    return [ejecutar(codigo, DATOS.get(LABS.get(clave), []))]


def evaluar(clave, texto, salidas, versiones, referencia):
    salida = salidas[0]
    resultado = salida.removesuffix("\n")
    if clave.startswith("0"):
        return list(piloto.primer_programa(clave, resultado, versiones))
    if clave.startswith("1"):
        pruebas = list(criterios.evaluar(clave, salida))
        if clave in ("1.1", "1.2"):
            n = 1 if clave == "1.1" else 3
            pruebas.append((len(salida.splitlines()) == n, f"En este paso muestra solo {n} línea(s)."))
        return pruebas
    with TemporaryDirectory() as temporal:
        archivo = Path(temporal) / "intento.py"
        archivo.write_bytes(texto)
        if clave in LABS:
            return list(evaluar_lab(LABS[clave], salida, archivo))
        if clave[0] in FIRMAS:
            firma = None
            if etapa(clave) == 4:
                anterior = Path(temporal) / "anterior.py"
                anterior.write_bytes(referencia)
                firma = FIRMAS[clave](anterior)
            if clave.startswith("3"):
                return list(evaluar_variables(clave, salida, archivo, etapa(clave), firma))
            prueba = evaluar_tipos if clave.startswith("4") else evaluar_operadores
            return list(prueba(salida, archivo, etapa(clave), firma))
        if clave.startswith("6"):
            pruebas = list(evaluar_entrada(archivo, etapa(clave), salidas, referencia == texto))
            # Una vez publicado 6.3 se conserva intacto. Detecta aquí respuestas
            # fijadas al ejemplo que bloquearían la verificación de la entrega.
            if clave == "6.3" and all(ok for ok, _ in pruebas):
                variantes = simular(texto.decode("utf8"), "6")
                pruebas.append((all(ok for ok, _ in evaluar_entrada(archivo, 4, variantes, True)),
                                "Prueba también con Ana Sol, 17 y 4. Usa los valores leídos en cada cálculo."))
            return pruebas
        pruebas = list(formato.evaluar_formato(clave, salida, archivo, 44 if clave == "2" else 36))
        if clave == "2.1":
            pruebas.extend(piloto.comparar(resultado, piloto.punto_partida(versiones)))
        return pruebas


def archivo_de(clave):
    return "labs/" + LABS[clave] + ".py" if clave in LABS else "main.py"


def historial(raiz, conf):
    versiones = {}
    for item in conf["historial"]:
        clave = item["reto"]
        if clave in piloto.ENTREGAS or clave in ("3", "4", "5", "6"):
            # No se ejecuta código del remoto. La salida pertenece al commit aprobado.
            ruta = raiz / ".git" / ("salida-" + item["commit"])
            if ruta.is_file():
                versiones[clave] = {"version": {"salida": ruta.read_text(encoding="utf8"), "origen": "propia"}}
    return versiones


def atender(base, peticion):
    accion = peticion["accion"]
    if accion == "conectar":
        raiz = preparar(base, peticion["nombre"])
    else:
        proyecto = peticion.get("proyecto", "")
        if not re.fullmatch("[a-f0-9]{64}", proyecto):
            raise ErrorAlumno("Vuelve a conectar el repositorio.")
        raiz = base / proyecto
    conf = cargar(raiz)
    clave = peticion.get("reto")
    if clave and clave not in PASOS and clave not in LABS:
        raise ErrorAlumno("Ese ejercicio queda fuera de las unidades 00 a 06.")
    mensajes = {}
    if accion == "sincronizar":
        with redirect_stdout(io.StringIO()):
            repo.sincronizar(raiz, {})
        conf = cargar(raiz)
    versiones = historial(raiz, conf)
    completados = {h["reto"]: h["commit"] for h in conf["historial"]}
    siguiente = next((k for k in PASOS if k not in completados), None)
    if accion in ("ejecutar", "enviar"):
        if not clave or (clave in completados and accion == "enviar") or (
                clave not in completados and clave not in LABS and siguiente != clave):
            raise ErrorAlumno("Este paso ya terminó o te falta el anterior. Actualiza la página.")
        if conf["pendiente"] or peticion.get("ultimo") != conf["ultimo"]:
            raise ErrorAlumno("Tu proyecto cambió. Actualiza la página antes de continuar.")
        codigo = peticion["codigo"]
        try:
            if accion == "ejecutar":
                respuestas = []
                if isinstance(codigo, dict):
                    codigo, respuestas = codigo["texto"], codigo["respuestas"]
                return {"salida": ejecutar(codigo, respuestas, eco=True)}
            if not isinstance(codigo, str):
                raise ErrorAlumno("Comprueba el archivo con las pruebas del curso.")
            salidas = simular(codigo, clave)
            salida = salidas[0]
            if clave.startswith("6"):
                caso = casos(etapa(clave))[0]
                valores = caso[:1] if clave == "6.1" else caso
                # La terminal muestra las respuestas. La evaluación compara solo stdout.
                salida = ejecutar(codigo, [str(x) for x in valores], eco=True)
            mensajes["salida"] = salida
            texto = (codigo if codigo.endswith("\n") else codigo + "\n").encode("utf8")
            referencia = None
            if clave in ("3", "4", "5", "6"):
                referencia = codigo_aprobado(raiz, completados[clave + ".3"], "main.py")
            aprobados = {k: {"ok": True} for k in completados if k not in versiones}
            pruebas = evaluar(clave, texto, salidas, {**versiones, **aprobados}, referencia)
        except FaltaRespuesta as exc:
            if accion == "ejecutar":
                return {"pregunta": exc.pregunta, "salida": exc.salida}
            return {"salida": exc.salida, "fallos": ["Tu programa pide otra respuesta. Revisa cuántas llamadas a input requiere el reto."]}
        except ErrorAlumno as exc:
            return {"fallos": [str(exc)], "salida": ""}
        errores = [motivo for ok, motivo in pruebas if not ok]
        if clave == "6" and referencia != texto:
            errores = ["Usa la misma versión que aprobaste en 6.3."]
        if errores:
            return {**mensajes, "fallos": errores, "criterios": [bool(ok) for ok, _ in pruebas]}
        archivo = raiz / archivo_de(clave)
        archivo.parent.mkdir(exist_ok=True)
        if archivo.resolve() != archivo:
            raise ErrorAlumno("Revisa el archivo del ejercicio.")
        archivo.write_bytes(texto)
        with redirect_stdout(io.StringIO()):
            datos = {clave: {"ok": True}}
            ok = repo.sincronizar(raiz, datos, clave, archivo, sha256(texto).hexdigest())
        conf = cargar(raiz)
        if not ok and not conf["pendiente"]:
            raise ErrorAlumno("El archivo pasó las pruebas pero no se pudo guardar el commit. Vuelve a intentar.")
        (raiz / ".git" / ("salida-" + conf["ultimo"])).write_text(salida.removesuffix("\n"), encoding="utf8")
        return {**mensajes, **atender(base, {"proyecto": raiz.name, "accion": "estado", "reto": clave})}
    respuesta = {"proyecto": raiz.name, "repo": repo.info(conf), "usuario": conf["usuario"],
                 "versiones": versiones, "siguiente": siguiente, **mensajes}
    if clave and not conf["pendiente"] and (clave in LABS or clave in completados or clave == siguiente):
        ruta = archivo_de(clave)
        if clave in completados:
            codigo = codigo_aprobado(raiz, completados[clave], ruta).decode("utf8")
            registro = raiz / ".git" / ("salida-" + completados[clave])
            if registro.is_file():
                respuesta["ultimaSalida"] = registro.read_text(encoding="utf8")
        elif clave in LABS:
            codigo = (BASE / ruta).read_text(encoding="utf8")
        else:
            codigo = (raiz / ruta).read_text(encoding="utf8") if (raiz / ruta).exists() else INICIO
        if clave == "6" and clave in completados:
            respuesta["informes"] = [s.rstrip().split("\n")[-1] for s in simular(codigo, clave)]
        respuesta.update(archivo=ruta, codigo=codigo)
    return respuesta


if __name__ == "__main__":
    try:
        resultado = atender(Path(sys.argv[1]).resolve(), json.load(sys.stdin))
    except (ErrorAlumno, repo.ErrorGit) as error:
        resultado = {"error": str(error)}
    except (ValueError, TypeError, OSError, KeyError, RecursionError, subprocess.SubprocessError):
        resultado = {"error": "No pude abrir el proyecto. Revisa la conexión y vuelve a intentarlo."}
    print(json.dumps(resultado, ensure_ascii=True))
