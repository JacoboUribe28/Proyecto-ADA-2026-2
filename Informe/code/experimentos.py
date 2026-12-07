#!/usr/bin/env python3
"""Validación experimental: mide tiempos para tamaños crecientes y los contrasta con T(n) teórico.

    python Informe/code/experimentos.py                      # todos los grupos (unos 3 a 5 minutos)
    python Informe/code/experimentos.py --grupos base exactos # solo algunos grupos

Grupos: base (voraces de la solución base), exactos (selección exacta y DP del reparto), costos, rondas y
vecinos (las tres variantes de la segunda entrega: voraz modificado con costos; rondas con fallas; caso
aditivo, voraz y heurística de la competencia y exacto de referencia). Por cada experimento: instancias
sintéticas con semilla fija de 6 o 7 tamaños crecientes; cada punto es la mediana de 5 o 7 mediciones con
time.perf_counter, tomadas en vueltas que intercalan los tamaños (``medir_intercalado``), tras una
ejecución de calentamiento por tamaño que no se mide y con el recolector de basura apagado. Luego se
ajusta t ~ c * T(n) por mínimos cuadrados (R^2) y se estima el crecimiento empírico entre los dos últimos
tamaños: la pendiente log-log (exponente) o, en los exponenciales, el factor por unidad de n.

Genera Informe/img/*.png, Informe/code/experimentos.csv (puntos) y experimentos_ajuste.csv (ajustes).
"""

import argparse
import csv
import gc
import math
import os
import random
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CODE = os.path.dirname(os.path.abspath(__file__))  # Informe/code
INFORME = os.path.dirname(CODE)  # Informe
sys.path.insert(0, os.path.join(os.path.dirname(INFORME), "src"))  # código del proyecto
from red.costos import evaluaciones_enumeracion  # noqa: E402
from red.costos import seleccion_costos_enumeracion, seleccion_costos_exacta, seleccion_costos_voraz  # noqa: E402
from red.reparto import repartir_dp, repartir_voraz  # noqa: E402
from red.rondas import caidos_por_ronda, ejecutar_politica  # noqa: E402
from red.seleccion import seleccion_exacta, seleccion_voraz  # noqa: E402
from red.utilidad import Log, Raiz, Saturada  # noqa: E402
from red.vecinos import (  # noqa: E402
    construir_adyacencia,
    repartir_aditivo_voraz,
    repartir_competencia_exacto,
    repartir_competencia_heuristica,
    repartir_competencia_voraz,
)

os.makedirs(os.path.join(INFORME, "img"), exist_ok=True)
REP = 7


def utils(N, rnd):
    f = [
        lambda: Log(rnd.uniform(1, 9)),
        lambda: Raiz(rnd.uniform(1, 9)),
        lambda: Saturada(rnd.uniform(5, 30), rnd.uniform(0.01, 0.2)),
    ]
    return [rnd.choice(f)() for _ in range(N)]


def masks(N, U, rnd, tam=None):
    return [sum(1 << e for e in rnd.sample(range(U), tam or max(1, U // 10))) for _ in range(N)]


def grafo(n, d, rnd):
    """Grafo aleatorio con grado medio d (cada par con probabilidad d / (n - 1))."""
    q = d / (n - 1)
    aristas = [(i, j, 1.0) for i in range(n) for j in range(i + 1, n) if rnd.random() < q]
    return construir_adyacencia(n, aristas)


def grafo_disperso(n, d, rnd):
    """Como ``grafo`` pero en O(n d): cada nodo elige d/2 vecinos al azar (grado medio ~ d)."""
    pares = set()
    for i in range(n):
        for _ in range(max(1, d // 2)):
            j = rnd.randrange(n)
            if j != i:
                pares.add((min(i, j), max(i, j)))
    return construir_adyacencia(n, [(i, j, 1.0) for i, j in sorted(pares)])


def ajustar(xs, ts, teo):
    """Mínimos cuadrados de t ~ c * teo(x). Devuelve c y R^2 de ese ajuste."""
    th = [teo(x) for x in xs]
    c = sum(t * h for t, h in zip(ts, th)) / sum(h * h for h in th)
    pred = [c * h for h in th]
    media = sum(ts) / len(ts)
    ss_res = sum((t - p) ** 2 for t, p in zip(ts, pred))
    ss_tot = sum((t - media) ** 2 for t in ts)
    return c, 1 - ss_res / ss_tot


def pendiente(xs, ts, exponencial=False):
    """Exponente empírico entre los dos últimos tamaños: log(t2/t1) / log(x2/x1). En un
    experimento exponencial, factor de crecimiento por unidad de x: (t2/t1)^(1/(x2 - x1))."""
    (x1, t1), (x2, t2) = (xs[-2], ts[-2]), (xs[-1], ts[-1])
    if exponencial:
        return (t2 / t1) ** (1 / (x2 - x1))
    return math.log(t2 / t1) / math.log(x2 / x1)


def medir_intercalado(xs, fabricar, rep):
    """Mediana de ``rep`` mediciones por tamaño, intercalando los tamaños en cada vuelta.

    Primero se ejecuta una vez cada tamaño sin medir (calentamiento). Después, en cada una de las
    ``rep`` vueltas se mide una vez cada tamaño. Así, si la máquina se pone lenta durante unos
    segundos (otros procesos, frecuencia del procesador), el retraso cae en una sola vuelta de varios
    tamaños y no en todas las mediciones de uno solo: la mediana lo descarta. El recolector de
    basura se apaga mientras se mide (como hace timeit).
    """
    fns = [fabricar(x) for x in xs]
    for fn in fns:
        fn()  # calentamiento (no se mide)
    medidas = [[] for _ in xs]
    gc_activo = gc.isenabled()
    gc.disable()
    try:
        for _ in range(rep):
            for i, fn in enumerate(fns):
                t0 = time.perf_counter()
                fn()
                medidas[i].append(time.perf_counter() - t0)
    finally:
        if gc_activo:
            gc.enable()
    return [sorted(m)[len(m) // 2] for m in medidas]


def experimento(nombre, xlabel, titulo, xs, fabricar, teo, teo_label, archivo, filas, resumen, logy=False,
                exponencial=False, esperado="", discreto=False, rep=REP):
    ts = medir_intercalado(xs, fabricar, rep)
    c, r2 = ajustar(xs, ts, teo)
    m = pendiente(xs, ts, exponencial)
    for x, t in zip(xs, ts):
        filas.append([nombre, x, t, c * teo(x), t / teo(x)])
    resumen.append([nombre, teo_label, c, r2, m, "factor por unidad" if exponencial else "pendiente log-log",
                    esperado, xs[0], xs[-1], ts[-1] / ts[0]])
    etiqueta = "factor" if exponencial else "pendiente"
    print(f"{nombre:26s} c={c:.3e}  R²={r2:.5f}  {etiqueta}={m:.3f}  t[-1]/t[0]={ts[-1] / ts[0]:.1f}", flush=True)
    plt.figure(figsize=(6, 4))
    plt.plot(xs, ts, "o", label="medido (mediana)")
    xx = [xs[0] + i * (xs[-1] - xs[0]) / 200 for i in range(201)]
    if exponencial or discreto:  # T(n) solo definida en enteros (combinatorios)
        xx = list(range(xs[0], xs[-1] + 1))
    plt.plot(xx, [c * teo(x) for x in xx], "--", label=f"c·{teo_label}  (R²={r2:.4f})")
    if logy:
        plt.yscale("log")
    plt.xlabel(xlabel)
    plt.ylabel("tiempo (s)")
    plt.title(titulo)
    plt.grid(alpha=0.3, which="both")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(INFORME, "img", archivo), dpi=150)
    plt.close()


# ===================================================================================== grupos
def grupo_base(filas, resumen):
    rnd = random.Random(2026)
    N0 = 2000
    U0 = utils(N0, rnd)
    experimento("reparto_vs_B", "B (presupuesto)", "Reparto voraz: tiempo vs B  (N=2000)",
                [20000, 40000, 80000, 160000, 320000, 640000],
                lambda B: (lambda: repartir_voraz(U0, B)),
                lambda B: N0 + B * math.log(N0), "(N + B ln N)", "reparto_vs_B.png", filas, resumen,
                esperado="1 (lineal en B)")
    Ns = [2000, 4000, 8000, 16000, 32000, 64000]
    cache = {N: utils(N, rnd) for N in Ns}
    experimento("reparto_vs_N", "N (nodos)", "Reparto voraz: tiempo vs N  (B=20N)", Ns,
                lambda N: (lambda: repartir_voraz(cache[N], 20 * N)),
                lambda N: N + 20 * N * math.log(N), "(N + 20N ln N)", "reparto_vs_N.png", filas, resumen,
                esperado="algo más de 1 (N log N)")
    U, k0 = 1000, 20
    Ns2 = [1000, 2000, 4000, 8000, 16000, 32000]
    mk = {N: masks(N, U, rnd) for N in Ns2}
    rnd_p = random.Random(7)
    pw = {N: [rnd_p.uniform(1, 9) for _ in range(N)] for N in Ns2}
    experimento("seleccion_vs_N", "N (nodos)", "Selección voraz: tiempo vs N  (k=20)", Ns2,
                lambda N: (lambda: seleccion_voraz(mk[N], k0, None, pw[N])),
                lambda N: N * k0, "(N·k)", "seleccion_vs_N.png", filas, resumen, esperado="1 (lineal en N)")
    N2 = 8000
    mk2 = masks(N2, U, rnd)
    pw2 = [rnd_p.uniform(1, 9) for _ in range(N2)]
    experimento("seleccion_vs_k", "k (cupo)", "Selección voraz: tiempo vs k  (N=8000)", [5, 10, 20, 40, 80, 160],
                lambda k: (lambda: seleccion_voraz(mk2, k, None, pw2)),
                lambda k: N2 * k - k * (k - 1) / 2, "(kN − k(k−1)/2)", "seleccion_vs_k.png", filas, resumen,
                esperado="1 (lineal en k)")


def grupo_exactos(filas, resumen):
    rnd = random.Random(2027)
    Ns = [8, 10, 12, 14, 16, 18, 20]
    mk = {N: masks(N, 64, rnd, tam=6) for N in Ns}
    experimento("seleccion_exacta_vs_N", "N (nodos), con k = N/2", "Selección exacta: tiempo vs N  (k = N/2)", Ns,
                lambda N: (lambda: seleccion_exacta(mk[N], N // 2)),
                lambda N: math.comb(N, N // 2), "C(N, N/2)", "seleccion_exacta_vs_N.png", filas, resumen,
                logy=True, exponencial=True, esperado="cerca de 2 (C(N, N/2) ~ 2^N / sqrt(N))")
    n = 4
    U4 = utils(n, rnd)
    experimento("reparto_dp_vs_B", "B (presupuesto)", "Reparto por programación dinámica: tiempo vs B  (N=4)",
                [25, 50, 100, 200, 400, 800],
                lambda B: (lambda: repartir_dp(U4, B)),
                lambda B: n * (B + 1) * (B + 2) / 2, "N(B+1)(B+2)/2", "reparto_dp_vs_B.png", filas, resumen,
                esperado="2 (cuadrático en B)", rep=5)


def grupo_costos(filas, resumen):
    rnd = random.Random(2028)
    U = 2000
    Ns = [125, 250, 500, 1000, 2000, 4000]
    datos = {N: (masks(N, U, rnd), [rnd.randint(1, 5) for _ in range(N)]) for N in Ns}
    experimento("costos_voraz_vs_N", "N (nodos)", "Voraz modificado con costos: tiempo vs N", Ns,
                lambda N: (lambda: seleccion_costos_voraz(datos[N][0], datos[N][1], 10**9)),
                lambda N: N * (N + 1) / 2 + N, "(N(N+1)/2 + N)", "costos_voraz_vs_N.png", filas, resumen,
                esperado="2 (cuadrático)", rep=5)
    Ns2 = [10, 15, 20, 25, 30, 35]
    d2 = {N: (masks(N, 200, rnd), [rnd.randint(1, 5) for _ in range(N)]) for N in Ns2}
    experimento("costos_enumeracion_vs_N", "N (nodos)", "Enumeración parcial con costos: tiempo vs N", Ns2,
                lambda N: (lambda: seleccion_costos_enumeracion(d2[N][0], d2[N][1], 10**9)),
                lambda N: evaluaciones_enumeracion(N), "E(N) ~ N⁵/12", "costos_enumeracion_vs_N.png", filas,
                resumen, esperado="5 (O(N^5))", discreto=True, rep=5)
    Ns3 = [10, 12, 14, 16, 18, 20]
    d3 = {N: (masks(N, 64, rnd, tam=6), [rnd.randint(1, 5) for _ in range(N)]) for N in Ns3}
    experimento("costos_exacto_vs_N", "N (nodos)", "Exacto con costos (todo cabe): tiempo vs N", Ns3,
                lambda N: (lambda: seleccion_costos_exacta(d3[N][0], d3[N][1], 10**9)),
                lambda N: 2**N, "2^N", "costos_exacto_vs_N.png", filas, resumen, logy=True, exponencial=True,
                esperado="2 (se duplica con cada nodo)", rep=5)


def grupo_rondas(filas, resumen):
    """T rondas con fallas (q = 0.2). Se mide la política uniforme: la concentrada hace las mismas
    operaciones salvo el reparto, que en total procesa a lo sumo B unidades en las dos."""
    rnd = random.Random(2029)
    N, k, q = 1000, 10, 0.2
    mk = masks(N, 1000, rnd)
    u = utils(N, rnd)
    pes = [x.marginal(0) for x in u]
    eps = [10**6] * N
    Ts = [10, 20, 40, 80, 160, 320]
    caidos = {T: caidos_por_ronda(N, T, q, 36923) for T in Ts}
    experimento("rondas_vs_T", "T (rondas)", "Rondas con fallas: tiempo vs T  (N=1000, k=10, B=100T)", Ts,
                lambda T: (lambda: ejecutar_politica(mk, u, pes, k, 100 * T, eps, caidos[T], "uniforme", False)),
                lambda T: T * (N * k + N) + 100 * T * math.log(k), "T(Nk + N) + B ln k, B = 100T", "rondas_vs_T.png",
                filas, resumen, esperado="1 (lineal en T)")
    T = 10
    Ns = [500, 1000, 2000, 4000, 8000, 16000]
    datos = {}
    for n in Ns:
        un = utils(n, rnd)
        datos[n] = (masks(n, 1000, rnd), un, [x.marginal(0) for x in un], caidos_por_ronda(n, T, q, 36923))
    experimento("rondas_vs_N", "N (nodos)", "Rondas con fallas: tiempo vs N  (T=10, k=10, B=1000)", Ns,
                lambda n: (lambda: ejecutar_politica(datos[n][0], datos[n][1], datos[n][2], k, 1000, [10**6] * n,
                                                     datos[n][3], "uniforme", False)),
                lambda n: T * (n * k + n) + 1000 * math.log(k), "T(Nk + N) + B ln k", "rondas_vs_N.png", filas,
                resumen, esperado="1 (lineal en N)")
    N3, k3 = 50, 5
    mk3, u3 = masks(N3, 200, rnd), utils(N3, rnd)
    pes3 = [x.marginal(0) for x in u3]
    c3 = caidos_por_ronda(N3, T, q, 36923)
    Bs = [20000, 40000, 80000, 160000, 320000, 640000]
    experimento("rondas_vs_B", "B (presupuesto total)", "Rondas con fallas: tiempo vs B  (N=50, k=5, T=10)", Bs,
                lambda B: (lambda: ejecutar_politica(mk3, u3, pes3, k3, B, [10**7] * N3, c3, "concentrado", False)),
                lambda B: T * (N3 * k3 + N3) + B * math.log(k3), "T(Nk + N) + B ln k", "rondas_vs_B.png", filas,
                resumen, esperado="1 (lineal en B)", rep=5)


def grupo_vecinos(filas, resumen):
    rnd = random.Random(2030)
    n, d = 2000, 4
    u = utils(n, rnd)
    ady = grafo(n, d, rnd)
    m = sum(len(lista) for lista in ady) // 2
    Bs = [20000, 40000, 80000, 160000, 320000, 640000]
    experimento("aditivo_vs_B", "B (presupuesto)", "Caso aditivo: tiempo vs B  (n=2000, grado medio 4)", Bs,
                lambda B: (lambda: repartir_aditivo_voraz(u, B, ady, 0.1)),
                lambda B: n + m + B * math.log(n), "(n + m + B ln n)", "aditivo_vs_B.png", filas, resumen,
                esperado="1 (lineal en B)")
    ns = [1000, 2000, 4000, 8000, 16000, 32000]
    datos_a = {nn: (utils(nn, rnd), grafo_disperso(nn, d, rnd)) for nn in ns}
    experimento("aditivo_vs_n", "n (nodos)", "Caso aditivo: tiempo vs n  (B=10n, grado medio 4)", ns,
                lambda nn: (lambda: repartir_aditivo_voraz(datos_a[nn][0], 10 * nn, datos_a[nn][1], 0.1)),
                lambda nn: nn + d * nn / 2 + 10 * nn * math.log(nn), "(n + m + B ln n), B = 10n, m ~ dn/2",
                "aditivo_vs_n.png", filas, resumen, esperado="algo más de 1 (n log n)")
    Bs2 = [1000, 2000, 4000, 8000, 16000, 32000]
    experimento("competencia_vs_B", "B (presupuesto)", "Competencia, voraz: tiempo vs B  (n=2000, grado medio 4)",
                Bs2, lambda B: (lambda: repartir_competencia_voraz(u, B, ady, 0.1)),
                lambda B: B * math.log(n + B * d * d), "B ln(n + Bd²)", "competencia_vs_B.png", filas,
                resumen, esperado="1 (casi lineal en B)", rep=5)
    ns2 = [500, 1000, 2000, 4000, 8000, 16000]
    datos = {mm: (utils(mm, rnd), grafo_disperso(mm, d, rnd)) for mm in ns2}
    experimento("competencia_vs_n", "n (nodos)", "Competencia, voraz: tiempo vs n  (B=2n, grado medio 4)", ns2,
                lambda mm: (lambda: repartir_competencia_voraz(datos[mm][0], 2 * mm, datos[mm][1], 0.1)),
                lambda mm: 2 * mm * math.log(mm + 2 * mm * d * d), "B ln(n + Bd²), B = 2n",
                "competencia_vs_n.png", filas, resumen, esperado="algo más de 1 (n log n)", rep=5)
    n2, B2 = 4000, 2000
    u2 = utils(n2, rnd)
    ds = [2, 4, 6, 8, 10, 12]
    grafos = {dd: grafo_disperso(n2, dd, rnd) for dd in ds}
    experimento("competencia_vs_d", "d (grado medio)", "Competencia, voraz: tiempo vs grado  (n=4000, B=2000)", ds,
                lambda dd: (lambda: repartir_competencia_voraz(u2, B2, grafos[dd], 0.1)),
                lambda dd: n2 * dd + B2 * (1 + dd + dd * dd) * (1 + dd), "(nd + B(1+d+d²)(1+d))",
                "competencia_vs_d.png", filas, resumen, esperado="hasta 3 (d^3 por unidad)", rep=5)
    experimento("heuristica_vs_n", "n (nodos)", "Competencia, heurística: tiempo vs n  (B=2n, grado medio 4)", ns2,
                lambda mm: (lambda: repartir_competencia_heuristica(datos[mm][0], 2 * mm, datos[mm][1], 0.1)),
                lambda mm: 2 * mm * math.log(mm + 2 * mm * d * d), "B ln(n + Bd²), B = 2n",
                "heuristica_vs_n.png", filas, resumen, esperado="algo más de 1 (n log n)", rep=5)
    n3 = 4
    u3 = utils(n3, rnd)
    ady3 = construir_adyacencia(n3, [(0, 1, 1.0), (1, 2, 1.0), (2, 3, 1.0), (0, 3, 1.0)])
    Bs3 = [10, 20, 30, 40, 50, 60]
    experimento("competencia_exacto_vs_B", "B (presupuesto)", "Competencia, exacto: tiempo vs B  (n=4, ciclo)", Bs3,
                lambda B: (lambda: repartir_competencia_exacto(u3, B, ady3, 0.1)),
                lambda B: math.comb(B + n3, n3), "C(B+4, 4)", "competencia_exacto_vs_B.png", filas, resumen,
                esperado="4 (C(B+4,4) ~ B⁴/24)", discreto=True, rep=5)


GRUPOS = {"base": grupo_base, "exactos": grupo_exactos, "costos": grupo_costos, "rondas": grupo_rondas,
          "vecinos": grupo_vecinos}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grupos", nargs="+", choices=list(GRUPOS), default=list(GRUPOS))
    a = ap.parse_args()
    ruta_p, ruta_a = os.path.join(CODE, "experimentos.csv"), os.path.join(CODE, "experimentos_ajuste.csv")
    previas_p, previas_a = [], []
    nombres_nuevos = set()
    filas, resumen = [], []
    # Calentamiento global (no se mide): evita que el primer experimento salga inflado porque el
    # procesador todavía no subió su frecuencia o las cachés están frías.
    rnd = random.Random(1)
    u = utils(2000, rnd)
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < 1.0:
        repartir_voraz(u, 20000)
    for g in a.grupos:
        GRUPOS[g](filas, resumen)
    nombres_nuevos = {f[0] for f in filas}
    # Si se corren solo algunos grupos, se conservan las filas de los demás en los CSV.
    if set(a.grupos) != set(GRUPOS) and os.path.exists(ruta_p) and os.path.exists(ruta_a):
        with open(ruta_p, encoding="utf-8") as fh:
            previas_p = [r for r in list(csv.reader(fh))[1:] if r and r[0] not in nombres_nuevos]
        with open(ruta_a, encoding="utf-8") as fh:
            previas_a = [r for r in list(csv.reader(fh))[1:] if r and r[0] not in nombres_nuevos]
    with open(ruta_p, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["experimento", "x", "t_medido_s", "t_teorico_ajustado_s", "t_medido/T_teorico"])
        w.writerows(previas_p + filas)
    with open(ruta_a, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["experimento", "T_teorico", "constante_c", "R2", "crecimiento_empirico", "tipo",
                    "esperado", "x_min", "x_max", "t_max/t_min"])
        w.writerows(previas_a + resumen)


if __name__ == "__main__":
    main()
