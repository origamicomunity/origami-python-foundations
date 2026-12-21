"""Recorrido del editor. Todo el Git de estas pruebas vive en carpetas temporales."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from aula import atender, ejecutar, ErrorAlumno, repo, PASOS, LABS, simular


class Aula(unittest.TestCase):
    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.base = Path(temporal.name).resolve()
        self.d = atender(self.base, dict(accion="conectar", nombre="demo", reto="0.1"))
        self.proyecto = self.d["proyecto"]
        self.remoto = self.base / "practica.git"

    def pedir(self, accion, reto, codigo="", ultimo=None):
        r = atender(self.base, dict(accion=accion, proyecto=self.proyecto, reto=reto,
                    codigo=codigo, ultimo=self.d["repo"]["ultimo"] if ultimo is None else ultimo))
        if "repo" in r:
            self.d = r
        return r

    def test_github_no_acepta_cuenta_ajena_ni_repos_de_origami(self):
        with patch("aula.github", return_value={"login":"alumna","id":12}):
            for nombre in ("otra/carpeta", "origamicomunity/origami-python-foundations", "/tmp/prueba"):
                with self.assertRaises(ErrorAlumno):
                    atender(self.base, {"accion":"conectar", "nombre":nombre})

    def test_solo_enviar_si_aprueba_y_sin_retroceder(self):
        inicio = self.d["codigo"]
        marca = 'print("Python Command Center - Sol")'
        self.assertIn("fallos", self.pedir("enviar", "0.1", inicio))
        self.assertIn("fallos", self.pedir("enviar", "0.1", 'print("'))
        self.assertIn("Sol", self.pedir("ejecutar", "0.1", marca)["salida"])
        self.assertFalse(repo.git(self.remoto, "branch"))
        with self.assertRaises(ErrorAlumno):
            self.pedir("enviar", "1", inicio)
        self.pedir("enviar", "0.1", marca)
        self.assertEqual(repo.git(self.remoto, "show", "main:main.py"), marca)
        with self.assertRaises(ErrorAlumno):
            self.pedir("enviar", "0", inicio, ultimo="")
        self.pedir("enviar", "0", inicio)
        self.assertIn("Sol", self.pedir("estado","0.1")["codigo"])
        with self.assertRaises(ErrorAlumno):
            self.pedir("enviar", "0.1", marca)
        self.pedir("enviar", "lab-01.5", 'print("Opciones", 5)')
        self.assertEqual(repo.git(self.remoto, "show", "main:main.py"), inicio.strip())
        self.assertEqual(repo.git(self.remoto, "ls-tree", "-r", "--name-only", "main"), "labs/01.5.py\nmain.py")
        self.assertEqual(repo.git(self.remoto, "rev-list", "--count", "main"), "3")

    def test_tecnica_aplicada_antes_de_tiempo(self):
        self.pedir("enviar", "0.1", 'print("Python Command Center - Sol")')
        self.pedir("enviar", "0", 'print("Python Command Center")')
        titulo = 'print("PYTHON COMMAND CENTER".center(36))'
        marco = '\n'.join(['print("=" * 36)', titulo, 'print("=" * 36)'])
        completo = marco + '\nprint()\nprint("Bienvenido a tu centro de comandos.")'
        for reto, texto in (("1.1", titulo), ("1.2", marco), ("1", completo),
                            ("2.1", completo), ("2.2", completo)):
            self.pedir("enviar", reto, texto)
        self.assertEqual(self.d["siguiente"], "2")
        self.assertEqual(repo.git(self.remoto, "rev-list", "--count", "main"), "7")

    def test_reintento_sin_duplicado(self):
        with patch.object(repo, "enviar", side_effect=repo.ErrorGit("Sin conexión")):
            self.pedir("enviar", "0.1", 'print("Python Command Center - Uno")')
        self.assertFalse(self.d["repo"]["historial"])
        self.assertTrue(self.d["repo"]["pendiente"])
        self.pedir("sincronizar", "0.1")
        self.pedir("sincronizar", "0.1")
        self.assertEqual(repo.git(self.remoto, "rev-list", "--count", "main"), "1")
        self.assertIn("Uno", self.d["ultimaSalida"])

    def test_recorrido_y_laboratorios(self):
        self.assertEqual(len(PASOS), 24)
        self.assertEqual(len(LABS), 54)
        self.assertEqual(PASOS[-4:], ("6.1", "6.2", "6.3", "6"))
        for u in range(3, 7):
            self.assertEqual(PASOS[4*u-4:4*u], (f"{u}.1", f"{u}.2", f"{u}.3", str(u)))
        with self.assertRaises(ErrorAlumno):
            self.pedir("estado", "lab-07.1")
        self.assertIn("fallos", self.pedir("enviar", "lab-05.8", 'print(False)'))
        self.assertIn("fallos", self.pedir("enviar", "lab-06.2", 'print("Ciudad: Lima")'))
        self.assertFalse(repo.git(self.remoto, "branch"))
        codigo = 'ciudad = input("Ciudad: ")\nprint(ciudad)'
        self.pedir("enviar", "lab-06.2", codigo)
        self.assertEqual(repo.git(self.remoto, "show", "main:labs/06.2.py"), codigo)
        self.assertEqual(self.d["siguiente"], "0.1")

    def test_preguntas_interactivas_y_entrada_automatica(self):
        lab = "lab-06.7"
        texto = 'print("Reparto")\na = int(input("Piezas: "))\nb = int(input("Por grupo: "))\nprint(a // b, a % b)'
        def probar(*respuestas):
            return self.pedir("ejecutar", lab, {"texto": texto, "respuestas": respuestas})
        self.assertEqual(probar()["pregunta"], "Piezas: ")
        self.assertEqual(probar("17"), {"pregunta": "Por grupo: ", "salida": "Reparto\nPiezas: 17\n"})
        self.assertIn("4 1", probar("17", "4")["salida"])
        self.assertIn("ZeroDivisionError", probar("17", "0")["fallos"][0])
        self.assertIn("ValueError", probar("cinco")["fallos"][0])
        self.assertFalse(repo.git(self.remoto, "branch"))
        self.assertIn("fallos", self.pedir("enviar", lab, {"texto": texto, "respuestas": ["19","4"]}))
        self.assertIn("fallos", self.pedir("enviar", lab, texto + "\ninput()"))
        self.assertEqual(simular('print(input(), input(), input())', "6"),
                         ["Ana Sol 17 4\n", "Leo 10 5\n", "Inés 3 5\n"])
        self.assertFalse(repo.git(self.remoto, "branch"))

    def test_operaciones_del_editor(self):
        self.assertEqual(ejecutar('dato = "008"\nanterior = dato\ndato = int(dato)\nprint(anterior, dato)'),
                         "008 8\n")
        self.assertEqual(ejecutar('ultimo = None\nprint(type(ultimo), isinstance(ultimo, str))'),
                         "<class 'NoneType'> False\n")
        self.assertEqual(ejecutar('activo = True\nprint(activo and not False, 3 ** 4, 17 // 4, 17 % 4)'),
                         "True 81 4 1\n")
        self.assertEqual(ejecutar('n = 0\nprint(n != 0 and 12 % n == 0, not n or 12 // n)'),
                         "False True\n")
        with self.assertRaisesRegex(ErrorAlumno, "NameError"):
            ejecutar("print(falta)")

    def test_aislamiento_del_codigo(self):
        for codigo in ('import os', 'open("main.py")', 'print("a".__class__)', 'print("a" * 999999999)',
                       'print("a".center(999999999))', 'print(2 ** 12345678)', 'while True: pass',
                       'print("a", file=None)', 'tipo = type(1)\ntipo("2")', 'print(type(input).__bases__)', 'print("a" * 4000 * 4000)'):
            with self.subTest(codigo=codigo), self.assertRaises(ErrorAlumno):
                ejecutar(codigo)
        self.assertEqual(ejecutar('print(print("Inicio"))'), "Inicio\nNone\n")
        self.assertEqual(ejecutar('print("  GO ".strip().center(8, "-"))'), "---GO---\n")
        self.assertEqual(ejecutar('print(12,11,2026,sep="/",end="!")'), "12/11/2026!")
