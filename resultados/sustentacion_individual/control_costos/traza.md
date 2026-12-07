# Traza del caso «control_costos»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

| Dato | Valor |
|---|---|
| Nodos (N), cupo (k), presupuesto (B) | 3, 1, 6 |
| Utilidad individual u_i(x) | w_i * ln(1 + x) |
| Categorías de datos | dadas en el archivo de entrada |
| Nodos elegidos | N2 |
| Categorías cubiertas f(A) | 10 de 13 |
| Óptimo exacto f* | 10 (razón 1.0000; mínimo garantizado 0.6321) |
| Utilidad total del reparto | 15.5673 |
| Tiempo (selección + reparto) | 0.007 ms, mediana de 5 |
| ¿Cumple todo? | Sí |

## A. ¿Quiénes participan? Selección voraz

En cada paso se agrega el nodo que aporta más categorías **nuevas** (Δ). Δ se recalcula en cada paso, porque lo ya cubierto deja de contar. Empates en Δ: gana el nodo que más aprovecha su primera unidad de presupuesto (mayor u_i(1) − u_i(0), es decir, mayor coeficiente); si también empatan, el que aparece primero en el archivo.

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N2 | 10 | K03, K04, K05, K06, K07, K08, K09, K10, K11, K12 | 10 | N1 (2) |

## B. ¿Cuánto recibe cada uno? Reparto voraz con montículo

Cada unidad de presupuesto va al nodo elegido cuya siguiente unidad aporta más (g). Como u_i es cóncava, las ganancias de la columna g nunca suben.

| Unidad | Para | g (ganancia) | Unidades del nodo |
|---|---|---|---|
| 1 | N2 | 5.5452 | 1 |
| 2 | N2 | 3.2437 | 2 |
| 3 | N2 | 2.3015 | 3 |
| 4 | N2 | 1.7851 | 4 |
| 5 | N2 | 1.4586 | 5 |
| 6 | N2 | 1.2332 | 6 |

| Nodo | Unidades recibidas | Utilidad u_i(x_i) |
|---|---|---|
| N2 | 6 | 15.5673 |

## C. ¿Se cumplen las restricciones?

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | \|A\| = k | Sí | \|A\| = 1, k = 1 |
| 2 | nodos de A válidos y sin repetir | Sí |  |
| 3 | f(A) de la traza = f(A) recalculada | Sí | 10 vs 10 |
| 4 | ganancias de la selección no crecientes | Sí | consecuencia de la submodularidad |
| 5 | garantía f(voraz) >= (1 - 1/e) f(óptimo) | Sí | 10 >= 6.3212 |
| 6 | x_i entero >= 0 | Sí |  |
| 7 | x_i = 0 si el nodo no participa | Sí |  |
| 8 | suma de x_i <= B | Sí | suma = 6, B = 6 |
| 9 | utilidad recalculada coincide | Sí | 15.567281 vs 15.567281 |
| 10 | ganancias del reparto no crecientes | Sí | consecuencia de la concavidad |
| 11 | ninguna transferencia de una unidad mejora el reparto | Sí | mejor cambio = 0.00e+00 |
| 12 | no sobra presupuesto que algún nodo aproveche | Sí | sobran 0 unidades |
