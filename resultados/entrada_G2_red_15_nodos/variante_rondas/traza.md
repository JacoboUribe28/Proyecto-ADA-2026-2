# Traza de la variante «T rondas con fallas de probabilidad q» · caso «entrada_G2_red_15_nodos»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

| Dato | Valor |
|---|---|
| Nodos (N), cupo por ronda (k), rondas (T) | 15, 5, 5 |
| Presupuesto total B para las T rondas | 150 — supuesto: B = T x presupuesto por ronda = 5 x 30 = 150 (así el gasto uniforme reproduce el presupuesto por ronda del caso) |
| Rondas y probabilidad de falla | T = 5, q = 0.2 — supuesto: T = 5; q = 0.2 supuesta (el caso no la trae) |
| Fallas | simuladas: en cada ronda cada nodo está caído con probabilidad q = 0.2, independiente de las demás rondas (semilla 36923, supuesta) |
| Presupuesto total de ruido por nodo | supuesto: ceil(B / (2 k)) = 15 unidades por nodo para todo el proyecto (la mitad de lo que recibiría participando en todas las rondas con gasto uniforme) |
| Gasto uniforme | b_t = ⌊B/T⌋ para t < T |
| Gasto concentrado al inicio | b_t = ⌊B (T − t + 1) / S⌋, S = T(T + 1)/2, para t < T |
| Última ronda y arrastre | b_T = B − (b_1 + … + b_(T−1)); se dispone de a_t = b_t + lo no gastado antes (c_(t−1)); lo no gastado c_t = a_t − s_t pasa a la ronda siguiente |
| Cada ronda | elegibles = vivos con presupuesto restante; k_t = min(k, elegibles); selección voraz y reparto voraz de a_t con tope = presupuesto restante |
| Utilidad total (mismas fallas) | uniforme 486.3461; concentrado 471.7843; gana **uniforme** |
| Sin gastar al final | uniforme 0; concentrado 0 |
| Tiempo de las T rondas | uniforme 0.085 ms; concentrado 0.086 ms (mediana de 5) |
| ¿Cumple todo? | Sí |

## A. Fallas y plan de gasto

| Ronda t | Caídos | b_t uniforme | b_t concentrado |
|---|---|---|---|
| 1 | N07, N09, N11, N12 | 30 | 50 |
| 2 | N02, N03, N07, N11 | 30 | 40 |
| 3 | N01, N11, N14 | 30 | 30 |
| 4 | N06, N09 | 30 | 20 |
| 5 | N03 | 30 | 10 |

## B. Política «uniforme»: resumen por ronda

| t | Vivos sin presupuesto | Elegibles | k_t | Elegidos | f (óptimo) | b_t | Entra | a_t | Reparto | s_t | Sale | Utilidad |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | — | 11 | 5 | N04, N15, N14, N13, N06 | 20 (20) | 30 | 0 | 30 | N04=7, N15=5, N14=6, N13=5, N06=7 | 30 | 0 | 99.5821 |
| 2 | — | 11 | 5 | N04, N15, N14, N13, N06 | 20 (20) | 30 | 0 | 30 | N04=7, N15=5, N14=6, N13=5, N06=7 | 30 | 0 | 99.5821 |
| 3 | — | 12 | 5 | N04, N15, N03, N10, N12 | 19 (20) | 30 | 0 | 30 | N04=1, N15=5, N03=6, N10=9, N12=9 | 30 | 0 | 98.7698 |
| 4 | N04, N15 | 11 | 5 | N14, N13, N10, N07, N08 | 19 (19) | 30 | 0 | 30 | N14=3, N13=5, N10=6, N07=7, N08=9 | 30 | 0 | 95.9169 |
| 5 | N04, N10, N13, N14, N15 | 9 | 5 | N06, N09, N12, N02, N01 | 17 (17) | 30 | 0 | 30 | N06=1, N09=8, N12=6, N02=8, N01=7 | 30 | 0 | 92.4951 |

Totales: utilidad 486.3461; cobertura sumada 95 (óptimos por ronda: 96); gastado 150 de 150; sin gastar al final 0.

## C. Política «concentrado»: resumen por ronda

| t | Vivos sin presupuesto | Elegibles | k_t | Elegidos | f (óptimo) | b_t | Entra | a_t | Reparto | s_t | Sale | Utilidad |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | — | 11 | 5 | N04, N15, N14, N13, N06 | 20 (20) | 50 | 0 | 50 | N04=12, N15=9, N14=10, N13=8, N06=11 | 50 | 0 | 122.6921 |
| 2 | — | 11 | 5 | N04, N15, N14, N13, N06 | 20 (20) | 40 | 0 | 40 | N04=3, N15=6, N14=5, N13=7, N06=4 | 25 | 15 | 88.3426 |
| 3 | N04, N06, N13, N15 | 8 | 5 | N10, N09, N03, N12, N08 | 18 (18) | 30 | 15 | 45 | N10=11, N09=8, N03=7, N12=10, N08=9 | 45 | 0 | 124.1909 |
| 4 | N04, N13, N14, N15 | 9 | 5 | N10, N03, N12, N08, N07 | 17 (18) | 20 | 0 | 20 | N10=4, N03=4, N12=5, N08=4, N07=3 | 20 | 0 | 85.1437 |
| 5 | N04, N06, N10, N12, N13, N14, N15 | 7 | 5 | N09, N08, N02, N01, N11 | 16 (16) | 10 | 0 | 10 | N09=2, N08=2, N02=2, N01=2, N11=2 | 10 | 0 | 51.4151 |

Totales: utilidad 471.7843; cobertura sumada 91 (óptimos por ronda: 92); gastado 150 de 150; sin gastar al final 0.

## D. Comparación con muchas trayectorias de fallas (Monte Carlo)

Para cada q se sortean 200 trayectorias de fallas (semillas 37923 a 38122); en cada una las dos políticas ven las mismas fallas.

| q | Utilidad media uniforme | Utilidad media concentrado | Gana uniforme | Gana concentrado | Empates | Sin gastar medio (unif. / conc.) |
|---|---|---|---|---|---|---|
| 0.0 | 487.5693 | 472.1407 | 200 | 0 | 0 | 0.00 / 0.00 |
| 0.1 | 483.1596 | 465.0921 | 196 | 4 | 0 | 0.12 / 0.00 |
| 0.2 | 481.1239 | 461.4635 | 198 | 2 | 0 | 0.08 / 0.00 |
| 0.3 | 479.6523 | 457.9276 | 194 | 6 | 0 | 0.74 / 0.01 |
| 0.4 | 476.8811 | 451.2934 | 197 | 3 | 0 | 0.86 / 0.03 |
| 0.5 | 466.8182 | 440.2105 | 193 | 7 | 0 | 1.22 / 0.08 |

## E. Detalle de cada ronda

### Uniforme · ronda 1

Elegibles (11): N01, N02, N03, N04, N05, N06, N08, N10, N13, N14, N15. Cupo k_t = 5. Disponible a_t = 30 + 0 = 30.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N04 | 7 | K01, K02, K06, K09, K12, K13, K14 | 7 | N06 (7) |
| 2 | N15 | 6 | K03, K08, K10, K16, K17, K19 | 13 | N13 (6) |
| 3 | N14 | 4 | K04, K07, K11, K15 | 17 | N03 (3) |
| 4 | N13 | 2 | K05, K20 | 19 | N03 (1) |
| 5 | N06 | 1 | K18 | 20 | N05 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N04 | 8.3178 | 1 | 15 |
| 2 | N06 | 7.6939 | 1 | 15 |
| 3 | N14 | 7.0008 | 1 | 15 |
| 4 | N15 | 6.5849 | 1 | 15 |
| 5 | N13 | 5.7531 | 1 | 15 |
| 6 | N04 | 4.8656 | 2 | 15 |
| 7 | N06 | 4.5007 | 2 | 15 |
| 8 | N14 | 4.0952 | 2 | 15 |
| 9 | N15 | 3.8519 | 2 | 15 |
| 10 | N04 | 3.4522 | 3 | 15 |
| 11 | N13 | 3.3654 | 2 | 15 |
| 12 | N06 | 3.1933 | 3 | 15 |
| 13 | N14 | 2.9056 | 3 | 15 |
| 14 | N15 | 2.7330 | 3 | 15 |
| 15 | N04 | 2.6777 | 4 | 15 |
| 16 | N06 | 2.4769 | 4 | 15 |
| 17 | N13 | 2.3878 | 3 | 15 |
| 18 | N14 | 2.2537 | 4 | 15 |
| 19 | N04 | 2.1879 | 5 | 15 |
| 20 | N15 | 2.1199 | 4 | 15 |
| 21 | N06 | 2.0238 | 5 | 15 |
| 22 | N13 | 1.8521 | 4 | 15 |
| 23 | N04 | 1.8498 | 6 | 15 |
| 24 | N14 | 1.8414 | 5 | 15 |
| 25 | N15 | 1.7321 | 5 | 15 |
| 26 | N06 | 1.7111 | 6 | 15 |
| 27 | N04 | 1.6024 | 7 | 15 |
| 28 | N14 | 1.5569 | 6 | 15 |
| 29 | N13 | 1.5133 | 5 | 15 |
| 30 | N06 | 1.4822 | 7 | 15 |

### Uniforme · ronda 2

Elegibles (11): N01, N04, N05, N06, N08, N09, N10, N12, N13, N14, N15. Cupo k_t = 5. Disponible a_t = 30 + 0 = 30.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N04 | 7 | K01, K02, K06, K09, K12, K13, K14 | 7 | N06 (7) |
| 2 | N15 | 6 | K03, K08, K10, K16, K17, K19 | 13 | N13 (6) |
| 3 | N14 | 4 | K04, K07, K11, K15 | 17 | N05 (3) |
| 4 | N13 | 2 | K05, K20 | 19 | N05 (1) |
| 5 | N06 | 1 | K18 | 20 | N05 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N04 | 8.3178 | 1 | 8 |
| 2 | N06 | 7.6939 | 1 | 8 |
| 3 | N14 | 7.0008 | 1 | 9 |
| 4 | N15 | 6.5849 | 1 | 10 |
| 5 | N13 | 5.7531 | 1 | 10 |
| 6 | N04 | 4.8656 | 2 | 8 |
| 7 | N06 | 4.5007 | 2 | 8 |
| 8 | N14 | 4.0952 | 2 | 9 |
| 9 | N15 | 3.8519 | 2 | 10 |
| 10 | N04 | 3.4522 | 3 | 8 |
| 11 | N13 | 3.3654 | 2 | 10 |
| 12 | N06 | 3.1933 | 3 | 8 |
| 13 | N14 | 2.9056 | 3 | 9 |
| 14 | N15 | 2.7330 | 3 | 10 |
| 15 | N04 | 2.6777 | 4 | 8 |
| 16 | N06 | 2.4769 | 4 | 8 |
| 17 | N13 | 2.3878 | 3 | 10 |
| 18 | N14 | 2.2537 | 4 | 9 |
| 19 | N04 | 2.1879 | 5 | 8 |
| 20 | N15 | 2.1199 | 4 | 10 |
| 21 | N06 | 2.0238 | 5 | 8 |
| 22 | N13 | 1.8521 | 4 | 10 |
| 23 | N04 | 1.8498 | 6 | 8 |
| 24 | N14 | 1.8414 | 5 | 9 |
| 25 | N15 | 1.7321 | 5 | 10 |
| 26 | N06 | 1.7111 | 6 | 8 |
| 27 | N04 | 1.6024 | 7 | 8 |
| 28 | N14 | 1.5569 | 6 | 9 |
| 29 | N13 | 1.5133 | 5 | 10 |
| 30 | N06 | 1.4822 | 7 | 8 |

### Uniforme · ronda 3

Elegibles (12): N02, N03, N04, N05, N06, N07, N08, N09, N10, N12, N13, N15. Cupo k_t = 5. Disponible a_t = 30 + 0 = 30.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N04 | 7 | K01, K02, K06, K09, K12, K13, K14 | 7 | N06 (7) |
| 2 | N15 | 6 | K03, K08, K10, K16, K17, K19 | 13 | N13 (6) |
| 3 | N03 | 3 | K05, K11, K15 | 16 | N05 (3) |
| 4 | N10 | 2 | K07, K20 | 18 | N05 (1) |
| 5 | N12 | 1 | K04 | 19 | N05 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N10 | 8.5950 | 1 | 15 |
| 2 | N04 | 8.3178 | 1 | 1 |
| 3 | N12 | 8.1791 | 1 | 15 |
| 4 | N15 | 6.5849 | 1 | 5 |
| 5 | N03 | 6.3076 | 1 | 15 |
| 6 | N10 | 5.0278 | 2 | 15 |
| 7 | N12 | 4.7845 | 2 | 15 |
| 8 | N15 | 3.8519 | 2 | 5 |
| 9 | N03 | 3.6897 | 2 | 15 |
| 10 | N10 | 3.5673 | 3 | 15 |
| 11 | N12 | 3.3946 | 3 | 15 |
| 12 | N10 | 2.7670 | 4 | 15 |
| 13 | N15 | 2.7330 | 3 | 5 |
| 14 | N12 | 2.6331 | 4 | 15 |
| 15 | N03 | 2.6179 | 3 | 15 |
| 16 | N10 | 2.2608 | 5 | 15 |
| 17 | N12 | 2.1514 | 5 | 15 |
| 18 | N15 | 2.1199 | 4 | 5 |
| 19 | N03 | 2.0306 | 4 | 15 |
| 20 | N10 | 1.9115 | 6 | 15 |
| 21 | N12 | 1.8190 | 6 | 15 |
| 22 | N15 | 1.7321 | 5 | 5 |
| 23 | N03 | 1.6591 | 5 | 15 |
| 24 | N10 | 1.6558 | 7 | 15 |
| 25 | N12 | 1.5757 | 7 | 15 |
| 26 | N10 | 1.4605 | 8 | 15 |
| 27 | N03 | 1.4028 | 6 | 15 |
| 28 | N12 | 1.3898 | 8 | 15 |
| 29 | N10 | 1.3065 | 9 | 15 |
| 30 | N12 | 1.2433 | 9 | 15 |

### Uniforme · ronda 4

Elegibles (11): N01, N02, N03, N05, N07, N08, N10, N11, N12, N13, N14. Cupo k_t = 5. Disponible a_t = 30 + 0 = 30.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N14 | 7 | K04, K07, K09, K11, K13, K15, K17 | 7 | N13 (7) |
| 2 | N13 | 7 | K03, K05, K08, K10, K12, K16, K20 | 14 | N08 (4) |
| 3 | N10 | 2 | K01, K02 | 16 | N03 (2) |
| 4 | N07 | 2 | K06, K19 | 18 | N03 (1) |
| 5 | N08 | 1 | K14 | 19 | N05 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N10 | 8.5950 | 1 | 6 |
| 2 | N08 | 7.3474 | 1 | 15 |
| 3 | N14 | 7.0008 | 1 | 3 |
| 4 | N07 | 6.1690 | 1 | 15 |
| 5 | N13 | 5.7531 | 1 | 5 |
| 6 | N10 | 5.0278 | 2 | 6 |
| 7 | N08 | 4.2979 | 2 | 15 |
| 8 | N14 | 4.0952 | 2 | 3 |
| 9 | N07 | 3.6086 | 2 | 15 |
| 10 | N10 | 3.5673 | 3 | 6 |
| 11 | N13 | 3.3654 | 2 | 5 |
| 12 | N08 | 3.0494 | 3 | 15 |
| 13 | N14 | 2.9056 | 3 | 3 |
| 14 | N10 | 2.7670 | 4 | 6 |
| 15 | N07 | 2.5604 | 3 | 15 |
| 16 | N13 | 2.3878 | 3 | 5 |
| 17 | N08 | 2.3653 | 4 | 15 |
| 18 | N10 | 2.2608 | 5 | 6 |
| 19 | N07 | 1.9860 | 4 | 15 |
| 20 | N08 | 1.9326 | 5 | 15 |
| 21 | N10 | 1.9115 | 6 | 6 |
| 22 | N13 | 1.8521 | 4 | 5 |
| 23 | N08 | 1.6340 | 6 | 15 |
| 24 | N07 | 1.6227 | 5 | 15 |
| 25 | N13 | 1.5133 | 5 | 5 |
| 26 | N08 | 1.4154 | 7 | 15 |
| 27 | N07 | 1.3719 | 6 | 15 |
| 28 | N08 | 1.2485 | 8 | 15 |
| 29 | N07 | 1.1884 | 7 | 15 |
| 30 | N08 | 1.1168 | 9 | 15 |

### Uniforme · ronda 5

Elegibles (9): N01, N02, N05, N06, N07, N08, N09, N11, N12. Cupo k_t = 5. Disponible a_t = 30 + 0 = 30.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N06 | 7 | K01, K02, K06, K10, K12, K15, K18 | 7 | N09 (6) |
| 2 | N09 | 4 | K03, K13, K14, K20 | 11 | N05 (3) |
| 3 | N12 | 2 | K04, K05 | 13 | N01 (2) |
| 4 | N02 | 2 | K08, K11 | 15 | N01 (2) |
| 5 | N01 | 2 | K09, K16 | 17 | N05 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N12 | 8.1791 | 1 | 6 |
| 2 | N06 | 7.6939 | 1 | 1 |
| 3 | N02 | 7.0701 | 1 | 15 |
| 4 | N09 | 6.8622 | 1 | 15 |
| 5 | N01 | 5.8918 | 1 | 15 |
| 6 | N12 | 4.7845 | 2 | 6 |
| 7 | N02 | 4.1357 | 2 | 15 |
| 8 | N09 | 4.0141 | 2 | 15 |
| 9 | N01 | 3.4465 | 2 | 15 |
| 10 | N12 | 3.3946 | 3 | 6 |
| 11 | N02 | 2.9344 | 3 | 15 |
| 12 | N09 | 2.8481 | 3 | 15 |
| 13 | N12 | 2.6331 | 4 | 6 |
| 14 | N01 | 2.4453 | 3 | 15 |
| 15 | N02 | 2.2761 | 4 | 15 |
| 16 | N09 | 2.2091 | 4 | 15 |
| 17 | N12 | 2.1514 | 5 | 6 |
| 18 | N01 | 1.8967 | 4 | 15 |
| 19 | N02 | 1.8597 | 5 | 15 |
| 20 | N12 | 1.8190 | 6 | 6 |
| 21 | N09 | 1.8050 | 5 | 15 |
| 22 | N02 | 1.5723 | 6 | 15 |
| 23 | N01 | 1.5497 | 5 | 15 |
| 24 | N09 | 1.5261 | 6 | 15 |
| 25 | N02 | 1.3620 | 7 | 15 |
| 26 | N09 | 1.3220 | 7 | 15 |
| 27 | N01 | 1.3103 | 6 | 15 |
| 28 | N02 | 1.2014 | 8 | 15 |
| 29 | N09 | 1.1661 | 8 | 15 |
| 30 | N01 | 1.1350 | 7 | 15 |

### Concentrado · ronda 1

Elegibles (11): N01, N02, N03, N04, N05, N06, N08, N10, N13, N14, N15. Cupo k_t = 5. Disponible a_t = 50 + 0 = 50.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N04 | 7 | K01, K02, K06, K09, K12, K13, K14 | 7 | N06 (7) |
| 2 | N15 | 6 | K03, K08, K10, K16, K17, K19 | 13 | N13 (6) |
| 3 | N14 | 4 | K04, K07, K11, K15 | 17 | N03 (3) |
| 4 | N13 | 2 | K05, K20 | 19 | N03 (1) |
| 5 | N06 | 1 | K18 | 20 | N05 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N04 | 8.3178 | 1 | 15 |
| 2 | N06 | 7.6939 | 1 | 15 |
| 3 | N14 | 7.0008 | 1 | 15 |
| 4 | N15 | 6.5849 | 1 | 15 |
| 5 | N13 | 5.7531 | 1 | 15 |
| 6 | N04 | 4.8656 | 2 | 15 |
| 7 | N06 | 4.5007 | 2 | 15 |
| 8 | N14 | 4.0952 | 2 | 15 |
| 9 | N15 | 3.8519 | 2 | 15 |
| 10 | N04 | 3.4522 | 3 | 15 |
| 11 | N13 | 3.3654 | 2 | 15 |
| 12 | N06 | 3.1933 | 3 | 15 |
| 13 | N14 | 2.9056 | 3 | 15 |
| 14 | N15 | 2.7330 | 3 | 15 |
| 15 | N04 | 2.6777 | 4 | 15 |
| 16 | N06 | 2.4769 | 4 | 15 |
| 17 | N13 | 2.3878 | 3 | 15 |
| 18 | N14 | 2.2537 | 4 | 15 |
| 19 | N04 | 2.1879 | 5 | 15 |
| 20 | N15 | 2.1199 | 4 | 15 |
| 21 | N06 | 2.0238 | 5 | 15 |
| 22 | N13 | 1.8521 | 4 | 15 |
| 23 | N04 | 1.8498 | 6 | 15 |
| 24 | N14 | 1.8414 | 5 | 15 |
| 25 | N15 | 1.7321 | 5 | 15 |
| 26 | N06 | 1.7111 | 6 | 15 |
| 27 | N04 | 1.6024 | 7 | 15 |
| 28 | N14 | 1.5569 | 6 | 15 |
| 29 | N13 | 1.5133 | 5 | 15 |
| 30 | N06 | 1.4822 | 7 | 15 |
| 31 | N15 | 1.4644 | 6 | 15 |
| 32 | N04 | 1.4134 | 8 | 15 |
| 33 | N14 | 1.3487 | 7 | 15 |
| 34 | N06 | 1.3074 | 8 | 15 |
| 35 | N13 | 1.2795 | 6 | 15 |
| 36 | N15 | 1.2685 | 7 | 15 |
| 37 | N04 | 1.2643 | 9 | 15 |
| 38 | N14 | 1.1896 | 8 | 15 |
| 39 | N06 | 1.1695 | 9 | 15 |
| 40 | N04 | 1.1437 | 10 | 15 |
| 41 | N15 | 1.1189 | 8 | 15 |
| 42 | N13 | 1.1083 | 7 | 15 |
| 43 | N14 | 1.0641 | 9 | 15 |
| 44 | N06 | 1.0579 | 10 | 15 |
| 45 | N04 | 1.0441 | 11 | 15 |
| 46 | N15 | 1.0009 | 9 | 15 |
| 47 | N13 | 0.9776 | 8 | 15 |
| 48 | N06 | 0.9658 | 11 | 15 |
| 49 | N14 | 0.9626 | 10 | 15 |
| 50 | N04 | 0.9605 | 12 | 15 |

### Concentrado · ronda 2

Elegibles (11): N01, N04, N05, N06, N08, N09, N10, N12, N13, N14, N15. Cupo k_t = 5. Disponible a_t = 40 + 0 = 40.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N04 | 7 | K01, K02, K06, K09, K12, K13, K14 | 7 | N06 (7) |
| 2 | N15 | 6 | K03, K08, K10, K16, K17, K19 | 13 | N13 (6) |
| 3 | N14 | 4 | K04, K07, K11, K15 | 17 | N05 (3) |
| 4 | N13 | 2 | K05, K20 | 19 | N05 (1) |
| 5 | N06 | 1 | K18 | 20 | N05 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N04 | 8.3178 | 1 | 3 |
| 2 | N06 | 7.6939 | 1 | 4 |
| 3 | N14 | 7.0008 | 1 | 5 |
| 4 | N15 | 6.5849 | 1 | 6 |
| 5 | N13 | 5.7531 | 1 | 7 |
| 6 | N04 | 4.8656 | 2 | 3 |
| 7 | N06 | 4.5007 | 2 | 4 |
| 8 | N14 | 4.0952 | 2 | 5 |
| 9 | N15 | 3.8519 | 2 | 6 |
| 10 | N04 | 3.4522 | 3 | 3 |
| 11 | N13 | 3.3654 | 2 | 7 |
| 12 | N06 | 3.1933 | 3 | 4 |
| 13 | N14 | 2.9056 | 3 | 5 |
| 14 | N15 | 2.7330 | 3 | 6 |
| 15 | N06 | 2.4769 | 4 | 4 |
| 16 | N13 | 2.3878 | 3 | 7 |
| 17 | N14 | 2.2537 | 4 | 5 |
| 18 | N15 | 2.1199 | 4 | 6 |
| 19 | N13 | 1.8521 | 4 | 7 |
| 20 | N14 | 1.8414 | 5 | 5 |
| 21 | N15 | 1.7321 | 5 | 6 |
| 22 | N13 | 1.5133 | 5 | 7 |
| 23 | N15 | 1.4644 | 6 | 6 |
| 24 | N13 | 1.2795 | 6 | 7 |
| 25 | N13 | 1.1083 | 7 | 7 |

### Concentrado · ronda 3

Elegibles (8): N02, N03, N05, N07, N08, N09, N10, N12. Cupo k_t = 5. Disponible a_t = 30 + 15 = 45.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N10 | 6 | K01, K02, K07, K09, K10, K20 | 6 | N03 (6) |
| 2 | N09 | 5 | K03, K06, K13, K14, K15 | 11 | N03 (5) |
| 3 | N03 | 4 | K05, K11, K17, K19 | 15 | N12 (3) |
| 4 | N12 | 2 | K04, K12 | 17 | N02 (1) |
| 5 | N08 | 1 | K16 | 18 | N02 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N10 | 8.5950 | 1 | 15 |
| 2 | N12 | 8.1791 | 1 | 15 |
| 3 | N08 | 7.3474 | 1 | 15 |
| 4 | N09 | 6.8622 | 1 | 15 |
| 5 | N03 | 6.3076 | 1 | 15 |
| 6 | N10 | 5.0278 | 2 | 15 |
| 7 | N12 | 4.7845 | 2 | 15 |
| 8 | N08 | 4.2979 | 2 | 15 |
| 9 | N09 | 4.0141 | 2 | 15 |
| 10 | N03 | 3.6897 | 2 | 15 |
| 11 | N10 | 3.5673 | 3 | 15 |
| 12 | N12 | 3.3946 | 3 | 15 |
| 13 | N08 | 3.0494 | 3 | 15 |
| 14 | N09 | 2.8481 | 3 | 15 |
| 15 | N10 | 2.7670 | 4 | 15 |
| 16 | N12 | 2.6331 | 4 | 15 |
| 17 | N03 | 2.6179 | 3 | 15 |
| 18 | N08 | 2.3653 | 4 | 15 |
| 19 | N10 | 2.2608 | 5 | 15 |
| 20 | N09 | 2.2091 | 4 | 15 |
| 21 | N12 | 2.1514 | 5 | 15 |
| 22 | N03 | 2.0306 | 4 | 15 |
| 23 | N08 | 1.9326 | 5 | 15 |
| 24 | N10 | 1.9115 | 6 | 15 |
| 25 | N12 | 1.8190 | 6 | 15 |
| 26 | N09 | 1.8050 | 5 | 15 |
| 27 | N03 | 1.6591 | 5 | 15 |
| 28 | N10 | 1.6558 | 7 | 15 |
| 29 | N08 | 1.6340 | 6 | 15 |
| 30 | N12 | 1.5757 | 7 | 15 |
| 31 | N09 | 1.5261 | 6 | 15 |
| 32 | N10 | 1.4605 | 8 | 15 |
| 33 | N08 | 1.4154 | 7 | 15 |
| 34 | N03 | 1.4028 | 6 | 15 |
| 35 | N12 | 1.3898 | 8 | 15 |
| 36 | N09 | 1.3220 | 7 | 15 |
| 37 | N10 | 1.3065 | 9 | 15 |
| 38 | N08 | 1.2485 | 8 | 15 |
| 39 | N12 | 1.2433 | 9 | 15 |
| 40 | N03 | 1.2151 | 7 | 15 |
| 41 | N10 | 1.1818 | 10 | 15 |
| 42 | N09 | 1.1661 | 8 | 15 |
| 43 | N12 | 1.1247 | 10 | 15 |
| 44 | N08 | 1.1168 | 9 | 15 |
| 45 | N10 | 1.0789 | 11 | 15 |

### Concentrado · ronda 4

Elegibles (9): N01, N02, N03, N05, N07, N08, N10, N11, N12. Cupo k_t = 5. Disponible a_t = 20 + 0 = 20.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N10 | 6 | K01, K02, K07, K09, K10, K20 | 6 | N03 (6) |
| 2 | N03 | 5 | K05, K11, K15, K17, K19 | 11 | N05 (4) |
| 3 | N12 | 2 | K04, K12 | 13 | N01 (2) |
| 4 | N08 | 2 | K14, K16 | 15 | N05 (2) |
| 5 | N07 | 2 | K03, K06 | 17 | N05 (2) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N10 | 8.5950 | 1 | 4 |
| 2 | N12 | 8.1791 | 1 | 5 |
| 3 | N08 | 7.3474 | 1 | 6 |
| 4 | N03 | 6.3076 | 1 | 8 |
| 5 | N07 | 6.1690 | 1 | 15 |
| 6 | N10 | 5.0278 | 2 | 4 |
| 7 | N12 | 4.7845 | 2 | 5 |
| 8 | N08 | 4.2979 | 2 | 6 |
| 9 | N03 | 3.6897 | 2 | 8 |
| 10 | N07 | 3.6086 | 2 | 15 |
| 11 | N10 | 3.5673 | 3 | 4 |
| 12 | N12 | 3.3946 | 3 | 5 |
| 13 | N08 | 3.0494 | 3 | 6 |
| 14 | N10 | 2.7670 | 4 | 4 |
| 15 | N12 | 2.6331 | 4 | 5 |
| 16 | N03 | 2.6179 | 3 | 8 |
| 17 | N07 | 2.5604 | 3 | 15 |
| 18 | N08 | 2.3653 | 4 | 6 |
| 19 | N12 | 2.1514 | 5 | 5 |
| 20 | N03 | 2.0306 | 4 | 8 |

### Concentrado · ronda 5

Elegibles (7): N01, N02, N05, N07, N08, N09, N11. Cupo k_t = 5. Disponible a_t = 10 + 0 = 10.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N09 | 6 | K03, K06, K13, K14, K15, K20 | 6 | N05 (5) |
| 2 | N08 | 3 | K02, K05, K16 | 9 | N01 (3) |
| 3 | N02 | 3 | K01, K08, K11 | 12 | N05 (3) |
| 4 | N01 | 2 | K09, K12 | 14 | N05 (2) |
| 5 | N11 | 2 | K10, K18 | 16 | N05 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | N08 | 7.3474 | 1 | 2 |
| 2 | N02 | 7.0701 | 1 | 15 |
| 3 | N09 | 6.8622 | 1 | 7 |
| 4 | N01 | 5.8918 | 1 | 15 |
| 5 | N11 | 5.2679 | 1 | 15 |
| 6 | N08 | 4.2979 | 2 | 2 |
| 7 | N02 | 4.1357 | 2 | 15 |
| 8 | N09 | 4.0141 | 2 | 7 |
| 9 | N01 | 3.4465 | 2 | 15 |
| 10 | N11 | 3.0815 | 2 | 15 |

## F. ¿Se cumplen las restricciones?

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | [uniforme] \|A\| = k (en cada ronda) | Sí | 5 de 5 rondas |
| 2 | [uniforme] nodos de A válidos, sin repetir y elegibles (en cada ronda) | Sí | 5 de 5 rondas |
| 3 | [uniforme] f(A) de la traza = f(A) recalculada (en cada ronda) | Sí | 5 de 5 rondas |
| 4 | [uniforme] ganancias de la selección no crecientes (en cada ronda) | Sí | 5 de 5 rondas |
| 5 | [uniforme] garantía f(voraz) >= (1 - 1/e) f(óptimo) (en cada ronda) | Sí | 5 de 5 rondas |
| 6 | [uniforme] k_t = min(k, \|E_t\|) (en cada ronda) | Sí | 5 de 5 rondas |
| 7 | [uniforme] x_i entero >= 0 (en cada ronda) | Sí | 5 de 5 rondas |
| 8 | [uniforme] x_i = 0 si el nodo no participa (en cada ronda) | Sí | 5 de 5 rondas |
| 9 | [uniforme] suma de x_i <= B (en cada ronda) | Sí | 5 de 5 rondas |
| 10 | [uniforme] x_i <= tope de la ronda (presupuesto restante R_i(t)) (en cada ronda) | Sí | 5 de 5 rondas |
| 11 | [uniforme] utilidad recalculada coincide (en cada ronda) | Sí | 5 de 5 rondas |
| 12 | [uniforme] ganancias del reparto no crecientes (en cada ronda) | Sí | 5 de 5 rondas |
| 13 | [uniforme] ninguna transferencia de una unidad mejora el reparto (en cada ronda) | Sí | 5 de 5 rondas |
| 14 | [uniforme] no sobra presupuesto que algún nodo aproveche (en cada ronda) | Sí | 5 de 5 rondas |
| 15 | [uniforme] reparto voraz = programación dinámica (con topes) (en cada ronda) | Sí | 5 de 5 rondas |
| 16 | [uniforme] ningún caído participa (en cada ronda) | Sí | 5 de 5 rondas |
| 17 | [uniforme] plan de gasto según la política y con suma B | Sí | plan = [30, 30, 30, 30, 30], B = 150 |
| 18 | [uniforme] arrastre: a_t = b_t + c_(t-1) y c_t = a_t - s_t >= 0 | Sí |  |
| 19 | [uniforme] gastado + sin gastar al final = B | Sí | 150 + 0 = 150 |
| 20 | [uniforme] ningún nodo gasta más que su presupuesto total | Sí |  |
| 21 | [uniforme] presupuesto restante = total - gastado, y >= 0 | Sí |  |
| 22 | [concentrado] \|A\| = k (en cada ronda) | Sí | 5 de 5 rondas |
| 23 | [concentrado] nodos de A válidos, sin repetir y elegibles (en cada ronda) | Sí | 5 de 5 rondas |
| 24 | [concentrado] f(A) de la traza = f(A) recalculada (en cada ronda) | Sí | 5 de 5 rondas |
| 25 | [concentrado] ganancias de la selección no crecientes (en cada ronda) | Sí | 5 de 5 rondas |
| 26 | [concentrado] garantía f(voraz) >= (1 - 1/e) f(óptimo) (en cada ronda) | Sí | 5 de 5 rondas |
| 27 | [concentrado] k_t = min(k, \|E_t\|) (en cada ronda) | Sí | 5 de 5 rondas |
| 28 | [concentrado] x_i entero >= 0 (en cada ronda) | Sí | 5 de 5 rondas |
| 29 | [concentrado] x_i = 0 si el nodo no participa (en cada ronda) | Sí | 5 de 5 rondas |
| 30 | [concentrado] suma de x_i <= B (en cada ronda) | Sí | 5 de 5 rondas |
| 31 | [concentrado] x_i <= tope de la ronda (presupuesto restante R_i(t)) (en cada ronda) | Sí | 5 de 5 rondas |
| 32 | [concentrado] utilidad recalculada coincide (en cada ronda) | Sí | 5 de 5 rondas |
| 33 | [concentrado] ganancias del reparto no crecientes (en cada ronda) | Sí | 5 de 5 rondas |
| 34 | [concentrado] ninguna transferencia de una unidad mejora el reparto (en cada ronda) | Sí | 5 de 5 rondas |
| 35 | [concentrado] no sobra presupuesto que algún nodo aproveche (en cada ronda) | Sí | 5 de 5 rondas |
| 36 | [concentrado] reparto voraz = programación dinámica (con topes) (en cada ronda) | Sí | 5 de 5 rondas |
| 37 | [concentrado] ningún caído participa (en cada ronda) | Sí | 5 de 5 rondas |
| 38 | [concentrado] plan de gasto según la política y con suma B | Sí | plan = [50, 40, 30, 20, 10], B = 150 |
| 39 | [concentrado] arrastre: a_t = b_t + c_(t-1) y c_t = a_t - s_t >= 0 | Sí |  |
| 40 | [concentrado] gastado + sin gastar al final = B | Sí | 150 + 0 = 150 |
| 41 | [concentrado] ningún nodo gasta más que su presupuesto total | Sí |  |
| 42 | [concentrado] presupuesto restante = total - gastado, y >= 0 | Sí |  |
| 43 | las fallas salen de la semilla (mismas en las dos políticas) | Sí | semilla 36923 |
