# Modelo con coeficientes: F(A) = mejor utilidad del reparto — caso «entrada_G2_red_15_nodos»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

La utilidad conjunta de un grupo es la utilidad del reparto óptimo de B entre sus nodos. Usa solo las utilidades u_i (con el caso de la profesora, solo los coeficientes): no hay categorías. F es monótona y submodular, así que el voraz garantiza 1 - 1/e; además, con F la selección se resuelve exacta por programación dinámica en O(N k B²), así que este modelo no es el problema NP-difícil de la reducción (Informe, Sección 5.3).

| Dato | Valor |
|---|---|
| Nodos (N), cupo (k), presupuesto (B) | 15, 5, 30 |
| Utilidad individual u_i(x) | w_i * ln(1 + x) |
| Grupo del voraz sobre F | N10, N04, N12, N06, N08 |
| F(A) del voraz | 112.6900 |
| Óptimo exacto (DP, 32240 pasos) | N04, N06, N08, N10, N12: 112.6900 (razón 1.0000; mínimo garantizado 0.6321) |
| ¿Coincide con los k nodos de mayor u_i(1) - u_i(0)? | Sí (N10, N04, N12, N06, N08) |
| ¿Cumple todo? | Sí |

## A. Selección voraz sobre F

| Paso | Elegido | ΔF | F acumulada | Unidades que toma | Segundo mejor (ΔF) |
|---|---|---|---|---|---|
| 1 | N10 | 42.5814 | 42.5814 | 30 | N04 (41.2078) |
| 2 | N04 | 25.0697 | 67.6512 | 15 | N12 (24.5152) |
| 3 | N12 | 19.1526 | 86.8038 | 10 | N06 (17.4951) |
| 4 | N06 | 14.4277 | 101.2315 | 7 | N08 (13.3880) |
| 5 | N08 | 11.4585 | 112.6900 | 5 | N02 (10.7418) |

## B. Reparto de B entre los elegidos (voraz exacto de la Parte 1)

| Nodo | Unidades |
|---|---|
| N10 | 7 |
| N04 | 6 |
| N12 | 6 |
| N06 | 6 |
| N08 | 5 |

Utilidad total: **112.6900**.

## C. Comparación con el modelo principal (cobertura)

| Modelo | Grupo | Categorías cubiertas | Utilidad del reparto |
|---|---|---|---|
| Cobertura (solución base) | N04, N15, N14, N13, N06 | 20 | 99.5821 |
| Coeficientes (F) | N10, N04, N12, N06, N08 | 15 | 112.6900 |

## D. Comprobaciones

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | \|A\| = k | Sí | \|A\| = 5, k = 5 |
| 2 | F(A) de la traza = utilidad del reparto recalculada | Sí | 112.689990 vs 112.689990 |
| 3 | ganancias del voraz no crecientes (submodularidad) | Sí | 42.5814, 25.0697, 19.1526, 14.4277, 11.4585 |
| 4 | reparto: suma <= B y topes | Sí | suma 30 de B = 30 |
| 5 | garantía: F(voraz) >= (1 - 1/e) F(óptimo DP) | Sí | razón 1.000000 |
| 6 | DP = fuerza bruta sobre los C(N, k) grupos | Sí | 112.689990 vs 112.689990 (3003 grupos) |
