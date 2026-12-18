import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from .variables import evaluar_variables, pantalla3
from visualizer import server


class Variables(unittest.TestCase):
    def test_cambios_de_datos(self):
        with TemporaryDirectory() as dir:
            archivo = Path(dir)/"main.py"
            def probar(ancho, version, etapa, titulo="titulo"):
                archivo.write_text(f'''ancho = {ancho}
nombre = "PYTHON COMMAND CENTER"
version = "{version}"
titulo = nombre + " v" + version
print("-" * ancho)
print({titulo}.center(ancho))
print("-" * ancho)
print()
print("Bienvenido a tu centro de comandos.")
''',encoding="utf8")
                criterios = evaluar_variables("3.2" if etapa==2 else "3", pantalla3(etapa, "-"), archivo, etapa)
                return all(ok for ok,_ in criterios)
            self.assertTrue(probar(44,"1.0",2))
            self.assertTrue(probar(48,"1.1",3))
            self.assertFalse(probar(48,"1.1",3,'"PYTHON COMMAND CENTER v1.1"'))
            self.assertFalse(probar(48,"1.0",3))

    def test_historial(self):
        with TemporaryDirectory() as dir, patch.object(server,"BASE",Path(dir).resolve()):
            root=Path(dir)
            (root/"main.py").write_text("ancho = 48")
            (root/".curso").mkdir()
            (root/".curso/resultados.json").write_text(json.dumps({
                "1":{"ok":True,"huella":"a"}, "2":{"ok":True,"huella":"b"}, "3.1":{"ok":True,"huella":"c"}}))
            datos=server.progreso()
            self.assertTrue(datos["1"]["anterior"] and datos["2"]["anterior"])
            self.assertNotIn("anterior",datos["3.1"])
            self.assertEqual(server.ARCHIVOS["03.8"], "labs/03.8.py")
