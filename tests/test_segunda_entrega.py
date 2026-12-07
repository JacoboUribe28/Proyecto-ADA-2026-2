"""Pruebas de la lectura y solución de los datos de prueba de la segunda entrega (formato de la profesora).

Ejecutar desde la carpeta del proyecto:
    python -m unittest discover -s tests -v
"""

import json
import os
import random
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from red.reparto import repartir_dp  # noqa: E402
from red.segunda_entrega import (  # noqa: E402
    es_formato_segunda_entrega,
    resolver,
    tabla_desde_valores,
    verificar,
)
from red.utilidad import Tabla  # noqa: E402
from red.vecinos import ConBono, construir_adyacencia, repartir_aditivo_voraz, utilidad_aditiva  # noqa: E402

CARPETA = os.path.join(RAIZ, "casos", "segunda_entrega", "g2")


def cargar(nombre):
    with open(os.path.join(CARPETA, nombre), encoding="utf-8") as fh:
        return json.load(fh)


class TestDatosDePrueba(unittest.TestCase):
    def test_detecta_el_formato(self):
        for f in ("variante_1.json", "variante_2.json", "variante_3.json"):
            self.assertTrue(es_formato_segunda_entrega(cargar(f)))
        with open(os.path.join(RAIZ, "casos", "control", "control_costos.json"), encoding="utf-8") as fh:
            self.assertFalse(es_formato_segunda_entrega(json.load(fh)))

    def test_tabla_de_valores(self):
        u = tabla_desde_valores([0, 27, 49, 64], "prueba")
        self.assertEqual([u.valor(x) for x in range(4)], [0, 27, 49, 64])
        with self.assertRaises(ValueError):
            tabla_desde_valores([0, 1, 5], "prueba")  # no cóncava

    def test_variante_1_costos(self):
        r = resolver(cargar("variante_1.json"))
        self.assertEqual(r["entregado"]["A"], ["N01", "N08", "N05", "N02"])
        self.assertEqual((r["entregado"]["f"], r["entregado"]["costo"]), (12, 12))
        self.assertEqual(r["referencias"]["exacto"]["f"], 12)
        self.assertEqual(r["evaluaciones"], 65)
        self.assertTrue(all(v for _, v in verificar(r)))
        # Con 50 nodos baratos y W grande, el exacto y la enumeración se omiten (no se cuelga).
        d1 = cargar("variante_1.json")
        d1["nodos"] = [dict(n, id=f"M{i}{n['id']}") for i in range(5) for n in d1["nodos"]]
        d1["parametros"]["presupuesto_participacion_W"] = 60
        r = resolver(d1)
        self.assertNotIn("exacto", r["referencias"])
        self.assertTrue(all(v for _, v in verificar(r)))

    def test_variante_2_rondas(self):
        r = resolver(cargar("variante_2.json"))
        u, c = r["politicas"]["uniforme"], r["politicas"]["concentrado"]
        self.assertEqual((u["plan"], c["plan"]), ([5, 5, 5], [7, 5, 3]))
        # Ronda 1: los elegidos N01..N04 solo pueden recibir 1 cada uno; las dos políticas arrastran.
        self.assertEqual([ro["arrastre_sale"] for ro in u["rondas"]], [1, 0, 0])
        self.assertEqual([ro["arrastre_sale"] for ro in c["rondas"]], [3, 0, 0])
        self.assertEqual([ro["utilidad"] for ro in u["rondas"]], [30, 143, 171])
        self.assertEqual([ro["utilidad"] for ro in c["rondas"]], [30, 178, 118])
        self.assertEqual((u["utilidad_total"], c["utilidad_total"], r["gana"]), (344, 326, "uniforme"))
        self.assertTrue(all(v for _, v in verificar(r)))

    def test_variante_3_grafo(self):
        r = resolver(cargar("variante_3.json"))
        a, co = r["aditivo"], r["competencia"]
        self.assertEqual(a["voraz"]["utilidad"], 118)
        self.assertEqual(a["optimo_dp"]["utilidad"], 118)
        self.assertEqual(co["voraz"]["reparto"], {"N10": 2})
        self.assertEqual(co["voraz"]["utilidad"], 16)  # el voraz no da el óptimo, como dice el LEEME
        self.assertEqual(co["heuristica"]["reparto"], {"N09": 2})
        self.assertEqual(co["optimo"]["utilidad"], 18)
        self.assertEqual(co["heuristica"]["eleccion"], "conjunto independiente")
        self.assertTrue(all(v for _, v in verificar(r)))
        # Con B = 28 hay C(38, 10) repartos: la heurística corre y el exacto se omite.
        d = cargar("variante_3.json")
        d["competencia"]["parametros"]["presupuesto_ruido_B"] = 28
        co = resolver(d)["competencia"]
        self.assertNotIn("utilidad", co["optimo"])
        self.assertGreaterEqual(co["heuristica"]["utilidad"], co["voraz"]["utilidad"])


class TestAditivoConH(unittest.TestCase):
    def test_voraz_igual_a_dp_con_h(self):
        rnd = random.Random(7)
        for _ in range(150):
            n, B = rnd.randint(1, 6), rnd.randint(0, 9)
            utils = [Tabla(sorted((rnd.randint(0, 9) for _ in range(4)), reverse=True)) for _ in range(n)]
            h = Tabla(sorted((rnd.randint(0, 5) for _ in range(3)), reverse=True))
            aristas = [(i, j, 1.0) for i in range(n) for j in range(i + 1, n) if rnd.random() < 0.4]
            ady = construir_adyacencia(n, aristas)
            caps = [rnd.randint(0, 4) for _ in range(n)]
            x, U, s = repartir_aditivo_voraz(utils, B, ady, 1.0, caps, h=h)
            _, U_dp = repartir_dp([ConBono(u, si, h) for u, si in zip(utils, s)], B, caps)
            self.assertAlmostEqual(U, U_dp, places=9)
            self.assertAlmostEqual(U, utilidad_aditiva(utils, x, ady, 1.0, h), places=9)


class TestLineaDeComandos(unittest.TestCase):
    def test_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = subprocess.run([sys.executable, os.path.join(RAIZ, "src", "segunda_entrega.py"), CARPETA,
                                "--salida", tmp], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("uniforme 344 (plan [5, 5, 5]), concentrado 326 (plan [7, 5, 3])", p.stdout)
            for caso in ("g2_variante_1", "g2_variante_2", "g2_variante_3"):
                self.assertTrue(os.path.exists(os.path.join(tmp, caso, "traza.md")))


if __name__ == "__main__":
    unittest.main()
