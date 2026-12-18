from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch
from visualizer import server
from tests.formato import pantalla, evaluar_formato


class Formato(unittest.TestCase):
    def test_continuidad(self):
        with TemporaryDirectory() as dir, patch.object(server, "BASE", Path(dir).resolve()):
            archivo = Path(dir)/"main.py"
            archivo.write_text('print("-" * 44)\nprint("PYTHON COMMAND CENTER".center(44))\nprint("-" * 44)')
            criterios = evaluar_formato("2", pantalla(44).replace("=","-"), archivo, 44)
            self.assertTrue(all(ok for ok,_ in criterios))
            registro = Path(dir)/".curso"/"resultados.json"
            registro.parent.mkdir()
            registro.write_text(json.dumps({"1":{"huella":"original","ok":True},"2.1":{"ok":True}}))
            anterior = server.progreso()["1"]
            self.assertTrue(anterior["anterior"] and anterior["cambio"])
            self.assertEqual(server.ARCHIVOS["02.8"], "labs/02.8.py")

    def test_rechaza_una_salida_sin_tecnica(self):
        with TemporaryDirectory() as dir:
            archivo = Path(dir)/"main.py"
            archivo.write_text("print("+repr(pantalla(44))+")")
            self.assertFalse(all(ok for ok,_ in evaluar_formato("2", pantalla(44), archivo, 44)))
