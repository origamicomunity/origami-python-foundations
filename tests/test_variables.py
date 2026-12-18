import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from .variables import evaluar_variables, pantalla3, firma_programa, CONFIG, NUEVA
from visualizer import server


class Variables(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.archivo = Path(carpeta.name) / "main.py"

    def programa(self, etapa):
        config = NUEVA if etapa == 4 else CONFIG
        lineas = [f"{k} = {v!r}" for k, v in config.items()]
        lineas.extend(['titulo = nombre + " v" + version', 'barra = "=" * ancho',
                       'separador = "-" * ancho', 'saludo = "Bienvenido, " + usuario + "."'])
        expresiones = {0:"barra", 1:"titulo.center(ancho)", 2:"barra", 5:"separador",
                       12:"separador", 23:"barra", 24:"saludo", 26:"barra"}
        campos = {6:"nombre", 7:"version", 8:"usuario", 9:"entorno",
                  13:"estado", 14:"modulos", 20:"estado", 21:"modulos"}
        for i, fila in enumerate(pantalla3(etapa).splitlines()):
            if i == 13:
                lineas.extend(['estado = "Iniciando"', 'modulos = 0'])
            if i == 20:
                lineas.append('estado = "Operativo"')
            expr = expresiones.get(i, repr(fila))
            if i in campos:
                expr = repr(fila.split(":")[0] + ":") + ", " + campos[i]
            lineas.append(f"print({expr})")
            if i in (16, 17, 18):
                lineas.append("modulos = modulos + 1")
        return "\n".join(lineas)

    def probar(self, etapa, codigo, base=None):
        self.archivo.write_text(codigo, encoding="utf8")
        criterios = evaluar_variables("3", pantalla3(etapa), self.archivo, etapa, base)
        return all(ok for ok, _ in criterios)

    def test_mision(self):
        for etapa in (1, 2, 3):
            self.assertTrue(self.probar(etapa, self.programa(etapa)))
        base = firma_programa(self.archivo)
        nuevo = self.programa(4)
        self.assertFalse(self.probar(4, nuevo))
        self.assertTrue(self.probar(4, nuevo + "\n# Versión nueva", base))
        self.assertFalse(self.probar(4, nuevo + "\nx = 1", base))

    def test_salida_sin_variables(self):
        for antes, despues in [('modulos + 1', '3'), ('print(saludo)', 'print("Bienvenido, Rene.")'),
                               ('"=" * ancho', '"=" * 48'), ('nombre + " v" + version', '"PYTHON COMMAND CENTER v1.1"')]:
            with self.subTest(antes=antes):
                self.assertFalse(self.probar(3, self.programa(3).replace(antes, despues)))

    def test_historial(self):
        with TemporaryDirectory() as dir, patch.object(server,"BASE",Path(dir).resolve()):
            root=Path(dir)
            (root/"main.py").write_text("ancho = 48")
            (root/".curso").mkdir()
            (root/".curso/resultados.json").write_text(json.dumps({
                "1":{"ok":True,"huella":"a"}, "2":{"ok":True,"huella":"b"}, "3.1":{"ok":True,"huella":"c","practica":"arranque"}}))
            datos=server.progreso()
            self.assertTrue(datos["1"]["anterior"] and datos["2"]["anterior"])
            self.assertNotIn("anterior",datos["3.1"])
            self.assertEqual(server.ARCHIVOS["03.8"], "labs/03.8.py")
