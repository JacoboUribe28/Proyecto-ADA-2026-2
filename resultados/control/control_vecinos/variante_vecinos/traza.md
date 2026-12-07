# Traza de la variante «nodos unidos por un grafo» · caso «control_vecinos»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

*Control de la guía (G2, variante 3): dos nodos A y B unidos por una arista, γ = 1, B = 2, uA = (0, 6, 7) y uB = (0, 5, 9). Competencia: el voraz de la Parte 1 da (2, 0) con utilidad 7 (primera unidad a A: 6 contra 5; segunda a A: +1 contra -6, porque una unidad en B anula la de A); el óptimo es (0, 2) con utilidad 9 y la heurística propuesta llega a 9 con el conjunto independiente {B}. Caso aditivo con los mismos datos: el voraz da (1, 1) con 13, que es el óptimo.*

| Dato | Valor |
|---|---|
| Nodos (N), cupo (k), presupuesto (B) | 2, 2, 2 |
| Intensidad γ | 1 — dado en el archivo de entrada (efecto_vecinos_gamma) |
| Relaciones | dado en el archivo de entrada (aristas); 1 arista en total |
| Nodos elegidos (selección base) | A, B |
| Aristas entre los elegidos | A–B (grado máximo 1) |
| Caso aditivo | u~_j(x_j) = u_j(x_j) + gamma * suma_{i vecino de j} a_ij x_i; U = suma_i [u_i(x_i) - u_i(0) + gamma s_i x_i] |
| Caso de competencia | y_j = max(0, x_j - gamma * suma_{i vecino de j} a_ij x_i); U = suma_j [u_j(y_j) - u_j(0)] |
| Aditivo: voraz de la Parte 1 | A=1, B=1; U = 13.0000; óptimo 13.0000 (programación dinámica) · 0.003 ms |
| Competencia: voraz de la Parte 1 | A=2, B=0; U = 7.0000 · 0.009 ms |
| Competencia: heurística propuesta | A=0, B=2; U = 9.0000 (gana: conjunto independiente) · 0.019 ms |
| Competencia: óptimo exacto (referencia) | A=0, B=2; U = 9.0000 (6 repartos, 0.022 ms) |
| ¿Cumple todo? | Sí |

## A. Selección (igual que la solución base)

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | A | 1 | 0 | 1 | B (1) |
| 2 | B | 1 | 1 | 2 | — |

## B. Caso aditivo: el voraz de la Parte 1 sigue siendo óptimo

Poner x_i unidades en i sube la curva de cada vecino j en γ a_ij x_i. Reagrupando, U = Σ_i [u_i(x_i) − u_i(0) + γ s_i x_i], con s_i la suma de los pesos de las aristas de i: es separable y cada término es cóncavo, así que la ganancia de la unidad siguiente de i es u_i(x_i + 1) − u_i(x_i) + γ s_i y el voraz de la Parte 1 (con esas ganancias) es óptimo.

| Nodo | s_i | Bono por unidad γ s_i | Unidades | u_i(x_i) |
|---|---|---|---|---|
| A | 1 | 1.0000 | 1 | 6.0000 |
| B | 1 | 1.0000 | 1 | 5.0000 |

| Unidad | Para | Ganancia (propia + bono) | Unidades del nodo |
|---|---|---|---|
| 1 | A | 7.0000 | 1 |
| 2 | B | 6.0000 | 1 |

Reparto base (ignora el grafo): A=1, B=1; en el modelo aditivo vale 13.0000, frente a 13.0000 del voraz.

## C. Caso de competencia

Poner x_i unidades en i corre la curva de cada vecino j: su presupuesto efectivo es y_j = max(0, x_j − γ Σ a_ij x_i). El voraz de la Parte 1 da cada unidad al nodo cuya unidad extra más aumenta U (su ganancia propia más lo que pierden sus vecinos, ≤ 0) y se detiene si ninguna unidad aumenta U.

| Unidad | Para | Ganancia total | Propia | De los vecinos | Unidades del nodo |
|---|---|---|---|---|---|
| 1 | A | 6.0000 | 6.0000 | 0.0000 | 1 |
| 2 | A | 1.0000 | 1.0000 | 0.0000 | 2 |

**Heurística propuesta: el mejor de tres repartos**

| Candidato | Reparto | U (competencia) |
|---|---|---|
| Voraz de la Parte 1 sobre U | A=2, B=0 | 7.0000 |
| Reparto base (ignora el grafo) | A=1, B=1 | 0.0000 |
| Conjunto independiente {B} con el voraz de la Parte 1 | — | 9.0000 |

Se entrega **conjunto independiente**: A=0, B=2, U = 9.0000. El conjunto independiente se arma tomando los nodos de mayor potencial p_i = u_i(min(B, c_i)) − u_i(0) y descartando a sus vecinos (potenciales: A 7.0000, B 9.0000).

| Nodo | Unidades (heurística) | Presupuesto efectivo y_i | u_i(y_i) |
|---|---|---|---|
| A | 0 | 0.000 | 0.0000 |
| B | 2 | 2.000 | 9.0000 |

**Sensibilidad a γ** (mismos nodos y aristas; repartos en el orden de los nodos elegidos):

| γ | Voraz | U voraz | Heurística | U heurística | Óptimo | U óptima | Razón voraz | Razón heurística |
|---|---|---|---|---|---|---|---|---|
| 0.0 | [1, 1] | 11.0000 | [1, 1] | 11.0000 | [1, 1] | 11.0000 | 1.0000 | 1.0000 |
| 0.1 | [1, 1] | 9.9000 | [1, 1] | 9.9000 | [1, 1] | 9.9000 | 1.0000 | 1.0000 |
| 0.25 | [1, 1] | 8.2500 | [0, 2] | 9.0000 | [0, 2] | 9.0000 | 0.9167 | 1.0000 |
| 0.5 | [2, 0] | 7.0000 | [0, 2] | 9.0000 | [0, 2] | 9.0000 | 0.7778 | 1.0000 |
| 1.0 | [2, 0] | 7.0000 | [0, 2] | 9.0000 | [0, 2] | 9.0000 | 0.7778 | 1.0000 |
| 2.0 | [2, 0] | 7.0000 | [0, 2] | 9.0000 | [0, 2] | 9.0000 | 0.7778 | 1.0000 |

## Caso de control: números esperados frente a obtenidos

| Dato | ¿Coincide? | Detalle |
|---|---|---|
| competencia.voraz.reparto | Sí | esperado {'A': 2, 'B': 0}, obtenido {'A': 2, 'B': 0} |
| competencia.voraz.utilidad | Sí | esperado 7, obtenido 7.0 |
| competencia.optimo.reparto | Sí | esperado {'A': 0, 'B': 2}, obtenido {'A': 0, 'B': 2} |
| competencia.optimo.utilidad | Sí | esperado 9, obtenido 9.0 |
| competencia.heuristica.reparto | Sí | esperado {'A': 0, 'B': 2}, obtenido {'A': 0, 'B': 2} |
| competencia.heuristica.utilidad | Sí | esperado 9, obtenido 9.0 |
| aditivo.voraz.reparto | Sí | esperado {'A': 1, 'B': 1}, obtenido {'A': 1, 'B': 1} |
| aditivo.voraz.utilidad | Sí | esperado 13, obtenido 13.0 |
| aditivo.optimo.utilidad | Sí | esperado 13, obtenido 13.0 |

## D. ¿Se cumplen las restricciones?

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | \|A\| = k | Sí | \|A\| = 2, k = 2 |
| 2 | nodos de A válidos y sin repetir | Sí |  |
| 3 | f(A) de la traza = f(A) recalculada | Sí | 2 vs 2 |
| 4 | ganancias de la selección no crecientes | Sí | consecuencia de la submodularidad |
| 5 | garantía f(voraz) >= (1 - 1/e) f(óptimo) | Sí | 2 >= 1.2642 |
| 6 | [aditivo] reparto entero, suma <= B y dentro de los topes | Sí | suma = 2 |
| 7 | [aditivo] U del voraz = U con la definición del modelo | Sí | 13.000000 vs 13.000000 |
| 8 | [aditivo] ganancias del voraz no crecientes | Sí | concavidad de u_i + gamma s_i x |
| 9 | [aditivo] voraz = programación dinámica (óptimo) | Sí | 13.000000 vs 13.000000 |
| 10 | [aditivo] voraz = fuerza bruta con la definición del modelo | Sí | 13.000000 vs 13.000000 |
| 11 | [aditivo] no pierde frente al reparto base evaluado en el modelo | Sí | 13.000000 >= 13.000000 |
| 12 | [aditivo] con gamma = 0 se recupera el reparto base | Sí | [1, 1] vs [1, 1] |
| 13 | [competencia] reparto entero, suma <= B y dentro de los topes | Sí | voraz 2, heurística 2 |
| 14 | [competencia] U recalculada desde cero coincide (voraz y heurística) | Sí | 7.000000 y 9.000000 |
| 15 | [competencia] voraz con montículo = voraz ingenuo | Sí | [2, 0] vs [2, 0] |
| 16 | [competencia] heurística >= voraz | Sí | 9.000000 >= 7.000000 |
| 17 | [competencia] heurística >= mayor potencial (garantía) | Sí | 9.000000 >= 9.000000 |
| 18 | [competencia] con gamma = 0 se recupera el reparto base | Sí | [1, 1] vs [1, 1] |
| 19 | [competencia] exacto >= heurística >= voraz | Sí | 9.000000 |
| 20 | [competencia] cota de la heurística: OPT <= min(n, B) x mayor potencial | Sí | 9.0000 <= 18.0000 (1 con y > 0) |
