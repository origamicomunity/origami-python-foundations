import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .operadores import firma_calculo, pantalla5, tecnica5
from .tipos import pantalla4
from visualizer import server


class Operadores(unittest.TestCase):
    def test_continua_el_perfil(self):
        for etapa in range(1, 5):
            self.assertTrue(pantalla5(etapa).startswith(pantalla4(4) + "\n\nCALCULADORA\n"))
        self.assertIn("División: 2.0", pantalla5(1))
        self.assertIn("Promedio: 7.5", pantalla5(2))
        self.assertTrue(pantalla5(3).endswith("Reparto exacto: True\nDisponible: True\nRevisar: False"))
        self.assertTrue(pantalla5(4).endswith("Reparto exacto: False\nDisponible: True\nRevisar: True"))

    def test_solo_cambian_los_operandos(self):
        with TemporaryDirectory() as d:
            archivo = Path(d) / "main.py"
            def firma(a, b, limite):
                archivo.write_text(f"primero = {a}\nsegundo = {b}\nlimite = {limite}")
                return firma_calculo(archivo)
            base = firma(10, 5, 8)
            self.assertEqual(base, firma(17, 4, 8))
            self.assertNotEqual(base, firma(17, 4, 9))

    def test_cortocircuito(self):
        with TemporaryDirectory() as d:
            archivo = Path(d) / "lab.py"
            for expr, ok in [("False", False), ("a % b == 0 and b != 0", False),
                             ("b != 0 and a % b == 0", True)]:
                archivo.write_text(f"a = 12\nb = 0\nprint({expr})")
                self.assertEqual(tecnica5("05.8", archivo), ok)

    def test_progreso_anterior(self):
        with TemporaryDirectory() as d, patch.object(server, "BASE", Path(d).resolve()):
            root = Path(d)
            (root / "main.py").write_text("primero = 17")
            (root / ".curso").mkdir()
            datos = {k: dict(ok=True, huella="previa") for k in ("4", "5.1", "5.2", "5.3", "5")}
            (root / ".curso/resultados.json").write_text(json.dumps(datos))
            progreso = server.progreso()
            for clave in ("4", "5.1", "5.2", "5.3"):
                self.assertTrue(progreso[clave]["anterior"])
            self.assertNotIn("anterior", progreso["5"])
            self.assertEqual(server.ARCHIVOS["05.8"], "labs/05.8.py")
