import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from comprobar import ejecutar
from .bucles import SESIONES, pantalla8
from visualizer import server


class Bucles(TestCase):
    def test_historial(self):
        resumenes = [(0, "Ninguna"), (2, "Consultar información"), (1, "Convertir temperatura"),
                     (2, "Saludar"), (2, "Convertir temperatura"), (1, "Calcular")]
        for sesion, (n, ultima) in zip(SESIONES, resumenes, strict=True):
            salida = pantalla8(4, sesion)
            self.assertEqual(salida.count("Nombre: "), 1)
            self.assertEqual(salida.count("Opción: "), len(sesion)-1)
            self.assertTrue(salida.endswith(f"Hasta pronto.\nAcciones: {n}\nÚltima: {ultima}"))

    def test_salida_excesiva(self):
        with TemporaryDirectory() as d:
            archivo = Path(d) / "main.py"
            archivo.write_text('while True:\n    print("MENÚ")')
            salida, aviso = ejecutar(archivo, limitar=True)
            self.assertIsNone(salida)
            self.assertIn("Demasiada salida", aviso)

    def test_progreso(self):
        with TemporaryDirectory() as d, patch.object(server, "BASE", Path(d).resolve()):
            root = Path(d)
            (root / "main.py").write_text("historial = []")
            (root / ".curso").mkdir()
            datos = {k: dict(ok=True, huella="previa") for k in ("7", "8.1", "8.2")}
            (root / ".curso/resultados.json").write_text(json.dumps(datos))
            progreso = server.progreso()
            self.assertTrue(progreso["7"]["anterior"])
            self.assertTrue(progreso["8.1"]["anterior"])
            self.assertNotIn("anterior", progreso["8.2"])
            self.assertEqual(server.ARCHIVOS["08.8"], "labs/08.8.py")
            self.assertEqual(server.ARCHIVOS["extra08"], "labs/extra08.py")
