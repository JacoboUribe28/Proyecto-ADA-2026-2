#!/usr/bin/env python3
"""Diagnóstico de «selección vs k»: ¿por qué el tiempo crece algo más que k?

Repite el voraz de selección del experimento (N = 8000, universo de 1000 categorías, k = 160)
midiendo cada paso. Cuando casi todo el universo está cubierto, casi todos los candidatos tienen
Delta = 0 y empatan, así que se evalúa el desempate por peso en cada uno: el paso cuesta un poco más,
pero sigue siendo O(1) por candidato y el orden Theta(N k) no cambia.

    python Informe/code/diagnostico_empates.py
"""

import os
import random
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import experimentos as E  # noqa: E402

rnd = random.Random(2026)
N, U, K = 8000, 1000, 160
mk = E.masks(N, U, rnd)
pw = [rnd.uniform(1, 9) for _ in range(N)]
elegido = [False] * N
cub = 0
tiempos, empates, cubiertas = [], [], []
for paso in range(1, K + 1):  # el mismo bucle de seleccion_voraz, contando empates
    t0 = time.perf_counter()
    mejor, mejor_g, emp = -1, -1, 0
    for j in range(N):
        if elegido[j]:
            continue
        g = (mk[j] & ~cub).bit_count()
        if g == mejor_g:
            emp += 1
        if g > mejor_g or (g == mejor_g and pw[j] > pw[mejor]):
            mejor, mejor_g = j, g
    elegido[mejor] = True
    cub |= mk[mejor]
    tiempos.append(time.perf_counter() - t0)
    empates.append(emp)
    cubiertas.append(cub.bit_count())
print(f"{'pasos':>9} {'ms por paso':>12} {'empates por paso':>17} {'cubiertas al final':>19}")
for a, b in [(0, 5), (5, 20), (20, 40), (40, 80), (80, 160)]:
    print(f"{a + 1:>4}-{b:<4} {sum(tiempos[a:b]) / (b - a) * 1e3:>12.3f} {sum(empates[a:b]) / (b - a):>17.0f} "
          f"{cubiertas[b - 1]:>19}")
