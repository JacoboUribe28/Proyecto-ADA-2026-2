# Traza del caso «control_rondas»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

| Dato | Valor |
|---|---|
| Nodos (N), cupo (k), presupuesto (B) | 4, 2, 5 |
| Utilidad individual u_i(x) | propia de cada nodo |
| Categorías de datos | dadas en el archivo de entrada (campo cobertura) |
| Nodos elegidos | R1, R3 |
| Categorías cubiertas f(A) | 4 de 4 |
| Óptimo exacto f* | 4 (razón 1.0000; mínimo garantizado 0.6321) |
| Utilidad total del reparto | 22.0000 |
| Tiempo (selección + reparto) | 0.003 ms, mediana de 5 |
| ¿Cumple todo? | Sí |

## A. ¿Quiénes participan? Selección voraz

En cada paso se agrega el nodo que aporta más categorías **nuevas** (Δ). Δ se recalcula en cada paso, porque lo ya cubierto deja de contar. Empates en Δ: gana el nodo que más aprovecha su primera unidad de presupuesto (mayor u_i(1) − u_i(0), es decir, mayor coeficiente); si también empatan, el que aparece primero en el archivo.

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | R1 | 2 | 0, 1 | 2 | R2 (2) |
| 2 | R3 | 2 | 2, 3 | 4 | R2 (1) |

## B. ¿Cuánto recibe cada uno? Reparto voraz con montículo

Cada unidad de presupuesto va al nodo elegido cuya siguiente unidad aporta más (g). Como u_i es cóncava, las ganancias de la columna g nunca suben.

| Unidad | Para | g (ganancia) | Unidades del nodo |
|---|---|---|---|
| 1 | R1 | 5.0000 | 1 |
| 2 | R1 | 5.0000 | 2 |
| 3 | R1 | 4.0000 | 3 |
| 4 | R1 | 4.0000 | 4 |
| 5 | R3 | 4.0000 | 1 |

| Nodo | Unidades recibidas | Utilidad u_i(x_i) |
|---|---|---|
| R1 | 4 | 18.0000 |
| R3 | 1 | 4.0000 |

## C. ¿Se cumplen las restricciones?

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | \|A\| = k | Sí | \|A\| = 2, k = 2 |
| 2 | nodos de A válidos y sin repetir | Sí |  |
| 3 | f(A) de la traza = f(A) recalculada | Sí | 4 vs 4 |
| 4 | ganancias de la selección no crecientes | Sí | consecuencia de la submodularidad |
| 5 | garantía f(voraz) >= (1 - 1/e) f(óptimo) | Sí | 4 >= 2.5285 |
| 6 | x_i entero >= 0 | Sí |  |
| 7 | x_i = 0 si el nodo no participa | Sí |  |
| 8 | suma de x_i <= B | Sí | suma = 5, B = 5 |
| 9 | utilidad recalculada coincide | Sí | 22.000000 vs 22.000000 |
| 10 | ganancias del reparto no crecientes | Sí | consecuencia de la concavidad |
| 11 | ninguna transferencia de una unidad mejora el reparto | Sí | mejor cambio = 0.00e+00 |
| 12 | no sobra presupuesto que algún nodo aproveche | Sí | sobran 0 unidades |
