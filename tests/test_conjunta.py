"""Pruebas del modelo de comparación con coeficientes (src/red/conjunta.py).

F(A) = mejor utilidad del reparto de B entre los nodos de A. Ejecutar desde la carpeta del proyecto:
    python -m unittest discover -s tests -v
"""

import itertools
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from red.conjunta import (  # noqa: E402
    resolver_coeficientes,
    seleccion_exacta_reparto,
    seleccion_fuerza_bruta_reparto,
    seleccion_voraz_reparto,
    utilidad_de_grupo,
)
from red.io_casos import cargar_caso  # noqa: E402
from red.utilidad import Log, Raiz, Saturada, Tabla  # noqa: E402

CASO_PROFESORA = os.path.join(RAIZ, "casos", "entrada_G2_red_15_nodos.json")
COTA = 1 - 1 / math.e


def utilidades_al_azar(rnd, n):
    out = []
    for _ in range(n):
        t = rnd.choice(["log", "raiz", "sat", "tabla"])
        if t == "log":
            out.append(Log(rnd.uniform(1, 9)))
        elif t == "raiz":
            out.append(Raiz(rnd.uniform(1, 9)))
        elif t == "sat":
            out.append(Saturada(rnd.uniform(5, 30), rnd.uniform(0.05, 0.5)))
        else:
            out.append(Tabla(sorted([rnd.uniform(0, 10) for _ in range(rnd.randint(1, 8))], reverse=True)))
    return out


class TestModeloCoeficientes(unittest.TestCase):
    def test_F_es_monotona_y_submodular(self):
        """F(A ∪ {j}) - F(A) >= F(A' ∪ {j}) - F(A') >= 0 para A ⊆ A' (fuerza bruta, con y sin topes)."""
        rnd = random.Random(1)
        for _ in range(60):
            n, B = rnd.randint(2, 5), rnd.randint(0, 10)
            U = utilidades_al_azar(rnd, n)
            caps = None if rnd.random() < 0.5 else [rnd.randint(0, 6) for _ in range(n)]
            F = {S: utilidad_de_grupo(U, S, B, caps)
                 for r in range(n + 1) for S in itertools.combinations(range(n), r)}
            self.assertEqual(F[()], 0.0)
            for S in F:
                for T in F:
                    if not set(S) <= set(T):
                        continue
                    for j in set(range(n)) - set(T):
                        a = F[tuple(sorted(S + (j,)))] - F[S]
                        b = F[tuple(sorted(T + (j,)))] - F[T]
                        self.assertGreaterEqual(b, -1e-9)
                        self.assertGreaterEqual(a, b - 1e-9)

    def test_voraz_rapido_igual_al_ingenuo_y_cumple_la_cota(self):
        """La ganancia por búsqueda binaria decide igual que recalcular F y respeta 1 - 1/e."""
        rnd = random.Random(2)
        for _ in range(150):
            n = rnd.randint(1, 7)
            k, B = rnd.randint(0, n), rnd.randint(0, 12)
            U = utilidades_al_azar(rnd, n)
            caps = None if rnd.random() < 0.5 else [rnd.randint(0, 6) for _ in range(n)]
            A_ing = []
            for _ in range(k):
                base = utilidad_de_grupo(U, A_ing, B, caps)
                A_ing.append(max((j for j in range(n) if j not in A_ing),
                                 key=lambda j: (round(utilidad_de_grupo(U, A_ing + [j], B, caps) - base, 9), -j)))
            A, F = seleccion_voraz_reparto(U, k, B, caps)
            self.assertAlmostEqual(F, utilidad_de_grupo(U, A_ing, B, caps), places=7)
            self.assertAlmostEqual(F, utilidad_de_grupo(U, A, B, caps), places=7)
            _, F_opt, _ = seleccion_fuerza_bruta_reparto(U, k, B, caps)
            if F_opt > 0:
                self.assertGreaterEqual(F / F_opt, COTA - 1e-12)

    def test_dp_exacta_igual_a_fuerza_bruta(self):
        """La programación dinámica da el óptimo y, sin topes, hace exactamente
        (kN - k(k-1)/2)(B+1)(B+2)/2 pasos (a lo sumo eso con topes)."""
        rnd = random.Random(3)
        for _ in range(150):
            n = rnd.randint(1, 7)
            k, B = rnd.randint(0, n), rnd.randint(0, 12)
            U = utilidades_al_azar(rnd, n)
            caps = None if rnd.random() < 0.5 else [rnd.randint(0, 6) for _ in range(n)]
            A, x, F, pasos = seleccion_exacta_reparto(U, k, B, caps)
            _, F_fb, grupos = seleccion_fuerza_bruta_reparto(U, k, B, caps)
            self.assertEqual(grupos, math.comb(n, k))
            self.assertAlmostEqual(F, F_fb, places=7)
            self.assertEqual(len(A), k)
            self.assertLessEqual(sum(x), B)
            exactos = (k * n - k * (k - 1) // 2) * (B + 1) * (B + 2) // 2
            if caps is None:
                self.assertEqual(pasos, exactos)
            else:
                self.assertLessEqual(pasos, exactos)
            self.assertAlmostEqual(F, utilidad_de_grupo(U, A, B, caps), places=7)

    def test_misma_forma_elige_los_mayores_coeficientes(self):
        """Con u_i = w_i ln(1 + x) para todos, los k mayores coeficientes son un óptimo de F, y el
        voraz (que desempata por u_i(1) - u_i(0), como la solución base) elige justo ese grupo."""
        rnd = random.Random(4)
        for _ in range(40):
            n, B = rnd.randint(3, 9), rnd.randint(1, 20)
            k = rnd.randint(1, n)
            w = [round(rnd.uniform(1, 12), 3) for _ in range(n)]
            if len(set(w)) < n:
                continue
            U = [Log(v) for v in w]
            A, F = seleccion_voraz_reparto(U, k, B, pesos=[u.marginal(0) for u in U])
            top = sorted(range(n), key=lambda i: -w[i])[:k]
            self.assertEqual(sorted(A), sorted(top))
            _, F_opt, _ = seleccion_fuerza_bruta_reparto(U, k, B)
            self.assertAlmostEqual(utilidad_de_grupo(U, top, B), F_opt, places=7)
            self.assertAlmostEqual(F, F_opt, places=7)

    def test_caso_profesora(self):
        """Caso G2: el voraz sobre F elige N10, N04, N12, N06 y N08 (112.69), igual a la DP y a la
        fuerza bruta, y supera la utilidad del grupo de cobertura (99.58)."""
        caso = cargar_caso(CASO_PROFESORA)
        res, traza = resolver_coeficientes(caso, repeticiones=1)
        self.assertTrue(res["restricciones_ok"])
        self.assertEqual(res["seleccion"], ["N10", "N04", "N12", "N06", "N08"])
        self.assertAlmostEqual(res["F_voraz"], 112.69, places=2)
        self.assertAlmostEqual(res["optimo_dp"]["F_opt"], res["F_voraz"], places=9)
        self.assertEqual(res["optimo_dp"]["fuerza_bruta"]["grupos"], 3003)
        self.assertTrue(res["coincide_con_k_mayor_primera_unidad"])
        c = res["comparacion_cobertura"]
        self.assertEqual(c["seleccion_cobertura"], ["N04", "N15", "N14", "N13", "N06"])
        self.assertAlmostEqual(c["utilidad_cobertura"], 99.5821, places=4)
        self.assertEqual(len(traza), 5)

    def test_linea_de_comandos_escribe_el_modelo(self):
        """ejecutar_casos.py escribe modelo_coeficientes/ y la sección del resumen."""
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, os.path.join(RAIZ, "src", "ejecutar_casos.py"), "--casos",
                                CASO_PROFESORA, "--salida", tmp, "--repeticiones", "1", "--variantes", "ninguna"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            carpeta = os.path.join(tmp, "entrada_G2_red_15_nodos", "modelo_coeficientes")
            with open(os.path.join(carpeta, "salida.json"), encoding="utf-8") as fh:
                self.assertTrue(json.load(fh)["restricciones_ok"])
            self.assertTrue(os.path.exists(os.path.join(carpeta, "traza.md")))
            with open(os.path.join(tmp, "resumen.md"), encoding="utf-8") as fh:
                self.assertIn("Modelo con coeficientes", fh.read())
            r = subprocess.run([sys.executable, os.path.join(RAIZ, "src", "ejecutar_casos.py"), "--casos",
                                CASO_PROFESORA, "--salida", tmp, "--repeticiones", "1", "--variantes", "ninguna",
                                "--sin-coeficientes"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
