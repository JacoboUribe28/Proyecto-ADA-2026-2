#!/usr/bin/env python3
"""Diagnóstico de «competencia, voraz vs n»: ¿por qué crece algo más que n log n?

Con B fijo y n creciente (grado medio 4), mide el tiempo por unidad del voraz con competencia
(gamma = 0.1), cuántas ganancias recalcula por unidad (|N²(i)| del nodo elegido) y el costo de las
operaciones del montículo aisladas. Si los recálculos por unidad crecen, el voraz está eligiendo nodos
de mayor grado; si es el costo por recálculo el que crece, es la memoria (datos que ya no caben en la
caché), algo que el modelo RAM no cuenta.

    python Informe/code/diagnostico_vecinos.py
"""

import heapq
import os
import random
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "src"))
import experimentos as E  # noqa: E402
from red.vecinos import repartir_competencia_voraz  # noqa: E402

B = 4000
rnd = random.Random(3)
print(f"{'n':>6} {'us/unidad':>10} {'recálculos/unidad':>18} {'grado máx.':>10} {'us/recálculo':>13} "
      f"{'solo montículo':>15}")
for n in [1000, 4000, 16000, 32000]:
    u = E.utils(n, rnd)
    ady = E.grafo_disperso(n, 4, rnd)
    ts = []
    for _ in range(3):
        t0 = time.perf_counter()
        _, _, info = repartir_competencia_voraz(u, B, ady, 0.1)
        ts.append(time.perf_counter() - t0)
    t = sorted(ts)[1]
    h = [(-rnd.random(), i, 0) for i in range(n)]
    t0 = time.perf_counter()
    heapq.heapify(h)
    for _ in range(B * 20):
        heapq.heappush(h, (-rnd.random(), rnd.randrange(n), 1))
    th = time.perf_counter() - t0
    rec = info["recalculos"] / B
    grado = max(len(a) for a in ady)
    print(f"{n:>6} {t / B * 1e6:>10.1f} {rec:>18.1f} {grado:>10} {t / info['recalculos'] * 1e6:>13.2f} "
          f"{th / B * 1e6:>12.1f} us")
