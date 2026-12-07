#!/usr/bin/env python3
"""Conteo exacto de operaciones del reparto voraz en el experimento «Reparto vs N» (B = 20N).

El tiempo depende de la máquina; el número de comparaciones del montículo, no. Este script repite el
experimento con las MISMAS instancias (semilla 2026, como experimentos.py) y cuenta cuántas veces el
montículo compara dos entradas. Si la deducción T(N, B) = Theta(N + B log N) es correcta, las
comparaciones por unidad deben crecer como log2 N (x1.46 entre N = 2000 y 64 000). Si eso se cumple y
el tiempo crece más, el exceso es el costo de cada comparación (memoria), no el algoritmo.

El reparto es el mismo de src/red/reparto.py (repartir_voraz); lo único distinto es que cada entrada
del montículo es un objeto que cuenta sus comparaciones. Los repartos se comparan con los del
programa para asegurar que el algoritmo contado es el mismo.

    python Informe/code/conteo_operaciones.py      # unos 30 segundos; escribe conteo_operaciones.csv
"""

import csv
import heapq
import math
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "src"))
import experimentos as E  # noqa: E402
from red.reparto import repartir_voraz  # noqa: E402

COMPARACIONES = 0


class Entrada:
    """Entrada (-g, i) del montículo de mínimos que cuenta cada comparación ``<``."""

    __slots__ = ("clave",)

    def __init__(self, g: float, i: int) -> None:
        self.clave = (-g, i)

    def __lt__(self, otra: "Entrada") -> bool:
        global COMPARACIONES
        COMPARACIONES += 1
        return self.clave < otra.clave


def repartir_contado(utilidades, B):
    """repartir_voraz sin topes, con entradas que cuentan sus comparaciones."""
    global COMPARACIONES
    COMPARACIONES = 0
    x = [0] * len(utilidades)
    heap = [Entrada(u.marginal(0), i) for i, u in enumerate(utilidades)]
    heapq.heapify(heap)
    construir = COMPARACIONES
    for _ in range(B):
        g, i = -heap[0].clave[0], heap[0].clave[1]
        if g <= 0:
            break
        x[i] += 1
        heapq.heapreplace(heap, Entrada(utilidades[i].marginal(x[i]), i))
    return x, construir, COMPARACIONES - construir


def main():
    rnd = random.Random(2026)
    E.utils(2000, rnd)  # mismas instancias que experimentos.py: primero se generan las de reparto_vs_B
    Ns = [2000, 4000, 8000, 16000, 32000, 64000]
    cache = {N: E.utils(N, rnd) for N in Ns}
    filas = []
    print(f"{'N':>6} {'B=20N':>8} {'heapify':>9} {'comparaciones':>14} {'por unidad':>11} {'log2 N':>7} "
          f"{'por unidad / log2 N':>20}")
    for N in Ns:
        B = 20 * N
        x, c_heapify, c_unidades = repartir_contado(cache[N], B)
        assert x == repartir_voraz(cache[N], B)[0], "el reparto contado debe ser el del programa"
        por_unidad = c_unidades / B
        filas.append({"N": N, "B": B, "comparaciones_heapify": c_heapify, "comparaciones_unidades": c_unidades,
                      "por_unidad": round(por_unidad, 4), "log2_N": round(math.log2(N), 4),
                      "por_unidad_sobre_log2N": round(por_unidad / math.log2(N), 4)})
        print(f"{N:>6} {B:>8} {c_heapify:>9} {c_unidades:>14} {por_unidad:>11.3f} {math.log2(N):>7.2f} "
              f"{por_unidad / math.log2(N):>20.4f}")
    a, b = filas[0], filas[-1]
    print(f"Comparaciones por unidad: x{b['por_unidad'] / a['por_unidad']:.3f} entre N = {a['N']} y {b['N']}; "
          f"log2 N predice x{b['log2_N'] / a['log2_N']:.3f}.")
    print(f"Comparaciones totales: x{b['comparaciones_unidades'] / a['comparaciones_unidades']:.1f}; "
          f"B log2 N predice x{(b['B'] * b['log2_N']) / (a['B'] * a['log2_N']):.1f}.")
    with open(os.path.join(AQUI, "conteo_operaciones.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)


if __name__ == "__main__":
    main()
