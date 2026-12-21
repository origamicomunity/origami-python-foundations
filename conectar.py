"""Ejecuta este archivo desde un clon vacío del alumno. El repo del curso permanece intacto."""
from pathlib import Path
import json
import shutil
import sys
from tests import repositorio

ORIGEN = Path(__file__).resolve().parent


def conectar(raiz):
    conf = repositorio.preparar(raiz)
    print("Destino ·", conf["nombre"], "·", conf["rama"], "·", conf["modo"])
    print("Después de cada práctica aprobada se enviará solo el archivo de esa práctica.")
    print("El resto de tus archivos y el registro de la guía se quedan en tu equipo.")
    if input("Escribe SI para habilitar commit y push automáticos en este destino · ").strip() != "SI":
        print("Cancelado. El clon sigue vacío.")
        return
    if repositorio.preparar(raiz) != conf:
        raise repositorio.ErrorGit("El repositorio cambió durante la conexión.")
    for nombre in ("main.py", "comprobar.py", "plataforma.json", "menu.py", "operaciones.py",
                   "pruebas.py", "validaciones.py"):
        shutil.copyfile(ORIGEN / nombre, raiz / nombre)
    for nombre in ("labs", "tests", "visualizer", "entrega"):
        shutil.copytree(ORIGEN / nombre, raiz / nombre,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
    # Los recursos locales no forman parte de las entregas. El comprobador añade cada lab por separado.
    with (raiz / ".git/info/exclude").open("a", encoding="utf8") as archivo:
        archivo.write("\n" + (ORIGEN / ".gitignore").read_text(encoding="utf8") + "\n")
        archivo.write("/tests/\n/visualizer/\n/comprobar.py\n/plataforma.json\n/labs/\n/entrega/\n"
                      "/menu.py\n/operaciones.py\n/validaciones.py\n/pruebas.py\n")
    repositorio.guardar(raiz, conf)
    (raiz / ".curso").mkdir()
    (raiz / ".curso/resultados.json").write_text(
        json.dumps({"repositorio": repositorio.info(conf)}), encoding="utf8")
    print("Proyecto listo. Ejecuta python3 comprobar.py entorno y conecta el servidor de esta carpeta.")


if __name__ == "__main__":
    try:
        conectar(Path.cwd().resolve())
    except (repositorio.ErrorGit, OSError, EOFError) as error:
        sys.exit(str(error))
