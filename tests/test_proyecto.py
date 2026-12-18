"""Recorrido sobre una copia temporal. No cambia main.py ni el progreso del alumno."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from visualizer import server


class Proyecto(unittest.TestCase):
    def test_entrega_acumulativa_y_edicion_posterior(self):
        with TemporaryDirectory() as carpeta:
            raiz = Path(carpeta)
            fuente = Path(__file__).resolve().parents[1]
            shutil.copy(fuente / "comprobar.py", raiz)
            shutil.copytree(fuente / "tests", raiz / "tests", ignore=shutil.ignore_patterns("__pycache__"))
            programa = raiz / "main.py"

            def comprobar(reto, codigo, esperado=0):
                programa.write_text(codigo, encoding="utf8")
                resultado = subprocess.run([sys.executable, "-B", "comprobar.py", reto],
                                           cwd=raiz, capture_output=True, text=True, timeout=10)
                self.assertEqual(resultado.returncode, esperado, resultado.stdout + resultado.stderr)

            titulo = 'print("PYTHON COMMAND CENTER")'
            barra = 'print("-" * 36)'
            marco = "\n".join((barra, titulo, barra))
            final = marco + '\nprint()\nprint("Bienvenido a tu centro de comandos.")'
            comprobar("1.1", 'print("Python Command Center")', 1)
            comprobar("1.1", titulo)
            comprobar("1.2", marco)
            comprobar("1", final)
            historial = json.loads((raiz / ".curso/resultados.json").read_text())
            self.assertTrue(all(historial[k]["ok"] for k in ("1.1", "1.2", "1")))
            with patch.object(server, "BASE", raiz.resolve()):
                self.assertFalse(server.progreso()["1"]["cambio"])
                programa.write_text(marco, encoding="utf8")
                self.assertTrue(server.progreso()["1"]["cambio"])
