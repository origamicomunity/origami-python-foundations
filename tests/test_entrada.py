from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch

from .entrada import casos, entrada_prueba, pantalla6, tecnica6
from visualizer import server
from comprobar import ejecutar


class Entrada(unittest.TestCase):
    def test_tres_sesiones(self):
        for caso, resultado in zip(casos(4), ("4 | Resto: 1", "2 | Resto: 0", "0 | Resto: 3")):
            salida = pantalla6(4, caso)
            self.assertIn(f"Bienvenido, {caso[0]}.", salida)
            self.assertTrue(salida.endswith(f"Informe de {caso[0]} | Grupos: {resultado}"))
            self.assertIn("Piezas: Por grupo: \nCALCULADORA", salida)

    def test_entrada_vacia_y_fin_de_archivo(self):
        with TemporaryDirectory() as d:
            archivo = Path(d)/"prueba.py"
            archivo.write_text("print(len(input()))")
            self.assertEqual(ejecutar(archivo, entrada_prueba([""]))[0], "0\n")
            with patch("builtins.print"):
                self.assertIn("EOFError", ejecutar(archivo, entrada_prueba([]))[1])

    def test_laboratorio_sin_lectura(self):
        with TemporaryDirectory() as d:
            archivo = Path(d)/"lab.py"
            archivo.write_text('print("0042 4")')
            self.assertFalse(tecnica6("06.4", archivo))
            archivo.write_text("codigo = input()\nprint(codigo, len(codigo))")
            self.assertTrue(tecnica6("06.4", archivo))

    def test_conserva_entrega_cinco(self):
        with TemporaryDirectory() as d, patch.object(server, "BASE", Path(d).resolve()):
            root = Path(d)
            (root / "main.py").write_text("usuario = input()")
            (root / ".curso").mkdir()
            datos = {k: dict(ok=True, huella="previa") for k in ("5", "6.1", "6.2")}
            (root / ".curso/resultados.json").write_text(json.dumps(datos))
            progreso = server.progreso()
            for clave in ("5", "6.1"):
                self.assertTrue(progreso[clave]["anterior"])
            self.assertNotIn("anterior", progreso["6.2"])
            self.assertEqual(server.ARCHIVOS["06.8"], "labs/06.8.py")

    def test_entrega_aislada_y_repetible(self):
        from .entrada import empaquetar_terminal
        from hashlib import sha256
        from zipfile import ZipFile
        with TemporaryDirectory() as d:
            raiz = Path(d)
            programa = b'print("Mi terminal")\n'
            (raiz / "main.py").write_bytes(programa)
            (raiz / ".env").write_text("solo local")
            with self.assertRaises(OSError):
                empaquetar_terminal(raiz, "version anterior")
            self.assertEqual(list(raiz.glob("*.zip")), [])
            for nombre in ["Terminal-Interactiva.zip", "Terminal-Interactiva-2.zip"]:
                self.assertEqual(empaquetar_terminal(raiz, sha256(programa).hexdigest()), nombre)
                with ZipFile(raiz / nombre) as z:
                    self.assertEqual(set(z.namelist()), {"main.py", "README.md"})
                    self.assertEqual(z.read("main.py"), programa)
                    self.assertIn("Luz | 20 | 4 | 5 | 0", z.read("README.md").decode())
