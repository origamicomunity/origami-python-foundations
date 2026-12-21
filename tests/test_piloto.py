"""De un clon vacío al primer mantenimiento. Remotos aislados, sin red ni credenciales."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

RAIZ = Path(__file__).resolve().parents[1]
TITULO = "PYTHON COMMAND CENTER"
SALUDO = "Bienvenido a tu centro de comandos."


def pantalla(ancho=36, signo="=", margen=" ", repetir=False, centrar=False):
    barra = f'print("{signo}" * {ancho})' if repetir else f'print("{signo * ancho}")'
    titulo = f'print("{TITULO}".center({ancho}))' if centrar else f'print("{margen}{TITULO}")'
    return "\n".join((barra, titulo, barra, "print()", f'print("{SALUDO}")'))


class Piloto(unittest.TestCase):
    def orden(self, *args, carpeta=None, entrada=None, exito=True):
        p = subprocess.run(args, cwd=carpeta or self.repo, capture_output=True, text=True,
                           input=entrada, timeout=18)
        self.assertEqual(p.returncode == 0, exito, p.stdout + p.stderr)
        return p.stdout.strip()

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.remoto = self.base / "alumno.git"
        self.repo = self.base / "alumno"
        self.orden("git", "init", "--bare", "-b", "main", self.remoto, carpeta=self.base)
        self.orden("git", "clone", self.remoto, self.repo, carpeta=self.base)
        self.orden("git", "config", "user.name", "Estudiante de prueba")
        self.orden("git", "config", "user.email", "alumno@example.test")
        self.instalar = (sys.executable, "-B", RAIZ / "conectar.py")
        self.orden(*self.instalar, entrada="SI\n")
        self.archivo = self.repo / "main.py"

    def datos(self):
        return json.loads((self.repo / ".curso/resultados.json").read_text())

    def comprobar(self, clave, codigo=None, exito=True):
        if codigo is not None:
            self.archivo.write_text(codigo, encoding="utf8")
        return self.orden(sys.executable, "-B", "comprobar.py", *clave.split(), exito=exito)

    def remoto_git(self, *args):
        return self.orden("git", *args, carpeta=self.remoto)

    def test_desde_cero(self):
        self.comprobar("0", exito=False)
        self.comprobar("0.1", exito=False)
        self.assertEqual(self.remoto_git("branch"), "")
        (self.repo / "privado.txt").write_text("personal")
        self.orden("git", "add", "privado.txt")
        self.comprobar("0.1", 'print("Python Command Center - Luz")')
        self.comprobar("0", 'print("Python Command Center")')
        self.comprobar("1.1", 'print("PYTHON COMMAND CENTER")')
        self.comprobar("1.2", "\n".join(pantalla(signo="-").splitlines()[:3]))
        self.comprobar("1.3", pantalla(signo="-"))
        self.comprobar("1")
        self.assertEqual(self.remoto_git("rev-list", "--count", "HEAD"), "5")
        self.assertIn("espacios", self.comprobar("2.1", pantalla(36,"-","",True), False))
        self.assertIn("Línea 1", self.comprobar("2.1", pantalla(repetir=True), False))
        self.comprobar("2.1", pantalla(36, "-", repetir=True))
        self.comprobar("2.2", pantalla(36, "-", repetir=True, centrar=True))
        final = pantalla(44, "-", repetir=True, centrar=True)
        self.comprobar("2.3", final)
        self.comprobar("2")
        self.assertEqual(self.remoto_git("rev-list", "--count", "HEAD"), "8")
        self.assertEqual(self.remoto_git("show", "HEAD:main.py"), final)
        self.assertEqual(self.remoto_git("ls-tree", "-r", "--name-only", "HEAD"), "main.py")
        self.assertEqual(self.orden("git", "diff", "--cached", "--name-only"), "privado.txt")
        self.assertEqual(self.datos()["2.1"]["version"]["original"],self.datos()["1"]["version"]["salida"])
        self.comprobar("recuperar")
        self.comprobar("recuperar")
        self.assertEqual((self.repo / "recuperada-01-2.py").read_text(), pantalla(signo="-"))
        self.assertEqual(self.archivo.read_text(), final)
        self.orden(*self.instalar, entrada="SI\n", exito=False)

    def test_laboratorio_y_reintento(self):
        lab = self.repo / "labs/01.1.py"
        lab.write_text('print("Centro")\nprint("Listo")\nprint("Hola")')
        gancho = self.remoto / "hooks/pre-receive"
        gancho.write_text("#!/bin/sh\nexit 1\n")
        gancho.chmod(0o755)
        self.assertIn("Commit local", self.comprobar("lab 01.1", exito=False))
        self.assertTrue(self.datos()["repositorio"]["pendiente"])
        self.assertEqual(self.remoto_git("branch"), "")
        gancho.unlink()
        self.comprobar("sincronizar")
        self.comprobar("lab 01.1")
        self.assertEqual(self.remoto_git("rev-list", "--count", "HEAD"), "1")
        self.assertEqual(self.remoto_git("ls-tree", "-r", "--name-only", "HEAD"), "labs/01.1.py")
        self.assertEqual(self.datos()["lab-01.1"]["commit"], self.remoto_git("rev-parse", "HEAD"))
        self.assertFalse(self.datos()["repositorio"]["pendiente"])

    def test_dos_cambios_sin_conexion(self):
        gancho = self.remoto / "hooks/pre-receive"
        gancho.write_text("#!/bin/sh\nexit 1\n")
        gancho.chmod(0o755)
        self.comprobar("0.1", 'print("Python Command Center - Sol")', False)
        self.comprobar("0", 'print("Python Command Center")', False)
        self.assertEqual(len(self.datos()["repositorio"]["pendiente"]), 2)
        gancho.unlink()
        self.comprobar("sincronizar")
        self.assertEqual(self.remoto_git("rev-list", "--count", "HEAD"), "2")
        self.assertEqual(len(self.datos()["repositorio"]["historial"]), 2)

    def test_referencia_aislada(self):
        inicial = self.archivo.read_bytes()
        self.comprobar("recuperar")
        self.assertEqual(self.archivo.read_bytes(), inicial)
        self.assertNotIn("1", self.datos())
        self.comprobar("2.1", pantalla(margen="", repetir=True))
        self.assertEqual(self.datos()["2.1"]["version"]["base"], "referencia")

    def test_rechaza_otro_destino(self):
        otro = self.base / "otro.git"
        self.orden("git", "init", "--bare", otro)
        self.orden("git", "remote", "set-url", "origin", otro)
        self.assertIn("Cambió", self.comprobar("1.1", 'print("PYTHON COMMAND CENTER")',False))
        self.assertEqual(self.orden("git", "branch", carpeta=otro), "")
        self.assertEqual(self.remoto_git("branch"), "")
