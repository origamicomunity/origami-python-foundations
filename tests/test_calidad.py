import ast
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from .calidad import archivos11, casos_pendientes, contrato, huella11
from visualizer import server


class Calidad(TestCase):
    def test_documentacion(self):
        self.assertTrue(contrato(ast.parse('def f(n: int) -> int:\n    """Incrementa."""\n    return n + 1'), "f"))
        self.assertFalse(contrato(ast.parse('def f(n: int) -> int:\n    return n + 1'), "f"))
        self.assertFalse(contrato(ast.parse('def f(n) -> int:\n    """Incrementa."""\n    return n + 1'), "f"))

    def test_repetir_el_mismo_caso_no_aumenta_cobertura(self):
        t = ast.parse("assert convertir(25) == 77\n" * 6)
        self.assertEqual(len(casos_pendientes(t)), 5)
        self.assertIn("convertir(-40)", casos_pendientes(t))

    def test_firmas(self):
        with TemporaryDirectory() as d, patch.object(server, "BASE", Path(d).resolve()):
            root = Path(d)
            for nombre in archivos11(4):
                (root / (nombre + ".py")).write_text("# base")
            datos = {k: dict(ok=True, huella=huella11(root, i))
                     for i, k in enumerate(("11.1", "11.2", "11.3", "11"), 1)}
            (root / ".curso").mkdir()
            (root / ".curso/resultados.json").write_text(json.dumps(datos))
            self.assertFalse(server.progreso()["11"]["cambio"])
            (root / "menu.py").write_text("# cambio")
            progreso = server.progreso()
            self.assertTrue(progreso["11"]["cambio"])
            self.assertFalse(progreso["11.1"]["cambio"])
            self.assertTrue(progreso["11.2"]["anterior"])
            self.assertEqual(server.ARCHIVOS["11.8"], "labs/11.8.py")
            self.assertEqual(server.ARCHIVOS["pruebas"], "pruebas.py")
