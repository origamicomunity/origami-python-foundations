import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from .entrega import DEMO, RECUPERACION, RUTAS, empaquetar, firmas, guia_valida, leer_entrega
from .validacion import pantalla10
from visualizer import server


class Entrega(TestCase):
    def test_sesiones(self):
        self.assertTrue(pantalla10(DEMO).endswith("Acciones: 4\nÚltima: Consultar información"))
        self.assertTrue(pantalla10(RECUPERACION).endswith("Acciones: 2\nÚltima: Convertir temperatura"))

    def test_guia(self):
        texto = ("# Python Command Center\n## Requisitos\nPython 3.11\n"
                 "## Ejecución\nDesde entrega usa python3 -m centro.\n"
                 "## Pruebas\npython3 -m centro.pruebas\n## Ejemplo\nAna. Acciones: 4")
        self.assertTrue(guia_valida(texto))
        self.assertFalse(guia_valida(texto.replace("usa python3 -m centro.", "inicia.")))
        self.assertFalse(guia_valida(texto.replace("Acciones: 4", "Acciones: 5")))

    def test_zip_solo_entrega_y_no_sobrescribe(self):
        with TemporaryDirectory() as d:
            raiz = Path(d).resolve()
            (raiz / "entrega/centro").mkdir(parents=True)
            for nombre in RUTAS.values():
                (raiz / nombre).write_text("original")
            (raiz / "entrega/.env").write_text("no incluir")
            contenidos = leer_entrega(raiz, 4)
            zip1 = empaquetar(raiz, contenidos)
            contenidos["final-readme"] = b"modificado"
            zip2 = empaquetar(raiz, contenidos)
            self.assertNotEqual(zip1, zip2)
            with ZipFile(raiz / zip1) as z:
                self.assertEqual(set(z.namelist()), set(RUTAS.values()))
                self.assertEqual(z.read("entrega/README.md"), b"original")

    def test_control_de_version(self):
        with TemporaryDirectory() as d, patch.object(server, "BASE", Path(d).resolve()):
            raiz = Path(d).resolve()
            (raiz / "entrega/centro").mkdir(parents=True)
            for clave, nombre in RUTAS.items():
                self.assertEqual(server.ARCHIVOS[clave], nombre)
                (raiz / nombre).write_text("base")
            registros = {"12": dict(ok=True, huella=firmas(leer_entrega(raiz, 4)))}
            (raiz / ".curso").mkdir()
            (raiz / ".curso/resultados.json").write_text(json.dumps(registros))
            self.assertFalse(server.progreso()["12"]["cambio"])
            (raiz / "entrega/README.md").write_text("cambio")
            self.assertTrue(server.progreso()["12"]["cambio"])

    def test_enlace_fuera_de_entrega(self):
        with TemporaryDirectory() as d:
            raiz = Path(d).resolve()
            (raiz / "entrega/centro").mkdir(parents=True)
            (raiz / "otro.py").write_text("otra carpeta")
            (raiz / "entrega/centro/__init__.py").symlink_to(raiz / "otro.py")
            with self.assertRaisesRegex(ValueError, "__init__"):
                leer_entrega(raiz, 1)
