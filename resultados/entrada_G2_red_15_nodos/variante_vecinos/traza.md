# Traza de la variante «nodos unidos por un grafo» · caso «entrada_G2_red_15_nodos»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

| Dato | Valor |
|---|---|
| Nodos (N), cupo (k), presupuesto (B) | 15, 5, 30 |
| Intensidad γ | 0.1 — supuesto: gamma = 0.1 (el efecto es pequeño: las curvas «se mueven un poco») |
| Relaciones | sintético (Erdős–Rényi): cada par de nodos conectado con probabilidad 4/(N - 1) = 0.2857, 4 vecinos en promedio (semilla 36924), pesos 1; el caso no trae relaciones; 35 aristas en total |
| Nodos elegidos (selección base) | N04, N15, N14, N13, N06 |
| Aristas entre los elegidos | N04–N13, N04–N14, N15–N13, N13–N06 (grado máximo 3) |
| Caso aditivo | u~_j(x_j) = u_j(x_j) + gamma * suma_{i vecino de j} a_ij x_i; U = suma_i [u_i(x_i) - u_i(0) + gamma s_i x_i] |
| Caso de competencia | y_j = max(0, x_j - gamma * suma_{i vecino de j} a_ij x_i); U = suma_j [u_j(y_j) - u_j(0)] |
| Aditivo: voraz de la Parte 1 | N04=8, N15=5, N14=6, N13=5, N06=6; U = 104.3133; óptimo 104.3133 (programación dinámica) · 0.013 ms |
| Competencia: voraz de la Parte 1 | N04=8, N15=7, N14=7, N13=0, N06=8; U = 89.4772 · 0.146 ms |
| Competencia: heurística propuesta | N04=7, N15=5, N14=6, N13=5, N06=7; U = 92.0395 (gana: reparto base) · 0.154 ms |
| Competencia: óptimo exacto (referencia) | N04=7, N15=5, N14=6, N13=5, N06=7; U = 92.0395 (324632 repartos, 878.905 ms) |
| ¿Cumple todo? | Sí |

## A. Selección (igual que la solución base)

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N04 | 7 | K01, K02, K06, K09, K12, K13, K14 | 7 | N06 (7) |
| 2 | N15 | 6 | K03, K08, K10, K16, K17, K19 | 13 | N13 (6) |
| 3 | N14 | 4 | K04, K07, K11, K15 | 17 | N03 (3) |
| 4 | N13 | 2 | K05, K20 | 19 | N03 (1) |
| 5 | N06 | 1 | K18 | 20 | N05 (1) |

## B. Caso aditivo: el voraz de la Parte 1 sigue siendo óptimo

Poner x_i unidades en i sube la curva de cada vecino j en γ a_ij x_i. Reagrupando, U = Σ_i [u_i(x_i) − u_i(0) + γ s_i x_i], con s_i la suma de los pesos de las aristas de i: es separable y cada término es cóncavo, así que la ganancia de la unidad siguiente de i es u_i(x_i + 1) − u_i(x_i) + γ s_i y el voraz de la Parte 1 (con esas ganancias) es óptimo.

| Nodo | s_i | Bono por unidad γ s_i | Unidades | u_i(x_i) |
|---|---|---|---|---|
| N04 | 2 | 0.2000 | 8 | 26.3667 |
| N15 | 1 | 0.1000 | 5 | 17.0217 |
| N14 | 1 | 0.1000 | 6 | 19.6537 |
| N13 | 3 | 0.3000 | 5 | 14.8716 |
| N06 | 1 | 0.1000 | 6 | 21.5996 |

| Unidad | Para | Ganancia (propia + bono) | Unidades del nodo |
|---|---|---|---|
| 1 | N04 | 8.5178 | 1 |
| 2 | N06 | 7.7939 | 1 |
| 3 | N14 | 7.1008 | 1 |
| 4 | N15 | 6.6849 | 1 |
| 5 | N13 | 6.0531 | 1 |
| 6 | N04 | 5.0656 | 2 |
| 7 | N06 | 4.6007 | 2 |
| 8 | N14 | 4.1952 | 2 |
| 9 | N15 | 3.9519 | 2 |
| 10 | N13 | 3.6654 | 2 |
| 11 | N04 | 3.6522 | 3 |
| 12 | N06 | 3.2933 | 3 |
| 13 | N14 | 3.0056 | 3 |
| 14 | N04 | 2.8777 | 4 |
| 15 | N15 | 2.8330 | 3 |
| 16 | N13 | 2.6878 | 3 |
| 17 | N06 | 2.5769 | 4 |
| 18 | N04 | 2.3879 | 5 |
| 19 | N14 | 2.3537 | 4 |
| 20 | N15 | 2.2199 | 4 |
| 21 | N13 | 2.1521 | 4 |
| 22 | N06 | 2.1238 | 5 |
| 23 | N04 | 2.0498 | 6 |
| 24 | N14 | 1.9414 | 5 |
| 25 | N15 | 1.8321 | 5 |
| 26 | N13 | 1.8133 | 5 |
| 27 | N06 | 1.8111 | 6 |
| 28 | N04 | 1.8024 | 7 |
| 29 | N14 | 1.6569 | 6 |
| 30 | N04 | 1.6134 | 8 |

Reparto base (ignora el grafo): N04=7, N15=5, N14=6, N13=5, N06=7; en el modelo aditivo vale 104.2821, frente a 104.3133 del voraz.

## C. Caso de competencia

Poner x_i unidades en i corre la curva de cada vecino j: su presupuesto efectivo es y_j = max(0, x_j − γ Σ a_ij x_i). El voraz de la Parte 1 da cada unidad al nodo cuya unidad extra más aumenta U (su ganancia propia más lo que pierden sus vecinos, ≤ 0) y se detiene si ninguna unidad aumenta U.

| Unidad | Para | Ganancia total | Propia | De los vecinos | Unidades del nodo |
|---|---|---|---|---|---|
| 1 | N04 | 8.3178 | 8.3178 | 0.0000 | 1 |
| 2 | N06 | 7.6939 | 7.6939 | 0.0000 | 1 |
| 3 | N15 | 6.5849 | 6.5849 | 0.0000 | 1 |
| 4 | N14 | 5.8672 | 6.4827 | -0.6155 | 1 |
| 5 | N04 | 4.5282 | 5.0743 | -0.5461 | 2 |
| 6 | N06 | 4.5007 | 4.5007 | 0.0000 | 2 |
| 7 | N14 | 4.0414 | 4.4625 | -0.4211 | 2 |
| 8 | N15 | 3.8519 | 3.8519 | 0.0000 | 2 |
| 9 | N04 | 3.2973 | 3.6646 | -0.3673 | 3 |
| 10 | N06 | 3.1933 | 3.1933 | 0.0000 | 3 |
| 11 | N14 | 2.8623 | 3.1823 | -0.3200 | 3 |
| 12 | N15 | 2.7330 | 2.7330 | 0.0000 | 3 |
| 13 | N04 | 2.5940 | 2.8708 | -0.2767 | 4 |
| 14 | N06 | 2.4769 | 2.4769 | 0.0000 | 4 |
| 15 | N14 | 2.2177 | 2.4757 | -0.2581 | 4 |
| 16 | N04 | 2.1385 | 2.3605 | -0.2220 | 5 |
| 17 | N15 | 2.1199 | 2.1199 | 0.0000 | 4 |
| 18 | N06 | 2.0238 | 2.0238 | 0.0000 | 5 |
| 19 | N14 | 1.8106 | 2.0268 | -0.2162 | 5 |
| 20 | N04 | 1.8193 | 2.0046 | -0.1853 | 6 |
| 21 | N15 | 1.7321 | 1.7321 | 0.0000 | 5 |
| 22 | N06 | 1.7111 | 1.7111 | 0.0000 | 6 |
| 23 | N14 | 1.5299 | 1.7160 | -0.1861 | 6 |
| 24 | N04 | 1.5831 | 1.7422 | -0.1591 | 7 |
| 25 | N06 | 1.4822 | 1.4822 | 0.0000 | 7 |
| 26 | N15 | 1.4644 | 1.4644 | 0.0000 | 6 |
| 27 | N04 | 1.3594 | 1.5210 | -0.1616 | 8 |
| 28 | N14 | 1.3666 | 1.5103 | -0.1437 | 7 |
| 29 | N06 | 1.3074 | 1.3074 | 0.0000 | 8 |
| 30 | N15 | 1.2685 | 1.2685 | 0.0000 | 7 |

**Heurística propuesta: el mejor de tres repartos**

| Candidato | Reparto | U (competencia) |
|---|---|---|
| Voraz de la Parte 1 sobre U | N04=8, N15=7, N14=7, N13=0, N06=8 | 89.4772 |
| Reparto base (ignora el grafo) | N04=7, N15=5, N14=6, N13=5, N06=7 | 92.0395 |
| Conjunto independiente {N04, N06, N15} con el voraz de la Parte 1 | — | 78.3101 |

Se entrega **reparto base**: N04=7, N15=5, N14=6, N13=5, N06=7, U = 92.0395. El conjunto independiente se arma tomando los nodos de mayor potencial p_i = u_i(min(B, c_i)) − u_i(0) y descartando a sus vecinos (potenciales: N04 41.2078, N15 32.6229, N14 34.6833, N13 28.5021, N06 38.1173).

| Nodo | Unidades (heurística) | Presupuesto efectivo y_i | u_i(y_i) |
|---|---|---|---|
| N04 | 7 | 5.900 | 23.1783 |
| N15 | 5 | 4.500 | 16.1951 |
| N14 | 6 | 5.300 | 18.5896 |
| N13 | 5 | 3.100 | 11.7112 |
| N06 | 7 | 6.500 | 22.3654 |

## D. ¿Se cumplen las restricciones?

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | \|A\| = k | Sí | \|A\| = 5, k = 5 |
| 2 | nodos de A válidos y sin repetir | Sí |  |
| 3 | f(A) de la traza = f(A) recalculada | Sí | 20 vs 20 |
| 4 | ganancias de la selección no crecientes | Sí | consecuencia de la submodularidad |
| 5 | garantía f(voraz) >= (1 - 1/e) f(óptimo) | Sí | 20 >= 12.6424 |
| 6 | [aditivo] reparto entero, suma <= B y dentro de los topes | Sí | suma = 30 |
| 7 | [aditivo] U del voraz = U con la definición del modelo | Sí | 104.313309 vs 104.313309 |
| 8 | [aditivo] ganancias del voraz no crecientes | Sí | concavidad de u_i + gamma s_i x |
| 9 | [aditivo] voraz = programación dinámica (óptimo) | Sí | 104.313309 vs 104.313309 |
| 10 | [aditivo] no pierde frente al reparto base evaluado en el modelo | Sí | 104.313309 >= 104.282111 |
| 11 | [aditivo] con gamma = 0 se recupera el reparto base | Sí | [7, 5, 6, 5, 7] vs [7, 5, 6, 5, 7] |
| 12 | [competencia] reparto entero, suma <= B y dentro de los topes | Sí | voraz 30, heurística 30 |
| 13 | [competencia] U recalculada desde cero coincide (voraz y heurística) | Sí | 89.477172 y 92.039531 |
| 14 | [competencia] voraz con montículo = voraz ingenuo | Sí | [8, 7, 7, 0, 8] vs [8, 7, 7, 0, 8] |
| 15 | [competencia] heurística >= voraz | Sí | 92.039531 >= 89.477172 |
| 16 | [competencia] heurística >= mayor potencial (garantía) | Sí | 92.039531 >= 41.207846 |
| 17 | [competencia] con gamma = 0 se recupera el reparto base | Sí | [7, 5, 6, 5, 7] vs [7, 5, 6, 5, 7] |
| 18 | [competencia] exacto >= heurística >= voraz | Sí | 92.039531 |
| 19 | [competencia] cota de la heurística: OPT <= min(n, B) x mayor potencial | Sí | 92.0395 <= 206.0392 (5 con y > 0) |
