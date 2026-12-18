import ast
import json
from contextlib import redirect_stdout
from io import StringIO
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from comprobar import ejecutar
from .funciones import probar_funciones, usa_resultados, tecnica9
from visualizer import server


class Funciones(TestCase):
    def test_uso_del_retorno(self):
        for linea, valido in [("convertir(c)", False), ("f = convertir(c)", True),
                              ("print(convertir(c))", True), ("print(c)", False)]:
            bucle = ast.parse("while activo:\n    " + linea).body[0]
            self.assertEqual(usa_resultados(bucle, {"convertir"}), valido)

    def test_funcion_independiente(self):
        with TemporaryDirectory() as d:
            archivo = Path(d) / "main.py"
            for cuerpo, esperado in [("return c * 9 / 5 + 32", True), ("return 77", False),
                                     ("return celsius * 9 / 5 + 32", False),
                                     ("print(c * 9 / 5 + 32)", False), ("return input()", False)]:
                archivo.write_text("celsius = 25\ndef convertir(c):\n    " + cuerpo)
                with redirect_stdout(StringIO()):
                    criterios, _ = probar_funciones(archivo, 2, partial(ejecutar, limitar=True), False)
                self.assertEqual(criterios[3][0], esperado, cuerpo)

    def test_laboratorio_sin_funcion(self):
        with TemporaryDirectory() as d:
            archivo = Path(d) / "main.py"
            archivo.write_text("print(24)")
            self.assertFalse(tecnica9("09.4", archivo))

    def test_progreso(self):
        with TemporaryDirectory() as d, patch.object(server, "BASE", Path(d).resolve()):
            root = Path(d)
            (root / "main.py").write_text("def convertir(c):\n    return c * 9 / 5 + 32")
            (root / ".curso").mkdir()
            datos = {k: dict(ok=True, huella="previa") for k in ("8", "9.1", "9.2")}
            (root / ".curso/resultados.json").write_text(json.dumps(datos))
            progreso = server.progreso()
            self.assertTrue(progreso["8"]["anterior"])
            self.assertTrue(progreso["9.1"]["anterior"])
            self.assertNotIn("anterior", progreso["9.2"])
            self.assertEqual(server.ARCHIVOS["09.8"], "labs/09.8.py")
            self.assertEqual(server.ARCHIVOS["extra09"], "labs/extra09.py")
