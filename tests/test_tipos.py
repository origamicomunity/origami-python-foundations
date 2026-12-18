import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tests.tipos import pantalla4, firma_perfil, tecnica4
from tests.variables import pantalla3
from visualizer import server


class Tipos(unittest.TestCase):
    def test_perfiles(self):
        self.assertEqual(pantalla4(1), pantalla3(4))
        self.assertIn("5 operaciones · 1.5 s de pausa", pantalla4(2))
        self.assertIn("En marcha  : False", pantalla4(3))
        self.assertIn("En marcha  : True", pantalla4(3))
        self.assertIn("ORIGAMI TERMINAL v2.10", pantalla4(4))
        self.assertEqual(len(pantalla4(4).splitlines()[0]), 64)

    def test_solo_cambian_los_ajustes(self):
        with TemporaryDirectory() as d:
            archivo = Path(d) / "main.py"
            def firma(codigo):
                archivo.write_text(codigo, encoding="utf8")
                return firma_perfil(archivo)
            base = firma('version = "2.0"\nancho_texto = "056"')
            self.assertEqual(base, firma('version = "2.10"\nancho_texto = "064"'))
            self.assertNotEqual(base, firma('version = "2.10"\nancho_texto = "064"\nprint()'))

    def test_laboratorios_sin_conversiones(self):
        with TemporaryDirectory() as d:
            archivo = Path(d) / "lab.py"
            archivo.write_text('print("True False")')
            for clave in [f"04.{i}" for i in range(1, 9)] + ["extra04"]:
                self.assertFalse(tecnica4(clave, archivo))

    def test_progreso_acumulativo(self):
        with TemporaryDirectory() as d, patch.object(server, "BASE", Path(d).resolve()):
            root = Path(d)
            (root / "main.py").write_text("ancho = 64")
            (root / ".curso").mkdir()
            resultados = {k: dict(ok=True, huella="previa", practica="arranque")
                          for k in ("3.3", "3", "4.1", "4.2")}
            (root / ".curso/resultados.json").write_text(json.dumps(resultados))
            datos = server.progreso()
            for clave in ("3.3", "3", "4.1"):
                self.assertTrue(datos[clave]["anterior"])
            self.assertNotIn("anterior", datos["4.2"])
            self.assertEqual(server.ARCHIVOS["04.8"], "labs/04.8.py")
