import unittest
from tests.criterios import evaluar, TITULO, SALUDO


def pasa(salida, unidad="1"):
    return all(ok for ok, _ in evaluar(unidad, salida))


class Pantalla(unittest.TestCase):
    def setUp(self):
        self.barra = "=" * 36
        self.marco = "\n".join([self.barra, TITULO, self.barra])
        self.final = self.marco + "\n\n" + SALUDO

    def test_parciales(self):
        self.assertTrue(pasa(TITULO, "1.1"))
        self.assertFalse(pasa(TITULO, "1.2"))
        self.assertTrue(pasa(self.marco, "1.2"))
        self.assertFalse(pasa(self.marco))

    def test_alternativas(self):
        for signo in "=-*":
            self.assertTrue(pasa(self.final.replace("=", signo).replace(TITULO, TITULO.center(36))+"\n"))

    def test_fallos(self):
        for error in ["", self.final.lower(), self.final[1:], self.final+"\nextra",
                      self.final.replace("\n\n","\n"), self.final[:-1], self.final.replace("=", "+")]:
            self.assertFalse(pasa(error))

    def test_regresion(self):
        self.assertTrue(pasa(self.final, "0"))
        self.assertTrue(pasa(TITULO.title(), "0"))
        self.assertFalse(pasa(TITULO.title(), "1.1"))
