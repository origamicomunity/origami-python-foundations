"""Publicación explícitamente activada por el alumno en un clon vacío."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

CONFIG = ".git/origami-foundations.json"
RETOS = {"0.1": "00.1 · Identificar el archivo", "0": "00.2 · Restaurar el título",
         "1.1": "01.1 · Título", "1.2": "01.2 · Marco", "1": "01.3 · Bienvenida",
         "2.1": "02.1 · Generar las barras", "2.2": "02.2 · Centrar el título",
         "2": "02.3 · Marco de 44 columnas"}

# La conexión antigua por terminal conserva el alcance de RETOS.
RETOS_WEB = {
    **RETOS,
    "3.1": "03.1 · Configurar la aplicación", "3.2": "03.2 · Simular el arranque",
    "3.3": "03.3 · Personalizar el saludo", "3": "03 · Cambiar de equipo",
    "4.1": "04.1 · Recuperar el ancho", "4.2": "04.2 · Configurar la sesión",
    "4.3": "04.3 · Registrar el estado", "4": "04 · Actualizar el perfil",
    "5.1": "05.1 · Calcular con dos valores", "5.2": "05.2 · Completar las ocho operaciones",
    "5.3": "05.3 · Interpretar los resultados", "5": "05 · Cambiar el reparto",
    "6.1": "06.1 · Preguntar el nombre", "6.2": "06.2 · Leer dos números",
    "6.3": "06.3 · Entregar el informe", "6": "06 · Entrega final verificada en tres sesiones",
}


class ErrorGit(Exception):
    pass


def git(raiz, *args, entrada=None, indice=None, opcional=False):
    entorno = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    entorno["GIT_TERMINAL_PROMPT"] = "0"
    if indice:
        entorno["GIT_INDEX_FILE"] = str(indice)
    try:
        proceso = subprocess.run(["git", *args], cwd=raiz, env=entorno, input=entrada,
                                 capture_output=True, timeout=35)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ErrorGit("Comprueba Git y la conexión con tu repositorio.") from exc
    if proceso.returncode and not opcional:
        raise ErrorGit("Git no pudo completar " + args[0] + ". Revisa el acceso y la configuración.")
    return proceso.stdout.decode("utf-8", "replace").strip() if not proceso.returncode else ""


def destino(raiz):
    origen = git(raiz, "remote", "get-url", "--push", "--all", "origin")
    if not origen or "\n" in origen or origen != git(raiz, "remote", "get-url", "origin"):
        raise ErrorGit("Usa un único origin de lectura y escritura.")
    coincide = re.fullmatch(r"(?:https://github\.com/|git@github\.com:)([\w.-]+/[\w.-]+)", origen)
    if coincide:
        nombre = coincide[1].removesuffix(".git")
        if nombre.lower().startswith("origamicomunity/origami-"):
            raise ErrorGit("Usa tu repositorio vacío, nunca el repositorio de Origami.")
        return origen, nombre, "GitHub"
    ruta = Path(origen)
    if ruta.is_absolute() and ruta.is_dir() and git(ruta, "rev-parse", "--is-bare-repository") == "true":
        return str(ruta.resolve()), ruta.stem, "local"
    raise ErrorGit("Usa la URL HTTPS o SSH de tu repo de GitHub, sin incluir credenciales.")


def guardar(raiz, config):
    ruta = raiz / CONFIG
    temporal = ruta.with_suffix(".tmp")
    temporal.write_text(json.dumps(config), encoding="utf8")
    temporal.replace(ruta)


def preparar(raiz):
    if not (raiz / ".git").is_dir() or any(f.name != ".git" for f in raiz.iterdir()):
        raise ErrorGit("Ejecuta la conexión dentro de un clon vacío. Conserva tu carpeta actual.")
    origen, nombre, modo = destino(raiz)
    if git(raiz, "show-ref", opcional=True) or git(raiz, "ls-remote", "origin"):
        raise ErrorGit("Este repositorio ya tiene historial. Elige uno vacío, sin README ni licencia.")
    if git(raiz, "ls-files"):
        raise ErrorGit("El repositorio ya tiene archivos preparados.")
    if not all(git(raiz, "config", "--get", k, opcional=True) for k in ("user.name", "user.email")):
        raise ErrorGit('Configura tu nombre y correo con git config user.name y git config user.email.')
    rama = git(raiz, "symbolic-ref", "--short", "HEAD")
    return {"origen": origen, "nombre": nombre, "modo": modo, "rama": rama, "ultimo": "", "pendiente": [], "historial": []}


def validar(raiz, conf):
    if (destino(raiz)[0] != conf["origen"]
            or git(raiz, "symbolic-ref", "--short", "HEAD") != conf["rama"]):
        raise ErrorGit("Cambió el destino o la rama. Vuelve al repositorio y rama que conectaste.")
    if git(raiz, "rev-parse", "--verify", "HEAD", opcional=True) != conf["ultimo"]:
        raise ErrorGit("El historial cambió fuera del curso. Revisa los commits antes de continuar.")


def info(conf):
    return {k: conf[k] for k in ("nombre", "modo", "rama", "ultimo", "pendiente", "historial")}


def enviar(raiz, conf):
    validar(raiz, conf)
    pendiente = conf["pendiente"]
    if not pendiente:
        return
    try:
        git(raiz, "-c", "push.followTags=false", "push", "origin",
            conf["ultimo"] + ":refs/heads/" + conf["rama"])
    except ErrorGit as exc:
        raise ErrorGit("Commit local guardado. Revisa la red y tu permiso de escritura. "
                       "Reintenta con python3 comprobar.py sincronizar.") from exc
    conf["historial"] = [*conf["historial"], *pendiente][-100:]
    conf["pendiente"] = []
    guardar(raiz, conf)


def crear_commit(raiz, conf, reto, archivo, huella):
    ruta = archivo.relative_to(raiz).as_posix()
    if archivo.resolve() != archivo or not archivo.is_file():
        raise ErrorGit("Revisa el archivo del reto. No se publican enlaces.")
    codigo = archivo.read_bytes()
    if sha256(codigo).hexdigest() != huella:
        raise ErrorGit("El archivo cambió durante la prueba. Guarda y vuelve a comprobar.")
    # Un índice temporal excluye cualquier otro archivo que el estudiante tenga preparado.
    blob = git(raiz, "hash-object", "-w", "--stdin", entrada=codigo)
    padre = conf["ultimo"]
    # En el aula una técnica resuelta por adelantado aún debe dejar constancia
    # de la primera aprobación del nuevo reto, aunque coincida el archivo.
    nuevo = "identidad" in conf and not any(item["reto"] == reto for item in conf["historial"])
    if padre and not nuevo and git(raiz, "rev-parse", "--verify", padre + ":" + ruta, opcional=True) == blob:
        return git(raiz, "log", "-1", "--format=%H", "--", ruta)
    preparado = git(raiz, "diff", "--cached", "--name-only", "--", ruta)
    if preparado:
        raise ErrorGit("Este archivo ya tiene cambios preparados en Git. Revísalos y vuelve a comprobar.")
    with TemporaryDirectory() as carpeta:
        indice = Path(carpeta) / "indice"
        if padre:
            git(raiz, "read-tree", padre, indice=indice)
        git(raiz, "update-index", "--add", "--cacheinfo", "100644", blob, ruta, indice=indice)
        arbol = git(raiz, "write-tree", indice=indice)
        mensaje = "Foundations I · " + RETOS_WEB.get(reto, "Laboratorio " + reto.removeprefix("lab-"))
        commit = git(raiz, "commit-tree", arbol, *(["-p", padre] if padre else []), "-m", mensaje)
    validar(raiz, conf)
    git(raiz, "update-ref", "-m", mensaje, "refs/heads/" + conf["rama"], commit, padre)
    conf["ultimo"] = commit
    conf["pendiente"].append({"reto": reto, "commit": commit, "titulo": mensaje.split(" · ", 1)[1]})
    guardar(raiz, conf)
    git(raiz, "update-index", "--add", "--cacheinfo", "100644", blob, ruta)
    return commit


def sincronizar(raiz, datos, reto=None, archivo=None, huella=None):
    """Publica solo el archivo verificado. Reintentar un envío no crea otro commit."""
    config = raiz / CONFIG
    if not config.is_file():
        if "repositorio" in datos or reto is None:
            print("Falta la conexión del repositorio. Abre el clon de alumno que preparaste.")
            return False
        return True  # Los proyectos anteriores siguen funcionando sin publicar.
    conf = None
    try:
        conf = json.loads(config.read_text(encoding="utf8"))
        datos["repositorio"] = info(conf)
        validar(raiz, conf)
        if reto:
            commit = crear_commit(raiz, conf, reto, archivo, huella)
        pendientes = conf["pendiente"]
        enviar(raiz, conf)
        for cambio in pendientes:
            registro = datos.get(cambio["reto"])
            if registro and registro.get("ok"):
                registro["commit"] = cambio["commit"]
        if reto:
            datos[reto]["commit"] = commit
        datos["repositorio"] = info(conf)
        print("Repositorio al día ·", conf["nombre"], "·", conf["rama"], conf["ultimo"][:8])
        return True
    except (ErrorGit, OSError, ValueError, KeyError) as exc:
        aviso = str(exc) if isinstance(exc, ErrorGit) else "Revisa la conexión de tu repositorio."
        estado = datos.setdefault("repositorio", {})
        if isinstance(conf, dict) and "pendiente" in conf:
            estado.update(ultimo=conf.get("ultimo"), pendiente=conf["pendiente"])
        estado["error"] = aviso
        print(aviso)
        return False
