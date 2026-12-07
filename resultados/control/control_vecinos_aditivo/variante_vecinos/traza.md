# Traza de la variante «nodos unidos por un grafo» · caso «control_vecinos_aditivo»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

*Control del caso aditivo de la variante 3: estrella con centro C y hojas H1, H2, H3, γ = 1, B = 5. Cada unidad en C sube en 1 la curva de sus tres vecinos (bono 3 por unidad) y cada unidad en una hoja sube la de C (bono 1). El voraz de la Parte 1 con esas ganancias da C = 1, H1 = 2, H2 = 1, H3 = 1 con utilidad 26, que es el único óptimo entre los 126 repartos con suma <= 5. El reparto base, que ignora el grafo (C = 0, H1 = 3, H2 = 1, H3 = 1), vale 25 en este modelo.*

| Dato | Valor |
|---|---|
| Nodos (N), cupo (k), presupuesto (B) | 4, 4, 5 |
| Intensidad γ | 1 — dado en el archivo de entrada (efecto_vecinos_gamma) |
| Relaciones | dado en el archivo de entrada (aristas); 3 aristas en total |
| Nodos elegidos (selección base) | H1, H2, H3, C |
| Aristas entre los elegidos | H1–C, H2–C, H3–C (grado máximo 3) |
| Caso aditivo | u~_j(x_j) = u_j(x_j) + gamma * suma_{i vecino de j} a_ij x_i; U = suma_i [u_i(x_i) - u_i(0) + gamma s_i x_i] |
| Caso de competencia | y_j = max(0, x_j - gamma * suma_{i vecino de j} a_ij x_i); U = suma_j [u_j(y_j) - u_j(0)] |
| Aditivo: voraz de la Parte 1 | H1=2, H2=1, H3=1, C=1; U = 26.0000; óptimo 26.0000 (programación dinámica) · 0.004 ms |
| Competencia: voraz de la Parte 1 | H1=3, H2=1, H3=1, C=0; U = 20.0000 · 0.026 ms |
| Competencia: heurística propuesta | H1=3, H2=1, H3=1, C=0; U = 20.0000 (gana: voraz) · 0.044 ms |
| Competencia: óptimo exacto (referencia) | H1=3, H2=1, H3=1, C=0; U = 20.0000 (126 repartos, 0.328 ms) |
| ¿Cumple todo? | Sí |

## A. Selección (igual que la solución base)

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | H1 | 1 | 1 | 1 | C (1) |
| 2 | H2 | 1 | 2 | 2 | C (1) |
| 3 | H3 | 1 | 3 | 3 | C (1) |
| 4 | C | 1 | 0 | 4 | — |

## B. Caso aditivo: el voraz de la Parte 1 sigue siendo óptimo

Poner x_i unidades en i sube la curva de cada vecino j en γ a_ij x_i. Reagrupando, U = Σ_i [u_i(x_i) − u_i(0) + γ s_i x_i], con s_i la suma de los pesos de las aristas de i: es separable y cada término es cóncavo, así que la ganancia de la unidad siguiente de i es u_i(x_i + 1) − u_i(x_i) + γ s_i y el voraz de la Parte 1 (con esas ganancias) es óptimo.

| Nodo | s_i | Bono por unidad γ s_i | Unidades | u_i(x_i) |
|---|---|---|---|---|
| H1 | 1 | 1.0000 | 2 | 9.0000 |
| H2 | 1 | 1.0000 | 1 | 4.0000 |
| H3 | 1 | 1.0000 | 1 | 4.0000 |
| C | 3 | 3.0000 | 1 | 2.0000 |

| Unidad | Para | Ganancia (propia + bono) | Unidades del nodo |
|---|---|---|---|
| 1 | H1 | 6.0000 | 1 |
| 2 | H1 | 5.0000 | 2 |
| 3 | H2 | 5.0000 | 1 |
| 4 | H3 | 5.0000 | 1 |
| 5 | C | 5.0000 | 1 |

Reparto base (ignora el grafo): H1=3, H2=1, H3=1, C=0; en el modelo aditivo vale 25.0000, frente a 26.0000 del voraz.

## C. Caso de competencia

Poner x_i unidades en i corre la curva de cada vecino j: su presupuesto efectivo es y_j = max(0, x_j − γ Σ a_ij x_i). El voraz de la Parte 1 da cada unidad al nodo cuya unidad extra más aumenta U (su ganancia propia más lo que pierden sus vecinos, ≤ 0) y se detiene si ninguna unidad aumenta U.

| Unidad | Para | Ganancia total | Propia | De los vecinos | Unidades del nodo |
|---|---|---|---|---|---|
| 1 | H1 | 5.0000 | 5.0000 | 0.0000 | 1 |
| 2 | H1 | 4.0000 | 4.0000 | 0.0000 | 2 |
| 3 | H2 | 4.0000 | 4.0000 | 0.0000 | 1 |
| 4 | H3 | 4.0000 | 4.0000 | 0.0000 | 1 |
| 5 | H1 | 3.0000 | 3.0000 | 0.0000 | 3 |

**Heurística propuesta: el mejor de tres repartos**

| Candidato | Reparto | U (competencia) |
|---|---|---|
| Voraz de la Parte 1 sobre U | H1=3, H2=1, H3=1, C=0 | 20.0000 |
| Reparto base (ignora el grafo) | H1=3, H2=1, H3=1, C=0 | 20.0000 |
| Conjunto independiente {H1, H2, H3} con el voraz de la Parte 1 | — | 20.0000 |

Se entrega **voraz**: H1=3, H2=1, H3=1, C=0, U = 20.0000. El conjunto independiente se arma tomando los nodos de mayor potencial p_i = u_i(min(B, c_i)) − u_i(0) y descartando a sus vecinos (potenciales: H1 14.0000, H2 10.0000, H3 7.0000, C 6.0000).

| Nodo | Unidades (heurística) | Presupuesto efectivo y_i | u_i(y_i) |
|---|---|---|---|
| H1 | 3 | 3.000 | 12.0000 |
| H2 | 1 | 1.000 | 4.0000 |
| H3 | 1 | 1.000 | 4.0000 |
| C | 0 | 0.000 | 0.0000 |

**Sensibilidad a γ** (mismos nodos y aristas; repartos en el orden de los nodos elegidos):

| γ | Voraz | U voraz | Heurística | U heurística | Óptimo | U óptima | Razón voraz | Razón heurística |
|---|---|---|---|---|---|---|---|---|
| 0.0 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | 1.0000 | 1.0000 |
| 0.1 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | 1.0000 | 1.0000 |
| 0.25 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | 1.0000 | 1.0000 |
| 0.5 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | 1.0000 | 1.0000 |
| 1.0 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | 1.0000 | 1.0000 |
| 2.0 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | [3, 1, 1, 0] | 20.0000 | 1.0000 | 1.0000 |

## Caso de control: números esperados frente a obtenidos

| Dato | ¿Coincide? | Detalle |
|---|---|---|
| aditivo.voraz.reparto | Sí | esperado {'C': 1, 'H1': 2, 'H2': 1, 'H3': 1}, obtenido {'H1': 2, 'H2': 1, 'H3': 1, 'C': 1} |
| aditivo.voraz.utilidad | Sí | esperado 26, obtenido 26.0 |
| aditivo.optimo.utilidad | Sí | esperado 26, obtenido 26.0 |

## D. ¿Se cumplen las restricciones?

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | \|A\| = k | Sí | \|A\| = 4, k = 4 |
| 2 | nodos de A válidos y sin repetir | Sí |  |
| 3 | f(A) de la traza = f(A) recalculada | Sí | 4 vs 4 |
| 4 | ganancias de la selección no crecientes | Sí | consecuencia de la submodularidad |
| 5 | garantía f(voraz) >= (1 - 1/e) f(óptimo) | Sí | 4 >= 2.5285 |
| 6 | [aditivo] reparto entero, suma <= B y dentro de los topes | Sí | suma = 5 |
| 7 | [aditivo] U del voraz = U con la definición del modelo | Sí | 26.000000 vs 26.000000 |
| 8 | [aditivo] ganancias del voraz no crecientes | Sí | concavidad de u_i + gamma s_i x |
| 9 | [aditivo] voraz = programación dinámica (óptimo) | Sí | 26.000000 vs 26.000000 |
| 10 | [aditivo] voraz = fuerza bruta con la definición del modelo | Sí | 26.000000 vs 26.000000 |
| 11 | [aditivo] no pierde frente al reparto base evaluado en el modelo | Sí | 26.000000 >= 25.000000 |
| 12 | [aditivo] con gamma = 0 se recupera el reparto base | Sí | [3, 1, 1, 0] vs [3, 1, 1, 0] |
| 13 | [competencia] reparto entero, suma <= B y dentro de los topes | Sí | voraz 5, heurística 5 |
| 14 | [competencia] U recalculada desde cero coincide (voraz y heurística) | Sí | 20.000000 y 20.000000 |
| 15 | [competencia] voraz con montículo = voraz ingenuo | Sí | [3, 1, 1, 0] vs [3, 1, 1, 0] |
| 16 | [competencia] heurística >= voraz | Sí | 20.000000 >= 20.000000 |
| 17 | [competencia] heurística >= mayor potencial (garantía) | Sí | 20.000000 >= 14.000000 |
| 18 | [competencia] con gamma = 0 se recupera el reparto base | Sí | [3, 1, 1, 0] vs [3, 1, 1, 0] |
| 19 | [competencia] exacto >= heurística >= voraz | Sí | 20.000000 |
| 20 | [competencia] cota de la heurística: OPT <= min(n, B) x mayor potencial | Sí | 20.0000 <= 56.0000 (3 con y > 0) |
