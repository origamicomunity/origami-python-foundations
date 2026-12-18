import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from .condicionales import CASOS, pantalla7, tecnica7, estructura_menu
from visualizer import server


class Condicionales(TestCase):
    def test_preguntas_exclusivas(self):
        self.assertEqual(len(CASOS), 11)
        for caso in CASOS:
            texto = pantalla7(4, caso)
            self.assertEqual(texto.count("Opción: "), 1)
            self.assertEqual("Piezas: " in texto, caso[1] == "2")
            self.assertEqual("Celsius: " in texto, caso[1] == "3")
        self.assertTrue(pantalla7(4, ("Ana", "")).endswith("Opción inválida."))

    def test_limites(self):
        for a, b in ((8, 0), (-1, 4), (8, -1)):
            salida = pantalla7(4, ("Leo", "2", a, b))
            self.assertTrue(salida.endswith("Revisa las cantidades."))
            self.assertNotIn("CALCULADORA", salida)
        self.assertTrue(pantalla7(4, ("Leo", "2", 0, 4)).endswith("Grupos: 0 | Resto: 0"))
        self.assertTrue(pantalla7(4, ("Leo", "3", -2.5)).endswith("Fahrenheit: 27.5"))

    def test_cadena_y_ramas(self):
        with TemporaryDirectory() as d:
            archivo = Path(d) / "main.py"
            codigo = 'if opcion == "1":\n    pass\nelif opcion == "5":\n    pass\nelse:\n    pass'
            archivo.write_text(codigo)
            self.assertEqual(set(estructura_menu(archivo, 1)), {"1", "5"})
            self.assertTrue(tecnica7("07.5", archivo))
            archivo.write_text(codigo.replace("elif", "if"))
            self.assertFalse(estructura_menu(archivo, 1))
            self.assertFalse(tecnica7("07.5", archivo))

    def test_progreso(self):
        with TemporaryDirectory() as d, patch.object(server, "BASE", Path(d).resolve()):
            root = Path(d)
            (root / "main.py").write_text("opcion = input()")
            (root / ".curso").mkdir()
            datos = {k: dict(ok=True, huella="previa") for k in ("6", "7.1", "7.2")}
            (root / ".curso/resultados.json").write_text(json.dumps(datos))
            progreso = server.progreso()
            self.assertTrue(progreso["6"]["anterior"])
            self.assertTrue(progreso["7.1"]["anterior"])
            self.assertNotIn("anterior", progreso["7.2"])
            self.assertEqual(server.ARCHIVOS["07.8"], "labs/07.8.py")
