# Traza de la variante «costos de participación» · caso «entrada_G2_red_15_nodos»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

| Dato | Valor |
|---|---|
| Nodos (N), presupuesto de participación (L), presupuesto de ruido (B) | 15, 16, 30 |
| Costos de participación | sintéticos: entero al azar entre 1 y 5 por nodo (semilla 36922); el caso no trae costos |
| Presupuesto L | L = k * costo promedio = 5 * 3.13, redondeado (el caso no trae L) |
| Restricción | suma de los costos de los elegidos <= L (reemplaza al cupo k = 5) |
| Método entregado | voraz modificado: el mejor entre el voraz por razón Δ/c y el mejor nodo individual (garantía (1/2)(1 - 1/e), Khuller, Moss y Naor, 1999) |
| Nodos elegidos | N04, N09, N11, N03, N14, N15, N07 (voraz por razón) |
| Costo del grupo | 16 de L = 16 |
| Categorías cubiertas f(A) | 20 de 20 |
| Óptimo exacto f* (referencia) | 20 (4922 grupos factibles); razón f/f* = 1.0000 ≥ (1/2)(1 − 1/e) ≈ 0.3161 |
| Utilidad total del reparto | 112.1765 |
| Tiempo (voraz modificado + reparto) | 0.039 ms, mediana de 5 |
| ¿Cumple todo? | Sí |

## A. Costo y aporte de cada nodo

| Nodo | Costo c_j | Categorías | Δ inicial | Razón inicial Δ/c |
|---|---|---|---|---|
| N04 | 1 | K01, K02, K06, K09, K12, K13, K14 | 7 | 7.000 |
| N09 | 1 | K03, K06, K13, K14, K15, K20 | 6 | 6.000 |
| N11 | 1 | K03, K10, K18 | 3 | 3.000 |
| N05 | 2 | K09, K11, K13, K15, K18 | 5 | 2.500 |
| N03 | 3 | K01, K05, K11, K15, K17, K19 | 6 | 2.000 |
| N07 | 2 | K03, K06, K15, K19 | 4 | 2.000 |
| N10 | 3 | K01, K02, K07, K09, K10, K20 | 6 | 2.000 |
| N06 | 4 | K01, K02, K06, K10, K12, K15, K18 | 7 | 1.750 |
| N14 | 4 | K04, K07, K09, K11, K13, K15, K17 | 7 | 1.750 |
| N15 | 4 | K03, K08, K10, K14, K16, K17, K19 | 7 | 1.750 |
| N13 | 5 | K03, K05, K08, K10, K12, K16, K20 | 7 | 1.400 |
| N08 | 3 | K02, K05, K14, K16 | 4 | 1.333 |
| N12 | 5 | K02, K04, K05, K12 | 4 | 0.800 |
| N02 | 4 | K01, K08, K11 | 3 | 0.750 |
| N01 | 5 | K09, K12, K16 | 3 | 0.600 |

## B. Voraz por razón (primera mitad del voraz modificado)

En cada iteración se toma, entre los candidatos que quedan, el de mayor razón Δ/c (categorías nuevas por unidad de costo). Si cabe en lo que queda de L se agrega; si no, se descarta. Empates: mayor peso/costo (peso = ganancia de la primera unidad de presupuesto) y luego menor posición. Un nodo con Δ = 0 se agrega si cabe: no baja f y le da al reparto un participante más.

| Iteración | Candidato | Δ | Costo | Razón Δ/c | Decisión | Costo acumulado | f acumulada |
|---|---|---|---|---|---|---|---|
| 1 | N04 | 7 | 1 | 7.000 | agregado | 1 | 7 |
| 2 | N09 | 3 | 1 | 3.000 | agregado | 2 | 10 |
| 3 | N11 | 2 | 1 | 2.000 | agregado | 3 | 12 |
| 4 | N03 | 4 | 3 | 1.333 | agregado | 6 | 16 |
| 5 | N14 | 2 | 4 | 0.500 | agregado | 10 | 18 |
| 6 | N15 | 2 | 4 | 0.500 | agregado | 14 | 20 |
| 7 | N07 | 0 | 2 | 0.000 | agregado | 16 | 20 |
| 8 | N10 | 0 | 3 | 0.000 | descartado | 16 | 20 |
| 9 | N05 | 0 | 2 | 0.000 | descartado | 16 | 20 |
| 10 | N08 | 0 | 3 | 0.000 | descartado | 16 | 20 |
| 11 | N06 | 0 | 4 | 0.000 | descartado | 16 | 20 |
| 12 | N02 | 0 | 4 | 0.000 | descartado | 16 | 20 |
| 13 | N12 | 0 | 5 | 0.000 | descartado | 16 | 20 |
| 14 | N01 | 0 | 5 | 0.000 | descartado | 16 | 20 |
| 15 | N13 | 0 | 5 | 0.000 | descartado | 16 | 20 |

## C. Voraz modificado: el mejor de los dos (lo que se entrega)

| Candidato | Nodos | Costo | f |
|---|---|---|---|
| Voraz por razón | N04, N09, N11, N03, N14, N15, N07 | 16 | 20 |
| Mejor nodo individual (que cabe solo) | N04 | 1 | 7 |

Se entrega **voraz por razón** (f = 20; en un empate se queda el voraz por razón, que hace participar a más nodos). Garantía (Khuller, Moss y Naor, 1999): f ≥ (1/2)(1 − 1/e) f* ≈ 0.3161 f*, con 135 evaluaciones de la ganancia (N'(N'+1)/2 + N', N' = 15).

**Referencias (no se entregan; sirven para comprobar la garantía):**

| Método | Nodos | Costo | f(A) | Trabajo | Tiempo | Garantía |
|---|---|---|---|---|---|---|
| Enumeración parcial (semillas de 3) | N02, N04, N07, N11, N09, N14, N08 | 16 | 20 | 36065 evaluaciones | 7.990 ms | ≥ 0.6321 f* |
| Exacto (árbol con poda por costo) | N02, N04, N07, N08, N09, N11, N14 | 16 | 20 | 4922 hojas | 3.068 ms | óptimo |

## D. Reparto de B entre los elegidos (voraz con montículo)

| Unidad | Para | g (ganancia) | Unidades del nodo |
|---|---|---|---|
| 1 | N04 | 8.3178 | 1 |
| 2 | N14 | 7.0008 | 1 |
| 3 | N09 | 6.8622 | 1 |
| 4 | N15 | 6.5849 | 1 |
| 5 | N03 | 6.3076 | 1 |
| 6 | N07 | 6.1690 | 1 |
| 7 | N11 | 5.2679 | 1 |
| 8 | N04 | 4.8656 | 2 |
| 9 | N14 | 4.0952 | 2 |
| 10 | N09 | 4.0141 | 2 |
| 11 | N15 | 3.8519 | 2 |
| 12 | N03 | 3.6897 | 2 |
| 13 | N07 | 3.6086 | 2 |
| 14 | N04 | 3.4522 | 3 |
| 15 | N11 | 3.0815 | 2 |
| 16 | N14 | 2.9056 | 3 |
| 17 | N09 | 2.8481 | 3 |
| 18 | N15 | 2.7330 | 3 |
| 19 | N04 | 2.6777 | 4 |
| 20 | N03 | 2.6179 | 3 |
| 21 | N07 | 2.5604 | 3 |
| 22 | N14 | 2.2537 | 4 |
| 23 | N09 | 2.2091 | 4 |
| 24 | N04 | 2.1879 | 5 |
| 25 | N11 | 2.1864 | 3 |
| 26 | N15 | 2.1199 | 4 |
| 27 | N03 | 2.0306 | 4 |
| 28 | N07 | 1.9860 | 4 |
| 29 | N04 | 1.8498 | 6 |
| 30 | N14 | 1.8414 | 5 |

| Nodo | Unidades recibidas | Utilidad u_i(x_i) |
|---|---|---|
| N04 | 6 | 23.3509 |
| N09 | 4 | 15.9334 |
| N11 | 3 | 10.5358 |
| N03 | 4 | 14.6459 |
| N14 | 5 | 18.0968 |
| N15 | 4 | 15.2897 |
| N07 | 4 | 14.3240 |

## E. ¿Se cumplen las restricciones?

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | costo de A <= L | Sí | costo = 16, L = 16 |
| 2 | nodos de A válidos y sin repetir | Sí |  |
| 3 | f(A) reportada = f(A) recalculada | Sí | 20 vs 20 |
| 4 | razones del voraz no crecientes | Sí | consecuencia de la submodularidad |
| 5 | entregado = mejor entre voraz por razón e individual | Sí | max(20, 7) = 20 |
| 6 | evaluaciones = N'(N'+1)/2 + N' | Sí | 135 con N' = 15 |
| 7 | garantía f(entregado) >= (1/2)(1 - 1/e) f* | Sí | 20 >= 6.3212 |
| 8 | x_i entero >= 0 | Sí |  |
| 9 | x_i = 0 si el nodo no participa | Sí |  |
| 10 | suma de x_i <= B | Sí | suma = 30, B = 30 |
| 11 | utilidad recalculada coincide | Sí | 112.176507 vs 112.176507 |
| 12 | ganancias del reparto no crecientes | Sí | consecuencia de la concavidad |
| 13 | ninguna transferencia de una unidad mejora el reparto | Sí | mejor cambio = 0.00e+00 |
| 14 | no sobra presupuesto que algún nodo aproveche | Sí | sobran 0 unidades |
| 15 | reparto voraz = programación dinámica | Sí | 112.176507 vs 112.176507 |
