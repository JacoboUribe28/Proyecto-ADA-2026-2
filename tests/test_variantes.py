"""Pruebas de las tres variantes de la segunda entrega y de sus casos de control (solo biblioteca estándar).

Ejecutar desde la carpeta del proyecto:
    python -m unittest discover -s tests -v
"""

import copy
import itertools
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from red.costos import (  # noqa: E402
    GARANTIA_ENUMERACION,
    GARANTIA_VORAZ_MODIFICADO,
    candidatos_factibles,
    evaluaciones_enumeracion,
    seleccion_costos_enumeracion,
    seleccion_costos_exacta,
    seleccion_costos_voraz,
    voraz_ignorando_costos,
    voraz_por_razon,
)
from red.io_casos import cargar_caso, parsear_caso  # noqa: E402
from red.reparto import repartir_voraz  # noqa: E402
from red.reparto import repartir_dp  # noqa: E402
from red.rondas import (  # noqa: E402
    POLITICAS,
    caidos_por_ronda,
    ejecutar_politica,
    plan_gasto,
    presupuesto_total_por_defecto,
)
from red.seleccion import f_cobertura, seleccion_voraz  # noqa: E402
from red.utilidad import Log, Raiz, Saturada, Tabla  # noqa: E402
from red.variantes import resolver_costos, resolver_rondas, resolver_vecinos  # noqa: E402
from red.vecinos import (  # noqa: E402
    ConBonoLineal,
    construir_adyacencia,
    numero_repartos_hasta,
    repartir_aditivo_voraz,
    repartir_competencia_exacto,
    repartir_competencia_heuristica,
    repartir_competencia_ingenuo,
    repartir_competencia_voraz,
    utilidad_aditiva,
    utilidad_competencia,
)

CASO_PROFESORA = os.path.join(RAIZ, "casos", "entrada_G2_red_15_nodos.json")
CONTROL = os.path.join(RAIZ, "casos", "control")


def masks_aleatorias(rnd, N, U):
    return [sum(1 << e for e in rnd.sample(range(U), rnd.randint(1, U // 2 + 1))) for _ in range(N)]


def utils_aleatorias(rnd, n):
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


def optimo_costos_fuerza_bruta(masks, costos, L):
    N = len(masks)
    factibles = [
        G for r in range(N + 1) for G in itertools.combinations(range(N), r) if sum(costos[j] for j in G) <= L + 1e-9
    ]
    return max(f_cobertura(masks, G) for G in factibles), len(factibles)


# ================================================================================ variante 1: costos
class TestCostos(unittest.TestCase):
    def instancia(self, rnd):
        N, U = rnd.randint(1, 9), rnd.randint(3, 14)
        masks = masks_aleatorias(rnd, N, U)
        costos = [rnd.choice([1, 2, 3, 4, 5, 0.5, 2.5]) for _ in range(N)]
        L = rnd.choice([0.4, 1, 2, 3, 5, 7, 10, 20])
        return masks, costos, L, [rnd.uniform(1, 5) for _ in range(N)]

    def test_exacto_igual_a_fuerza_bruta_y_una_hoja_por_grupo_factible(self):
        rnd = random.Random(31)
        for _ in range(200):
            masks, costos, L, pesos = self.instancia(rnd)
            opt, factibles = optimo_costos_fuerza_bruta(masks, costos, L)
            A, f, hojas = seleccion_costos_exacta(masks, costos, L, pesos)
            self.assertEqual((f, hojas), (opt, factibles))
            self.assertLessEqual(sum(costos[j] for j in A), L + 1e-9)

    def test_garantias_del_voraz_modificado_y_de_la_enumeracion(self):
        """(1/2)(1 - 1/e) para el voraz modificado y 1 - 1/e para la enumeración (300 instancias)."""
        rnd = random.Random(32)
        for _ in range(300):
            masks, costos, L, pesos = self.instancia(rnd)
            opt, _ = optimo_costos_fuerza_bruta(masks, costos, L)
            for metodo, garantia in (
                (seleccion_costos_voraz, GARANTIA_VORAZ_MODIFICADO),
                (seleccion_costos_enumeracion, GARANTIA_ENUMERACION),
            ):
                A, f, _ = metodo(masks, costos, L, pesos)
                self.assertEqual(f, f_cobertura(masks, A))
                self.assertLessEqual(sum(costos[j] for j in A), L + 1e-9)
                self.assertEqual(len(set(A)), len(A))
                self.assertGreaterEqual(f, garantia * opt - 1e-9)

    def test_conteo_de_evaluaciones(self):
        rnd = random.Random(33)
        for _ in range(60):
            N = rnd.randint(1, 12)
            masks = masks_aleatorias(rnd, N, 20)
            costos = [rnd.randint(1, 4) for _ in range(N)]
            L = rnd.randint(0, 3 * N)
            n = len(candidatos_factibles(costos, L))
            self.assertEqual(seleccion_costos_voraz(masks, costos, L)[2]["evaluaciones"], n * (n + 1) // 2 + n)
            # con L grande todo grupo de hasta 3 cabe: peor caso de la enumeración
            info = seleccion_costos_enumeracion(masks, costos, 100 * N)[2]
            self.assertEqual(info["evaluaciones"], evaluaciones_enumeracion(N))

    def test_razones_no_crecientes(self):
        rnd = random.Random(34)
        for _ in range(100):
            masks, costos, L, pesos = self.instancia(rnd)
            traza = []
            voraz_por_razon(masks, costos, L, pesos, traza=traza)
            r = [t["razon"] for t in traza]
            self.assertTrue(all(r[j + 1] <= r[j] + 1e-12 for j in range(len(r) - 1)))

    def test_contraejemplos_sin_garantia_constante(self):
        """Los dos voraces ingenuos pueden quedar arbitrariamente lejos; el modificado no."""
        M = 50
        # (a) solo la razón: a cubre 2 con costo 1; b cubre M con costo M; L = M
        masks, costos = [0b11, ((1 << M) - 1) << 2], [1, M]
        self.assertEqual(voraz_por_razon(masks, costos, M)[1], 2)
        self.assertEqual(seleccion_costos_voraz(masks, costos, M)[1], M)
        self.assertEqual(seleccion_costos_exacta(masks, costos, M)[1], M)
        # (b) ignorar los costos: a cubre 2 con costo M; M nodos cubren 1 cada uno con costo 1
        masks = [(1 << (2 * M)) | (1 << (2 * M + 1))] + [1 << j for j in range(M)]
        costos = [M] + [1] * M
        self.assertEqual(voraz_ignorando_costos(masks, costos, M)[1], 2)
        self.assertEqual(seleccion_costos_voraz(masks, costos, M)[1], M)

    def test_se_entrega_el_voraz_modificado(self):
        """La variante entrega el mejor entre el voraz por razón y el mejor individual (no la enumeración)."""
        caso = cargar_caso(os.path.join(CONTROL, "control_costos.json"))
        res, _ = resolver_costos(caso, repeticiones=1)
        self.assertIn("voraz modificado", res["metodo_entregado"])
        self.assertEqual(res["f"], max(res["voraz_por_razon"]["f"], res["mejor_individual"]["f"]))
        self.assertEqual((res["seleccion"], res["eleccion"]), (["N2"], "mejor individual"))
        self.assertEqual(res["voraz_por_razon"]["f"], 3)  # 3/10 < (1/2)(1 - 1/e): solo, el voraz por razón no basta

    def test_costos_unitarios_con_L_igual_a_k_es_la_seleccion_base(self):
        rnd = random.Random(35)
        for _ in range(100):
            N = rnd.randint(2, 12)
            masks, k = masks_aleatorias(rnd, N, 20), rnd.randint(1, N)
            pesos = [rnd.choice([1.0, 2.0, 3.0]) for _ in range(N)]
            A_base, f_base = seleccion_voraz(masks, k, None, pesos)
            A, f, _ = seleccion_costos_voraz(masks, [1] * N, k, pesos)
            # Con la regla 1 (intercambios) el resultado nunca es peor que la selección base.
            self.assertEqual(len(A), len(A_base))
            self.assertGreaterEqual(f, f_base)


# ================================================================================ variante 3: vecinos
def grafo_aleatorio(rnd, n, prob=0.5, pesos=False):
    aristas = [
        (i, j, rnd.choice([0.5, 1.0, 2.0]) if pesos else 1.0)
        for i in range(n)
        for j in range(i + 1, n)
        if rnd.random() < prob
    ]
    return construir_adyacencia(n, aristas)


def todos_los_repartos(B, n, caps=None):
    tope = [B if caps is None else min(B, c) for c in (caps or [B] * n)]
    return [list(x) for x in itertools.product(*(range(t + 1) for t in tope)) if sum(x) <= B]


class TestVecinosAditivo(unittest.TestCase):
    def test_el_voraz_de_la_parte_1_es_optimo(self):
        """Teorema del caso aditivo: el voraz coincide con la fuerza bruta sobre la definición del modelo."""
        rnd = random.Random(41)
        for _ in range(250):
            n, B = rnd.randint(1, 4), rnd.randint(0, 6)
            u = utils_aleatorias(rnd, n)
            ady = grafo_aleatorio(rnd, n, pesos=True)
            gamma = rnd.choice([0.0, 0.3, 1.0, 2.5])
            caps = None if rnd.random() < 0.5 else [rnd.randint(0, 4) for _ in range(n)]
            x, U, s = repartir_aditivo_voraz(u, B, ady, gamma, caps)
            self.assertAlmostEqual(U, utilidad_aditiva(u, x, ady, gamma), places=9)
            mejor = max(utilidad_aditiva(u, xx, ady, gamma) for xx in todos_los_repartos(B, n, caps))
            self.assertAlmostEqual(U, mejor, places=9)
            # y coincide con la programación dinámica sobre v_i = u_i + gamma s_i x
            _, dp = repartir_dp([ConBonoLineal(ui, gamma * si) for ui, si in zip(u, s)], B, caps)
            self.assertAlmostEqual(U, dp - sum(ui.valor(0) for ui in u), places=9)

    def test_gamma_cero_o_sin_aristas_es_el_reparto_base(self):
        rnd = random.Random(42)
        for _ in range(100):
            n, B = rnd.randint(1, 6), rnd.randint(0, 20)
            u = utils_aleatorias(rnd, n)
            x_base, U_base = repartir_voraz(u, B)
            self.assertEqual(repartir_aditivo_voraz(u, B, grafo_aleatorio(rnd, n), 0.0)[0], x_base)
            x, U, _ = repartir_aditivo_voraz(u, B, construir_adyacencia(n, []), 1.0)
            self.assertEqual((x, round(U, 9)), (x_base, round(U_base, 9)))

    def test_bono_lineal(self):
        v = ConBonoLineal(Tabla([3, 1]), 2.0)
        self.assertEqual([v.marginal(x) for x in range(3)], [5.0, 3.0, 2.0])
        self.assertEqual(v.valor(2), 8.0)
        self.assertTrue(v.es_concava(10))

    def test_si_el_efecto_se_suma_al_presupuesto_el_voraz_no_es_exacto(self):
        """Por qué el caso aditivo suma a la utilidad: si se sumara al presupuesto efectivo
        (y_j = x_j + g x_i), el voraz dejaría de ser exacto (contraejemplo 3.5 contra 4)."""
        u = [lambda y: 2 * min(y, 1), lambda y: min(y, 2)]
        g, B = 0.5, 2

        def U(x):
            y = [x[0] + g * x[1], x[1] + g * x[0]]
            return u[0](y[0]) + u[1](y[1])

        x = [0, 0]
        for _ in range(B):  # voraz unidad por unidad (empate: menor índice)
            gan = [U([x[0] + (i == 0), x[1] + (i == 1)]) - U(x) for i in range(2)]
            x[gan.index(max(gan))] += 1
        self.assertEqual((x, U(x)), ([1, 1], 3.5))
        self.assertEqual(max(U(xx) for xx in todos_los_repartos(B, 2)), 4.0)


class TestVecinosCompetencia(unittest.TestCase):
    def instancia(self, rnd):
        n, B = rnd.randint(1, 5), rnd.randint(0, 7)
        u = utils_aleatorias(rnd, n)
        ady = grafo_aleatorio(rnd, n, prob=0.5, pesos=rnd.random() < 0.3)
        gamma = rnd.choice([0.0, 0.1, 0.25, 0.5, 1.0, 2.0])
        caps = None if rnd.random() < 0.6 else [rnd.randint(0, 5) for _ in range(n)]
        return u, B, ady, gamma, caps

    def test_control_de_la_guia(self):
        """Dos nodos, gamma = 1, B = 2, uA = (0, 6, 7), uB = (0, 5, 9): voraz (2, 0) con 7, óptimo
        (0, 2) con 9 y la heurística llega a 9, sin empates en ninguna decisión."""
        u = [Tabla([6, 1]), Tabla([5, 4])]
        ady = construir_adyacencia(2, [(0, 1, 1.0)])
        traza = []
        x, U, _ = repartir_competencia_voraz(u, 2, ady, 1.0, traza=traza)
        self.assertEqual((x, U), ([2, 0], 7.0))
        self.assertEqual([t["ganancia"] for t in traza], [6.0, 1.0])
        # segunda unidad: a A gana 1; a B, -6 (anula la unidad de A): la elección no depende del desempate
        self.assertEqual(utilidad_competencia(u, [1, 1], ady, 1.0)[0] - utilidad_competencia(u, [1, 0], ady, 1.0)[0],
                         -6.0)
        self.assertEqual(repartir_competencia_exacto(u, 2, ady, 1.0)[:2], ([0, 2], 9.0))
        xh, Uh, info = repartir_competencia_heuristica(u, 2, ady, 1.0)
        self.assertEqual((xh, Uh, info["eleccion"]), ([0, 2], 9.0, "conjunto independiente"))

    def test_monticulo_decide_igual_que_el_ingenuo(self):
        rnd = random.Random(43)
        for _ in range(300):
            u, B, ady, gamma, caps = self.instancia(rnd)
            x1, U1, _ = repartir_competencia_voraz(u, B, ady, gamma, caps)
            x2, U2, _ = repartir_competencia_ingenuo(u, B, ady, gamma, caps)
            self.assertEqual(x1, x2)
            self.assertAlmostEqual(U1, U2, places=9)
            self.assertAlmostEqual(U1, utilidad_competencia(u, x1, ady, gamma)[0], places=9)

    def test_exacto_igual_a_fuerza_bruta_y_numero_de_hojas(self):
        rnd = random.Random(44)
        for _ in range(150):
            u, B, ady, gamma, _ = self.instancia(rnd)
            n = len(u)
            x, U, hojas = repartir_competencia_exacto(u, B, ady, gamma)
            self.assertEqual(hojas, numero_repartos_hasta(B, n))
            mejor = max(utilidad_competencia(u, xx, ady, gamma)[0] for xx in todos_los_repartos(B, n))
            self.assertAlmostEqual(U, mejor, places=9)

    def test_heuristica_y_su_garantia(self):
        """Heurística >= voraz, >= reparto base, >= mayor potencial >= OPT / min(n, B), y <= óptimo."""
        rnd = random.Random(45)
        for _ in range(300):
            u, B, ady, gamma, caps = self.instancia(rnd)
            n = len(u)
            x, U, info = repartir_competencia_heuristica(u, B, ady, gamma, caps)
            self.assertAlmostEqual(U, utilidad_competencia(u, x, ady, gamma)[0], places=9)
            self.assertGreaterEqual(U, info["voraz"]["U"] - 1e-9)
            self.assertGreaterEqual(U, info["reparto_base"]["U"] - 1e-9)
            self.assertGreaterEqual(U, max(info["potenciales"], default=0.0) - 1e-9)
            _, opt, _ = repartir_competencia_exacto(u, B, ady, gamma, caps)
            self.assertLessEqual(U, opt + 1e-9)
            if B > 0 and n > 0:
                self.assertLessEqual(opt, min(n, B) * max(info["potenciales"]) + 1e-9)
            indep = info["conjunto_independiente"]["I"]
            self.assertTrue(all(j not in indep for i in indep for j, _ in ady[i]))  # es independiente

    def test_gamma_cero_es_el_reparto_base(self):
        rnd = random.Random(46)
        for _ in range(100):
            u, B, ady, _, caps = self.instancia(rnd)
            self.assertEqual(repartir_competencia_voraz(u, B, ady, 0.0, caps)[0], repartir_voraz(u, B, caps)[0])

    def test_con_gamma_al_menos_1_los_que_rinden_forman_un_conjunto_independiente(self):
        rnd = random.Random(47)
        for _ in range(300):
            n = rnd.randint(2, 7)
            ady = grafo_aleatorio(rnd, n, prob=0.6)
            x = [rnd.randint(0, 4) for _ in range(n)]
            _, y = utilidad_competencia([Tabla([1.0])] * n, x, ady, rnd.choice([1.0, 1.5, 3.0]))
            P = [i for i in range(n) if y[i] > 0]
            self.assertTrue(all(j not in P for i in P for j, _ in ady[i]))

    def test_reduccion_desde_conjunto_independiente(self):
        """Con gamma = 1, B = N y u_i(x) = min(x, 1), el óptimo es el tamaño del mayor conjunto independiente."""
        rnd = random.Random(48)
        for _ in range(60):
            n = rnd.randint(1, 6)
            ady = grafo_aleatorio(rnd, n, prob=rnd.choice([0.2, 0.5, 0.8]))
            alfa = max(
                len(S)
                for r in range(n + 1)
                for S in itertools.combinations(range(n), r)
                if all(j not in S for i in S for j, _ in ady[i])
            )
            _, opt, _ = repartir_competencia_exacto([Tabla([1.0])] * n, n, ady, 1.0)
            self.assertAlmostEqual(opt, alfa, places=9)


# ================================================================================ variante 2: rondas
class TestRondas(unittest.TestCase):
    def test_plan_de_gasto(self):
        self.assertEqual(plan_gasto(150, 5, "uniforme"), [30] * 5)
        self.assertEqual(plan_gasto(150, 5, "concentrado"), [50, 40, 30, 20, 10])
        self.assertEqual(plan_gasto(20, 4, "uniforme"), [5, 5, 5, 5])
        self.assertEqual(plan_gasto(20, 4, "concentrado"), [8, 6, 4, 2])
        self.assertEqual(plan_gasto(14, 4, "uniforme"), [3, 3, 3, 5])  # la última recibe el sobrante
        self.assertEqual(plan_gasto(14, 4, "concentrado"), [5, 4, 2, 3])
        rnd = random.Random(51)
        for _ in range(200):
            B, T = rnd.randint(0, 500), rnd.randint(1, 12)
            S = T * (T + 1) // 2
            for pol in POLITICAS:
                p = plan_gasto(B, T, pol)
                self.assertEqual((len(p), sum(p)), (T, B))
                self.assertTrue(all(v >= 0 for v in p))
            self.assertTrue(all(v == B // T for v in plan_gasto(B, T, "uniforme")[:-1]))
            c = plan_gasto(B, T, "concentrado")
            self.assertTrue(all(c[t - 1] == B * (T - t + 1) // S for t in range(1, T)))
        with self.assertRaises(ValueError):
            plan_gasto(10, 3, "otra")

    def test_fallas_reproducibles_y_con_frecuencia_q(self):
        self.assertEqual(caidos_por_ronda(30, 6, 0.3, 7), caidos_por_ronda(30, 6, 0.3, 7))
        bajo, alto = caidos_por_ronda(50, 5, 0.1, 9), caidos_por_ronda(50, 5, 0.4, 9)
        self.assertTrue(all(a <= b for a, b in zip(bajo, alto)))  # misma semilla: q mayor, más caídos
        caidos = caidos_por_ronda(20000, 2, 0.25, 3)
        for c in caidos:
            self.assertAlmostEqual(len(c) / 20000, 0.25, delta=0.02)
        self.assertEqual(caidos_por_ronda(5, 3, 0.0, 1), [set(), set(), set()])
        self.assertEqual(caidos_por_ronda(4, 2, 1.0, 1), [{0, 1, 2, 3}] * 2)
        self.assertEqual(caidos_por_ronda(4, 3, 0.5, 1, {2: {1}}), [set(), {1}, set()])

    def test_invariantes_en_instancias_aleatorias(self):
        rnd = random.Random(52)
        for _ in range(120):
            N, T = rnd.randint(1, 7), rnd.randint(1, 5)
            k = rnd.randint(1, N)
            masks = masks_aleatorias(rnd, N, 10)
            u = utils_aleatorias(rnd, N)
            pesos = [x.marginal(0) for x in u]
            B = rnd.randint(0, 40)
            eps = [rnd.randint(0, 12) for _ in range(N)]
            caidos = caidos_por_ronda(N, T, rnd.choice([0.0, 0.2, 0.5]), rnd.randint(0, 99))
            for pol in POLITICAS:
                sal = ejecutar_politica(masks, u, pesos, k, B, eps, caidos, pol)
                self.assertEqual(sal["plan"], plan_gasto(B, T, pol))
                gastado = [0] * N
                c = 0
                for rd, cai in zip(sal["rondas"], caidos):
                    self.assertEqual(rd["arrastre_entra"], c)
                    self.assertEqual(rd["disponible"], rd["plan"] + c)
                    self.assertTrue(0 <= rd["gastado"] <= rd["disponible"])
                    self.assertEqual(rd["arrastre_sale"], rd["disponible"] - rd["gastado"])
                    self.assertFalse(set(rd["seleccion"]) & cai)
                    self.assertEqual(rd["k_t"], min(k, len(rd["elegibles"])))
                    for i, xi in rd["reparto"].items():
                        self.assertLessEqual(xi, rd["tope_ronda"][i])
                        gastado[i] += xi
                    A = rd["seleccion"]
                    if A and rd["disponible"] <= 40:
                        _, tot = repartir_dp([u[i] for i in A], rd["disponible"], [rd["tope_ronda"][i] for i in A])
                        self.assertAlmostEqual(rd["utilidad"], tot - sum(u[i].valor(0) for i in A), places=7)
                    c = rd["arrastre_sale"]
                self.assertEqual(sal["sin_gastar_final"], c)
                self.assertEqual(sal["gastado_total"] + sal["sin_gastar_final"], B)
                self.assertTrue(all(gastado[i] <= eps[i] for i in range(N)))
                self.assertEqual(sal["restante"], [eps[i] - gastado[i] for i in range(N)])

    def test_una_ronda_sin_fallas_es_la_solucion_base(self):
        rnd = random.Random(53)
        for _ in range(30):
            N = rnd.randint(1, 8)
            k, B = rnd.randint(1, N), rnd.randint(0, 30)
            masks, u = masks_aleatorias(rnd, N, 12), utils_aleatorias(rnd, N)
            pesos = [x.marginal(0) for x in u]
            A, f = seleccion_voraz(masks, k, None, pesos)
            xs, U = repartir_voraz([u[i] for i in A], B)
            for pol in POLITICAS:
                rd = ejecutar_politica(masks, u, pesos, k, B, [10**6] * N, [set()], pol)["rondas"][0]
                self.assertEqual((rd["seleccion"], rd["f"]), (A, f))
                self.assertAlmostEqual(rd["utilidad"], U, places=9)

    def test_sin_fallas_el_uniforme_es_el_mejor_plan(self):
        """Proposición: sin fallas, con topes que no limitan y B mod T <= 1, ningún plan supera al
        uniforme (V es cóncava); en particular, el concentrado tampoco."""
        rnd = random.Random(54)
        for _ in range(40):
            N, T = rnd.randint(1, 5), rnd.randint(1, 4)
            k = rnd.randint(1, N)
            masks, u = masks_aleatorias(rnd, N, 8), [Log(rnd.uniform(1, 9)) for _ in range(N)]
            pesos = [x.marginal(0) for x in u]
            B = T * rnd.randint(0, 6) + rnd.randint(0, 1)
            caidos = [set()] * T
            res = {p: ejecutar_politica(masks, u, pesos, k, B, [10**6] * N, caidos, p) for p in POLITICAS}
            A = res["uniforme"]["rondas"][0]["seleccion"]

            def V(b):
                return repartir_voraz([u[i] for i in A], b)[1]

            mejor_plan = max(
                sum(V(b) for b in plan) for plan in itertools.product(range(B + 1), repeat=T) if sum(plan) == B
            )
            self.assertAlmostEqual(res["uniforme"]["utilidad_total"], mejor_plan, places=9)
            self.assertGreaterEqual(res["uniforme"]["utilidad_total"], res["concentrado"]["utilidad_total"] - 1e-9)

    def test_ninguna_politica_domina(self):
        """Contraejemplo del informe: un nodo con ganancias 4, 3, 2, 1; B = 6; T = 2. Sin fallas gana el
        uniforme (18 contra 17); si el nodo cae en la ronda 2, gana el concentrado (10 contra 9)."""
        u, masks, pesos = [Tabla([4, 3, 2, 1])], [1], [4.0]
        sin = {p: ejecutar_politica(masks, u, pesos, 1, 6, [100], [set(), set()], p) for p in POLITICAS}
        self.assertEqual((sin["uniforme"]["utilidad_total"], sin["concentrado"]["utilidad_total"]), (18.0, 17.0))
        con = {p: ejecutar_politica(masks, u, pesos, 1, 6, [100], [set(), {0}], p) for p in POLITICAS}
        self.assertEqual((con["uniforme"]["utilidad_total"], con["concentrado"]["utilidad_total"]), (9.0, 10.0))
        self.assertEqual((con["uniforme"]["sin_gastar_final"], con["concentrado"]["sin_gastar_final"]), (3, 2))

    def test_presupuesto_por_defecto(self):
        self.assertEqual(presupuesto_total_por_defecto(150, 5), 15)
        self.assertEqual(presupuesto_total_por_defecto(7, 2), 2)


# ================================================================================ entrada y programa
class TestEntradaVariantes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(CASO_PROFESORA, encoding="utf-8") as fh:
            cls.base = json.load(fh)

    def test_datos_sinteticos_declarados(self):
        v = cargar_caso(CASO_PROFESORA)["variantes"]
        self.assertIn("sintéticos", v["costos"]["origen_costos"])
        self.assertIn("simuladas", v["rondas"]["origen_fallas"])
        self.assertIn("sintético", v["vecinos"]["origen_grafo"])
        r = v["rondas"]
        self.assertEqual((r["T"], r["q"], r["B_total"], r["eps"][0], r["semilla"]), (5, 0.2, 150, 15, 36923))
        self.assertEqual(v["vecinos"]["gamma"], 0.1)

    def test_datos_leidos_del_archivo(self):
        d = copy.deepcopy(self.base)
        for j, n in enumerate(d["nodos"]):
            n["costo_participacion"] = 1 + j % 3
            n["presupuesto_ruido_total"] = 20
        d["nodos"][0]["vecinos"] = ["N02", {"id": "N03", "peso": 0.5}]
        d["parametros"].update(
            presupuesto_participacion_L=6,
            numero_rondas_T=3,
            probabilidad_falla_q=0.1,
            presupuesto_total_rondas_B=40,
            semilla_fallas=7,
            efecto_vecinos_gamma=0.2,
        )
        d["fallas_por_ronda"] = {"2": ["N05"], "3": ["N05", "N06"]}
        d["aristas"] = [["N10", "N11"]]
        v = parsear_caso(d, "archivo")["variantes"]
        self.assertEqual((v["costos"]["c"][:3], v["costos"]["L"]), ([1, 2, 3], 6))
        r = v["rondas"]
        self.assertEqual((r["T"], r["q"], r["B_total"], r["semilla"], r["eps"][0]), (3, 0.1, 40, 7, 20))
        self.assertEqual(r["calendario"], {2: {4}, 3: {4, 5}})
        self.assertEqual(v["vecinos"]["aristas"], [(0, 1, 1.0), (0, 2, 0.5), (9, 10, 1.0)])
        self.assertEqual(v["vecinos"]["gamma"], 0.2)

    def test_claves_de_los_casos_de_control(self):
        d = copy.deepcopy(self.base)
        d["variantes"] = ["costos", "vecinos"]
        d["control_esperado"] = {"costos": {"f": 20}}
        c = parsear_caso(d, "x")
        self.assertEqual((c["piezas"], c["control"]), (["costos", "vecinos"], {"costos": {"f": 20}}))
        self.assertIsNone(cargar_caso(CASO_PROFESORA)["piezas"])

    def test_datos_invalidos(self):
        def rechaza(cambio, fragmento):
            d = copy.deepcopy(self.base)
            cambio(d)
            with self.assertRaises(ValueError) as cm:
                parsear_caso(d, "x")
            self.assertIn(fragmento, str(cm.exception))

        rechaza(lambda d: [n.__setitem__("costo", 0) for n in d["nodos"]], "costo de participación")
        rechaza(lambda d: d["nodos"][0].__setitem__("costo", 2), "faltan costos")
        rechaza(lambda d: d["parametros"].__setitem__("probabilidad_falla_q", 1.5), "probabilidad de falla")
        rechaza(lambda d: d["parametros"].__setitem__("presupuesto_total_rondas_B", -1), "entero >= 0")
        rechaza(lambda d: d.__setitem__("fallas_por_ronda", {"9": ["N01"]}), "debe ser un entero entre 1 y")
        rechaza(lambda d: d.__setitem__("aristas", [["N01", "N99"]]), "id inexistente")
        rechaza(lambda d: d.__setitem__("aristas", [["N01", "N01"]]), "sí mismo")
        rechaza(lambda d: d["parametros"].__setitem__("efecto_vecinos_gamma", -1), ">= 0")
        rechaza(lambda d: d.__setitem__("variantes", ["otra"]), "'variantes'")
        rechaza(lambda d: d.__setitem__("control_esperado", [1]), "'control_esperado'")


class TestVariantesCasoProfesora(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.caso = cargar_caso(CASO_PROFESORA)
        cls.rc, _ = resolver_costos(cls.caso, repeticiones=1)
        cls.rr, _ = resolver_rondas(cls.caso, repeticiones=1)
        cls.rv, _ = resolver_vecinos(cls.caso, repeticiones=1)

    def test_las_tres_variantes_cumplen_todo(self):
        for res in (self.rc, self.rr, self.rv):
            malos = [n for n, v in res["verificacion"].items() if not v["cumple"]]
            self.assertEqual(malos, [], res["variante"])

    def test_resultados_publicados(self):
        """Los números del informe y del README (sección de resultados de las variantes)."""
        rc, rr, rv = self.rc, self.rr, self.rv
        self.assertEqual((rc["f"], rc["seleccion_optima"]["f_opt"], rc["costo_seleccion"], rc["L"]), (20, 20, 16, 16))
        self.assertEqual(rc["seleccion"], ["N04", "N09", "N11", "N03", "N14", "N15", "N07"])
        self.assertEqual((rc["eleccion"], rc["evaluaciones"]), ("voraz por razón", 135))
        self.assertAlmostEqual(rc["utilidad_total"], 112.1765, places=4)
        self.assertEqual(rr["B_total"], 150)
        self.assertEqual(rr["politicas"]["concentrado"]["plan"], [50, 40, 30, 20, 10])
        self.assertAlmostEqual(rr["comparacion"]["mismas_fallas"]["utilidad_uniforme"], 486.3461, places=4)
        self.assertAlmostEqual(rr["comparacion"]["mismas_fallas"]["utilidad_concentrado"], 471.7843, places=4)
        self.assertEqual(len(rr["comparacion"]["montecarlo"]), 6)
        self.assertAlmostEqual(rv["aditivo"]["voraz"]["utilidad"], 104.3133, places=4)
        self.assertAlmostEqual(rv["aditivo"]["optimo"]["utilidad"], rv["aditivo"]["voraz"]["utilidad"], places=7)
        co = rv["competencia"]
        self.assertAlmostEqual(co["voraz"]["utilidad"], 89.4772, places=4)
        self.assertAlmostEqual(co["heuristica"]["utilidad"], 92.0395, places=4)
        self.assertEqual(co["heuristica"]["eleccion"], "reparto base")
        self.assertAlmostEqual(co["optimo"]["utilidad"], co["heuristica"]["utilidad"], places=7)


class TestCasosDeControl(unittest.TestCase):
    """Cada caso de control de casos/control/ reproduce sus números esperados."""

    def correr(self, archivo, resolver):
        caso = cargar_caso(os.path.join(CONTROL, archivo))
        res, _ = resolver(caso, repeticiones=1)
        controles = {n: v for n, v in res["verificacion"].items() if n.startswith("control: ")}
        self.assertTrue(controles, archivo)
        malos = [n for n, v in res["verificacion"].items() if not v["cumple"]]
        self.assertEqual(malos, [], archivo)
        return res

    def test_costos(self):
        res = self.correr("control_costos.json", resolver_costos)
        self.assertEqual((res["seleccion"], res["f"]), (["N2"], 10))

    def test_rondas(self):
        res = self.correr("control_rondas.json", resolver_rondas)
        c = res["comparacion"]["mismas_fallas"]
        self.assertEqual((c["utilidad_uniforme"], c["utilidad_concentrado"]), (80.0, 77.0))
        mc = {f["q"]: f for f in res["comparacion"]["montecarlo"]}
        self.assertGreater(mc[0.0]["uniforme"]["utilidad_media"], mc[0.0]["concentrado"]["utilidad_media"])
        self.assertGreater(mc[0.4]["concentrado"]["utilidad_media"], mc[0.4]["uniforme"]["utilidad_media"])

    def test_vecinos_guia(self):
        res = self.correr("control_vecinos.json", resolver_vecinos)
        co = res["competencia"]
        self.assertEqual((co["voraz"]["reparto"], co["voraz"]["utilidad"]), ({"A": 2, "B": 0}, 7.0))
        self.assertEqual((co["optimo"]["reparto"], co["optimo"]["utilidad"]), ({"A": 0, "B": 2}, 9.0))
        self.assertEqual(co["heuristica"]["utilidad"], 9.0)

    def test_vecinos_aditivo(self):
        res = self.correr("control_vecinos_aditivo.json", resolver_vecinos)
        self.assertEqual(res["aditivo"]["voraz"]["reparto"], {"C": 1, "H1": 2, "H2": 1, "H3": 1})
        self.assertLess(res["aditivo"]["reparto_base_en_el_modelo"], res["aditivo"]["voraz"]["utilidad"])

    def test_un_control_que_no_coincide_se_reporta(self):
        caso = cargar_caso(os.path.join(CONTROL, "control_vecinos.json"))
        caso["control"] = {"vecinos": {"competencia": {"voraz": {"utilidad": 8}}}}
        res, _ = resolver_vecinos(caso, repeticiones=1)
        self.assertFalse(res["restricciones_ok"])
        self.assertFalse(res["verificacion"]["control: competencia.voraz.utilidad"]["cumple"])


class TestLineaDeComandosVariantes(unittest.TestCase):
    def correr(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(RAIZ, "src", "ejecutar_casos.py"), *args],
            capture_output=True,
            text=True,
            cwd=RAIZ,
        )

    def test_carpetas_de_variantes(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self.correr("--salida", tmp, "--repeticiones", "1")
            self.assertEqual(r.returncode, 0, r.stderr)
            caso = os.path.join(tmp, "entrada_G2_red_15_nodos")
            esperados = {
                "variante_costos": ("salida.json", "traza.json", "traza.md", "traza_seleccion.csv",
                                    "traza_reparto.csv"),
                "variante_rondas": ("salida.json", "traza.json", "traza.md", "rondas.csv", "traza_reparto.csv",
                                    "montecarlo.csv"),
                "variante_vecinos": ("salida.json", "traza.json", "traza.md", "traza_aditivo.csv",
                                     "traza_competencia.csv", "aristas.csv"),
            }
            for sub, archivos in esperados.items():
                for a in archivos:
                    self.assertTrue(os.path.exists(os.path.join(caso, sub, a)), f"{sub}/{a}")
            with open(os.path.join(tmp, "resumen.md"), encoding="utf-8") as fh:
                self.assertIn("## Variantes", fh.read())

    def test_casos_de_control(self):
        """python src/ejecutar_casos.py --casos casos/control: cada caso corre la base y solo sus piezas."""
        with tempfile.TemporaryDirectory() as tmp:
            r = self.correr("--casos", CONTROL, "--salida", tmp, "--repeticiones", "1")
            self.assertEqual(r.returncode, 0, r.stderr)
            piezas = {
                "control_costos": {"variante_costos"},
                "control_rondas": {"variante_rondas"},
                "control_vecinos": {"variante_vecinos"},
                "control_vecinos_aditivo": {"variante_vecinos"},
            }
            for caso, subs in piezas.items():
                carpeta = os.path.join(tmp, caso)
                self.assertTrue(os.path.exists(os.path.join(carpeta, "salida.json")))  # la base sigue corriendo
                hay = {d for d in os.listdir(carpeta) if os.path.isdir(os.path.join(carpeta, d))}
                self.assertEqual(hay, subs, caso)

    def test_solo_la_base(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self.correr("--salida", tmp, "--repeticiones", "1", "--variantes", "ninguna")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertFalse(os.path.exists(os.path.join(tmp, "entrada_G2_red_15_nodos", "variante_costos")))


if __name__ == "__main__":
    unittest.main()
