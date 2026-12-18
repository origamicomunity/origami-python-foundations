import ast
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from .validacion import CASOS10, pantalla10, protege
from visualizer import server


class Validacion(TestCase):
    def test_recuperacion(self):
        salida = pantalla10(CASOS10[4])
        self.assertEqual(salida.count("MENÚ"), 6)
        self.assertIn("Fahrenheit: 27.5", salida)
        self.assertTrue(salida.endswith("Acciones: 1\nÚltima: Convertir temperatura"))
        self.assertEqual(salida.count("Por grupo:"), 1)

    def test_rechazo_despues_de_exito(self):
        salida = pantalla10(("Ana", ("1",), ("2", 3, 0), ("5",)))
        self.assertTrue(salida.endswith("Acciones: 1\nÚltima: Saludar"))

    def test_captura_especifica(self):
        for tipo in ["ValueError", "Exception", "TypeError"]:
            arbol = ast.parse(f"try:\n    a = int(input())\nexcept {tipo}:\n    pass")
            self.assertEqual(protege(arbol, "int"), tipo == "ValueError")
            self.assertFalse(protege(arbol, "float"))

    def test_progreso_dos_digitos(self):
        with TemporaryDirectory() as d, patch.object(server, "BASE", Path(d).resolve()):
            root = Path(d)
            (root / "main.py").write_text("print(1)")
            (root / ".curso").mkdir()
            datos = {k: dict(ok=True, huella="previa") for k in ("9", "10.1", "10.2")}
            (root / ".curso/resultados.json").write_text(json.dumps(datos))
            progreso = server.progreso()
            self.assertTrue(progreso["9"]["anterior"])
            self.assertTrue(progreso["10.1"]["anterior"])
            self.assertNotIn("anterior", progreso["10.2"])
            self.assertEqual(server.ARCHIVOS["extra10"], "labs/extra10.py")
