#!/usr/bin/env python3
"""Números de las secciones de variantes del informe que no salen de un caso: contraejemplos,
comparación con instancias aleatorias contra el óptimo exacto (costos y competencia), el caso aditivo
contra la fuerza bruta y la comparación de las políticas de gasto en el caso de la profesora con
presupuestos por nodo más justos.

    python Informe/code/analisis_variantes.py      # imprime todo (menos de un minuto)
"""

import itertools
import math
import os
import random
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RAIZ, "src"))
from red.costos import (seleccion_costos_enumeracion, seleccion_costos_exacta,  # noqa: E402
                        seleccion_costos_voraz, voraz_ignorando_costos, voraz_por_razon)
from red.io_casos import cargar_caso  # noqa: E402
from red.reparto import repartir_voraz  # noqa: E402
from red.rondas import POLITICAS, comparar_politicas, ejecutar_politica  # noqa: E402
from red.utilidad import Log, Raiz, Saturada, Tabla  # noqa: E402
from red.vecinos import (  # noqa: E402
    construir_adyacencia,
    repartir_aditivo_voraz,
    repartir_competencia_exacto,
    repartir_competencia_heuristica,
    repartir_competencia_voraz,
    utilidad_aditiva,
    utilidad_competencia,
)

CASO = os.path.join(RAIZ, "casos", "entrada_G2_red_15_nodos.json")


def utils_al(rnd, n):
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


def costos_aleatorios(n_inst=2000):
    rnd = random.Random(1)
    peor = {"razon": 1.0, "modificado": 1.0, "enumeracion": 1.0, "ignorar": 1.0}
    suboptimos = {k: 0 for k in peor}
    validas = 0
    for _ in range(n_inst):
        N, U = rnd.randint(2, 10), rnd.randint(4, 16)
        masks = [sum(1 << e for e in rnd.sample(range(U), rnd.randint(1, U))) for _ in range(N)]
        costos = [rnd.choice([1, 2, 3, 4, 5]) for _ in range(N)]
        L = rnd.randint(1, 12)
        opt = seleccion_costos_exacta(masks, costos, L)[1]
        if opt == 0:
            continue
        validas += 1
        vals = {"razon": voraz_por_razon(masks, costos, L)[1],
                "modificado": seleccion_costos_voraz(masks, costos, L)[1],
                "enumeracion": seleccion_costos_enumeracion(masks, costos, L)[1],
                "ignorar": voraz_ignorando_costos(masks, costos, L)[1]}
        for k, v in vals.items():
            peor[k] = min(peor[k], v / opt)
            suboptimos[k] += v < opt
    print(f"Costos, {validas} instancias aleatorias (N <= 10, costos 1..5):")
    for k in peor:
        pct = 100 * suboptimos[k] / validas
        print(f"  {k:12s} peor razón {peor[k]:.4f}; subóptimo en {suboptimos[k]} ({pct:.1f} %)")


def competencia_aleatorias(n_inst=1000):
    """Voraz, reparto base y heurística contra el exacto, por gamma (n <= 5, B <= 8, grafo con p = 0.5)."""
    print(f"Competencia, {n_inst} instancias aleatorias por gamma (n <= 5, B <= 8): % subóptimo y peor razón")
    print("  gamma | voraz | reparto base | heurística")
    for gamma in (0.1, 0.25, 0.5, 1.0, 2.0):
        rnd = random.Random(5)
        est = {k: [0, 1.0] for k in ("voraz", "base", "heur")}
        total = 0
        for _ in range(n_inst):
            n, B = rnd.randint(2, 5), rnd.randint(1, 8)
            u = utils_al(rnd, n)
            aristas = [(i, j, 1.0) for i in range(n) for j in range(i + 1, n) if rnd.random() < 0.5]
            ady = construir_adyacencia(n, aristas)
            _, Ue, _ = repartir_competencia_exacto(u, B, ady, gamma)
            if Ue <= 1e-12:
                continue
            total += 1
            Uv = repartir_competencia_voraz(u, B, ady, gamma)[1]
            Uh = repartir_competencia_heuristica(u, B, ady, gamma)[1]
            Ub = utilidad_competencia(u, repartir_voraz(u, B)[0], ady, gamma)[0]
            for k, val in (("voraz", Uv), ("base", Ub), ("heur", Uh)):
                est[k][0] += val < Ue - 1e-9
                est[k][1] = min(est[k][1], val / Ue)
        print(f"  {gamma:5} | " + " | ".join(f"{100 * est[k][0] / total:5.1f} % ({est[k][1]:.3f})"
                                             for k in ("voraz", "base", "heur")) + f"   [{total} instancias]")


def aditivo_aleatorias(n_inst=2000):
    """El voraz de la Parte 1 contra la fuerza bruta sobre la definición del modelo aditivo."""
    rnd = random.Random(6)
    distintos = 0
    for _ in range(n_inst):
        n, B = rnd.randint(1, 4), rnd.randint(0, 6)
        u = utils_al(rnd, n)
        ady = construir_adyacencia(n, [(i, j, rnd.choice([0.5, 1.0, 2.0])) for i in range(n) for j in range(i + 1, n)
                                       if rnd.random() < 0.5])
        gamma = rnd.choice([0.1, 0.5, 1.0, 3.0])
        _, U, _ = repartir_aditivo_voraz(u, B, ady, gamma)
        mejor = max(utilidad_aditiva(u, list(x), ady, gamma)
                    for x in itertools.product(range(B + 1), repeat=n) if sum(x) <= B)
        distintos += abs(U - mejor) > 1e-9
    print(f"Aditivo: {n_inst} instancias aleatorias (n <= 4, B <= 6, pesos y gamma variados); "
          f"el voraz difiere del óptimo en {distintos}")


def contraejemplos():
    M = 10
    masks, costos = [0b11, ((1 << M) - 1) << 2], [1, M]
    f_r = voraz_por_razon(masks, costos, M)[1]
    f_m = seleccion_costos_voraz(masks, costos, M)[1]
    f_o = seleccion_costos_exacta(masks, costos, M)[1]
    print(f"Costos (a) con M = {M}: voraz por razón f = {f_r}, voraz modificado f = {f_m}, óptimo {f_o}")
    masks = [(1 << (2 * M)) | (1 << (2 * M + 1))] + [1 << j for j in range(M)]
    costos = [M] + [1] * M
    print(f"Costos (b) con M = {M}: voraz que ignora costos f = {voraz_ignorando_costos(masks, costos, M)[1]}, "
          f"voraz modificado f = {seleccion_costos_voraz(masks, costos, M)[1]}")
    u = [Tabla([6, 1]), Tabla([5, 4])]
    ady = construir_adyacencia(2, [(0, 1, 1.0)])
    tr = []
    x, U, _ = repartir_competencia_voraz(u, 2, ady, 1.0, traza=tr)
    xe, Ue, _ = repartir_competencia_exacto(u, 2, ady, 1.0)
    xh, Uh, info = repartir_competencia_heuristica(u, 2, ady, 1.0)
    pasos = [(t["nodo"], t["ganancia"]) for t in tr]
    print(f"Competencia (control de la guía): voraz {x} U = {U}, pasos {pasos}; óptimo {xe} U = {Ue}; "
          f"heurística {xh} U = {Uh} ({info['eleccion']})")
    uni = [Tabla([4, 3, 2, 1])]
    for nombre, caidos in (("sin fallas", [set(), set()]), ("el nodo cae en la ronda 2", [set(), {0}])):
        r = {p: ejecutar_politica([1], uni, [4.0], 1, 6, [100], caidos, p, False) for p in POLITICAS}
        print(f"Rondas, un nodo con ganancias 4, 3, 2, 1; B = 6; T = 2; {nombre}: "
              + ", ".join(f"{p} {r[p]['plan']} U = {r[p]['utilidad_total']:g} sin gastar {r[p]['sin_gastar_final']}"
                          for p in POLITICAS))


def rondas_presupuestos_justos(repeticiones=200):
    """Caso de la profesora: la comparación de políticas con eps = 15 (supuesto) y con eps = 10
    (15 nodos x 10 = B: presupuestos justos)."""
    caso = cargar_caso(CASO)
    v = caso["variantes"]["rondas"]
    for eps in (v["eps"][0], 10):
        filas = comparar_politicas(caso["masks"], caso["utils"], caso["pesos"], caso["k"], v["B_total"],
                                   [eps] * caso["N"], v["T"], (0.0, 0.2, 0.4), repeticiones, v["semilla"] + 1000)
        print(f"Rondas, caso de la profesora con eps = {eps} por nodo (B = {v['B_total']}, T = {v['T']}, "
              f"{repeticiones} trayectorias):")
        for f in filas:
            print(f"  q = {f['q']}: uniforme {f['uniforme']['utilidad_media']:.4f} (sin gastar "
                  f"{f['uniforme']['sin_gastar_medio']:.2f}), concentrado {f['concentrado']['utilidad_media']:.4f} "
                  f"(sin gastar {f['concentrado']['sin_gastar_medio']:.2f}); gana uniforme {f['gana_uniforme']}, "
                  f"concentrado {f['gana_concentrado']}, empates {f['empates']}")


def vecinos_caso_profesora():
    """Competencia en el caso de la profesora (los 5 elegidos y su subgrafo) para varios gamma:
    voraz, reparto base, heurística y óptimo exacto (324 632 repartos por gamma)."""
    caso = cargar_caso(CASO)
    from red.seleccion import seleccion_voraz
    from red.vecinos import subgrafo
    A, _ = seleccion_voraz(caso["masks"], caso["k"], None, caso["pesos"])
    u = [caso["utils"][i] for i in A]
    ady = subgrafo(caso["variantes"]["vecinos"]["ady"], A)
    B = caso["B"]
    xb = repartir_voraz(u, B)[0]
    print(f"Competencia en el caso de la profesora (elegidos {[caso['ids'][i] for i in A]}, B = {B}):")
    print("  gamma | voraz (reparto, U) | base U | heurística (elección, U) | óptimo (reparto, U)")
    for gamma in (0.0, 0.05, 0.1, 0.25, 0.5, 1.0):
        xv, Uv, _ = repartir_competencia_voraz(u, B, ady, gamma)
        Ub = utilidad_competencia(u, xb, ady, gamma)[0]
        xh, Uh, info = repartir_competencia_heuristica(u, B, ady, gamma)
        xe, Ue, _ = repartir_competencia_exacto(u, B, ady, gamma)
        print(f"  {gamma:5} | {xv} {Uv:.4f} | {Ub:.4f} | {info['eleccion']} {Uh:.4f} | {xe} {Ue:.4f}")


def exacto_costos_todos_los_k():
    """El caso de la profesora con costos unitarios y L = k da la selección base (comprobación)."""
    caso = cargar_caso(CASO)
    A, f, _ = seleccion_costos_voraz(caso["masks"], [1] * caso["N"], caso["k"], caso["pesos"])
    print(f"Costos unitarios y L = k en el caso de la profesora: {[caso['ids'][i] for i in A]}, f = {f}")


if __name__ == "__main__":
    contraejemplos()
    costos_aleatorios()
    aditivo_aleatorias()
    competencia_aleatorias()
    rondas_presupuestos_justos()
    vecinos_caso_profesora()
    exacto_costos_todos_los_k()
    print("Combinaciones del caso: C(15,5) =", math.comb(15, 5), "; repartos con suma <= 30 entre 5: C(35,5) =",
          math.comb(35, 5))
