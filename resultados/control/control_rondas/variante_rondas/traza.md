# Traza de la variante «T rondas con fallas de probabilidad q» · caso «control_rondas»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

*Control de la variante 2 (T rondas con fallas de probabilidad q). Cuatro nodos en anillo de categorías (cada uno cubre 2 de 4), k = 2, T = 4, B = 20 para todo el proyecto, presupuesto total de 5 unidades por nodo, q = 0.3 y semilla 36923. Plan uniforme 5-5-5-5 y concentrado 8-6-4-2. Las fallas de la semilla dejan a un solo nodo vivo en la ronda 3, así que se ve el arrastre: en el uniforme pasan 4 unidades de la ronda 3 a la 4; en el concentrado pasa 1 de la 2 a la 3 y 5 de la 3 a la 4. Con esta trayectoria gana el uniforme (80 contra 77). En promedio, con 200 trayectorias por q, el uniforme rinde más sin fallas (83 contra 81), con q = 0.1 quedan casi empatados y desde q = 0.2 rinde más el concentrado, porque con los presupuestos justos (4 x 5 = B) lo que se arrastra hasta el final puede quedar sin gastar.*

| Dato | Valor |
|---|---|
| Nodos (N), cupo por ronda (k), rondas (T) | 4, 2, 4 |
| Presupuesto total B para las T rondas | 20 — dado en el archivo de entrada (presupuesto_total_rondas_B) |
| Rondas y probabilidad de falla | T = 4, q = 0.3 — dado en el archivo de entrada |
| Fallas | simuladas: en cada ronda cada nodo está caído con probabilidad q = 0.3, independiente de las demás rondas (semilla 36923) |
| Presupuesto total de ruido por nodo | dado en el archivo de entrada (presupuesto_ruido_total_por_nodo), igual para todos los nodos |
| Gasto uniforme | b_t = ⌊B/T⌋ para t < T |
| Gasto concentrado al inicio | b_t = ⌊B (T − t + 1) / S⌋, S = T(T + 1)/2, para t < T |
| Última ronda y arrastre | b_T = B − (b_1 + … + b_(T−1)); se dispone de a_t = b_t + lo no gastado antes (c_(t−1)); lo no gastado c_t = a_t − s_t pasa a la ronda siguiente |
| Cada ronda | elegibles = vivos con presupuesto restante; k_t = min(k, elegibles); selección voraz y reparto voraz de a_t con tope = presupuesto restante |
| Utilidad total (mismas fallas) | uniforme 80.0000; concentrado 77.0000; gana **uniforme** |
| Sin gastar al final | uniforme 0; concentrado 0 |
| Tiempo de las T rondas | uniforme 0.020 ms; concentrado 0.018 ms (mediana de 5) |
| ¿Cumple todo? | Sí |

## A. Fallas y plan de gasto

| Ronda t | Caídos | b_t uniforme | b_t concentrado |
|---|---|---|---|
| 1 | — | 5 | 8 |
| 2 | R3, R4 | 5 | 6 |
| 3 | R1, R3, R4 | 5 | 4 |
| 4 | — | 5 | 2 |

## B. Política «uniforme»: resumen por ronda

| t | Vivos sin presupuesto | Elegibles | k_t | Elegidos | f (óptimo) | b_t | Entra | a_t | Reparto | s_t | Sale | Utilidad |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | — | 4 | 2 | R1, R3 | 4 (4) | 5 | 0 | 5 | R1=4, R3=1 | 5 | 0 | 22.0000 |
| 2 | — | 2 | 2 | R1, R2 | 3 (3) | 5 | 0 | 5 | R1=1, R2=4 | 5 | 0 | 21.0000 |
| 3 | — | 1 | 1 | R2 | 2 (2) | 5 | 0 | 5 | R2=1 | 1 | 4 | 5.0000 |
| 4 | R1, R2 | 2 | 2 | R3, R4 | 3 (3) | 5 | 4 | 9 | R3=4, R4=5 | 9 | 0 | 32.0000 |

Totales: utilidad 80.0000; cobertura sumada 12 (óptimos por ronda: 12); gastado 20 de 20; sin gastar al final 0.

## C. Política «concentrado»: resumen por ronda

| t | Vivos sin presupuesto | Elegibles | k_t | Elegidos | f (óptimo) | b_t | Entra | a_t | Reparto | s_t | Sale | Utilidad |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | — | 4 | 2 | R1, R3 | 4 (4) | 8 | 0 | 8 | R1=5, R3=3 | 8 | 0 | 33.0000 |
| 2 | R1 | 1 | 1 | R2 | 2 (2) | 6 | 0 | 6 | R2=5 | 5 | 1 | 19.0000 |
| 3 | R2 | 0 | 0 | — | 0 (0) | 4 | 1 | 5 | — | 0 | 5 | 0.0000 |
| 4 | R1, R2 | 2 | 2 | R3, R4 | 3 (3) | 2 | 5 | 7 | R3=2, R4=5 | 7 | 0 | 25.0000 |

Totales: utilidad 77.0000; cobertura sumada 9 (óptimos por ronda: 9); gastado 20 de 20; sin gastar al final 0.

## D. Comparación con muchas trayectorias de fallas (Monte Carlo)

Para cada q se sortean 200 trayectorias de fallas (semillas 37923 a 38122); en cada una las dos políticas ven las mismas fallas.

| q | Utilidad media uniforme | Utilidad media concentrado | Gana uniforme | Gana concentrado | Empates | Sin gastar medio (unif. / conc.) |
|---|---|---|---|---|---|---|
| 0.0 | 83.0000 | 81.0000 | 200 | 0 | 0 | 0.00 / 0.00 |
| 0.1 | 80.2600 | 80.3000 | 125 | 58 | 17 | 0.47 / 0.13 |
| 0.2 | 77.6650 | 78.5650 | 96 | 90 | 14 | 1.09 / 0.52 |
| 0.3 | 75.6500 | 76.7500 | 92 | 91 | 17 | 1.53 / 0.80 |
| 0.4 | 71.2250 | 73.5550 | 76 | 101 | 23 | 2.52 / 1.43 |
| 0.5 | 66.7250 | 69.4050 | 58 | 95 | 47 | 3.42 / 2.26 |

## E. Detalle de cada ronda

### Uniforme · ronda 1

Elegibles (4): R1, R2, R3, R4. Cupo k_t = 2. Disponible a_t = 5 + 0 = 5.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | R1 | 2 | 0, 1 | 2 | R2 (2) |
| 2 | R3 | 2 | 2, 3 | 4 | R2 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | R1 | 5.0000 | 1 | 5 |
| 2 | R1 | 5.0000 | 2 | 5 |
| 3 | R1 | 4.0000 | 3 | 5 |
| 4 | R1 | 4.0000 | 4 | 5 |
| 5 | R3 | 4.0000 | 1 | 5 |

### Uniforme · ronda 2

Elegibles (2): R1, R2. Cupo k_t = 2. Disponible a_t = 5 + 0 = 5.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | R1 | 2 | 0, 1 | 2 | R2 (2) |
| 2 | R2 | 1 | 2 | 3 | — |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | R1 | 5.0000 | 1 | 1 |
| 2 | R2 | 5.0000 | 1 | 5 |
| 3 | R2 | 4.0000 | 2 | 5 |
| 4 | R2 | 4.0000 | 3 | 5 |
| 5 | R2 | 3.0000 | 4 | 5 |

### Uniforme · ronda 3

Elegibles (1): R2. Cupo k_t = 1. Disponible a_t = 5 + 0 = 5.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | R2 | 2 | 1, 2 | 2 | — |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | R2 | 5.0000 | 1 | 1 |

### Uniforme · ronda 4

Elegibles (2): R3, R4. Cupo k_t = 2. Disponible a_t = 5 + 4 = 9.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | R3 | 2 | 2, 3 | 2 | R4 (2) |
| 2 | R4 | 1 | 0 | 3 | — |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | R3 | 4.0000 | 1 | 4 |
| 2 | R3 | 4.0000 | 2 | 4 |
| 3 | R3 | 4.0000 | 3 | 4 |
| 4 | R4 | 4.0000 | 1 | 5 |
| 5 | R4 | 4.0000 | 2 | 5 |
| 6 | R3 | 3.0000 | 4 | 4 |
| 7 | R4 | 3.0000 | 3 | 5 |
| 8 | R4 | 3.0000 | 4 | 5 |
| 9 | R4 | 3.0000 | 5 | 5 |

### Concentrado · ronda 1

Elegibles (4): R1, R2, R3, R4. Cupo k_t = 2. Disponible a_t = 8 + 0 = 8.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | R1 | 2 | 0, 1 | 2 | R2 (2) |
| 2 | R3 | 2 | 2, 3 | 4 | R2 (1) |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | R1 | 5.0000 | 1 | 5 |
| 2 | R1 | 5.0000 | 2 | 5 |
| 3 | R1 | 4.0000 | 3 | 5 |
| 4 | R1 | 4.0000 | 4 | 5 |
| 5 | R3 | 4.0000 | 1 | 5 |
| 6 | R3 | 4.0000 | 2 | 5 |
| 7 | R3 | 4.0000 | 3 | 5 |
| 8 | R1 | 3.0000 | 5 | 5 |

### Concentrado · ronda 2

Elegibles (1): R2. Cupo k_t = 1. Disponible a_t = 6 + 0 = 6.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | R2 | 2 | 1, 2 | 2 | — |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | R2 | 5.0000 | 1 | 5 |
| 2 | R2 | 4.0000 | 2 | 5 |
| 3 | R2 | 4.0000 | 3 | 5 |
| 4 | R2 | 3.0000 | 4 | 5 |
| 5 | R2 | 3.0000 | 5 | 5 |

### Concentrado · ronda 3

Elegibles (0): ninguno. Cupo k_t = 0. Disponible a_t = 4 + 1 = 5.

Nadie puede participar: todo lo disponible pasa a la ronda siguiente.

### Concentrado · ronda 4

Elegibles (2): R3, R4. Cupo k_t = 2. Disponible a_t = 2 + 5 = 7.

**Selección voraz entre los elegibles**

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | R3 | 2 | 2, 3 | 2 | R4 (2) |
| 2 | R4 | 1 | 0 | 3 | — |

**Reparto (tope = presupuesto restante al empezar la ronda)**

| Unidad | Para | g (ganancia) | Unidades del nodo | Tope |
|---|---|---|---|---|
| 1 | R3 | 4.0000 | 1 | 2 |
| 2 | R3 | 4.0000 | 2 | 2 |
| 3 | R4 | 4.0000 | 1 | 5 |
| 4 | R4 | 4.0000 | 2 | 5 |
| 5 | R4 | 3.0000 | 3 | 5 |
| 6 | R4 | 3.0000 | 4 | 5 |
| 7 | R4 | 3.0000 | 5 | 5 |

## Caso de control: números esperados frente a obtenidos

| Dato | ¿Coincide? | Detalle |
|---|---|---|
| caidos_por_ronda | Sí | esperado {'1': [], '2': ['R3', 'R4'], '3': ['R1', 'R3', 'R4'], '4': []}, obtenido {'1': [], '2': ['R3', 'R4'], '3': ['R1', 'R3', 'R4'], '4': []} |
| uniforme.plan | Sí | esperado [5, 5, 5, 5], obtenido [5, 5, 5, 5] |
| uniforme.gastado_por_ronda | Sí | esperado [5, 5, 1, 9], obtenido [5, 5, 1, 9] |
| uniforme.arrastre_por_ronda | Sí | esperado [0, 0, 4, 0], obtenido [0, 0, 4, 0] |
| uniforme.utilidad_total | Sí | esperado 80, obtenido 80.0 |
| uniforme.gastado_total | Sí | esperado 20, obtenido 20 |
| uniforme.sin_gastar_final | Sí | esperado 0, obtenido 0 |
| concentrado.plan | Sí | esperado [8, 6, 4, 2], obtenido [8, 6, 4, 2] |
| concentrado.gastado_por_ronda | Sí | esperado [8, 5, 0, 7], obtenido [8, 5, 0, 7] |
| concentrado.arrastre_por_ronda | Sí | esperado [0, 1, 5, 0], obtenido [0, 1, 5, 0] |
| concentrado.utilidad_total | Sí | esperado 77, obtenido 77.0 |
| concentrado.gastado_total | Sí | esperado 20, obtenido 20 |
| concentrado.sin_gastar_final | Sí | esperado 0, obtenido 0 |
| gana | Sí | esperado uniforme, obtenido uniforme |

## F. ¿Se cumplen las restricciones?

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | [uniforme] \|A\| = k (en cada ronda) | Sí | 4 de 4 rondas |
| 2 | [uniforme] nodos de A válidos, sin repetir y elegibles (en cada ronda) | Sí | 4 de 4 rondas |
| 3 | [uniforme] f(A) de la traza = f(A) recalculada (en cada ronda) | Sí | 4 de 4 rondas |
| 4 | [uniforme] ganancias de la selección no crecientes (en cada ronda) | Sí | 4 de 4 rondas |
| 5 | [uniforme] garantía f(voraz) >= (1 - 1/e) f(óptimo) (en cada ronda) | Sí | 4 de 4 rondas |
| 6 | [uniforme] k_t = min(k, \|E_t\|) (en cada ronda) | Sí | 4 de 4 rondas |
| 7 | [uniforme] x_i entero >= 0 (en cada ronda) | Sí | 4 de 4 rondas |
| 8 | [uniforme] x_i = 0 si el nodo no participa (en cada ronda) | Sí | 4 de 4 rondas |
| 9 | [uniforme] suma de x_i <= B (en cada ronda) | Sí | 4 de 4 rondas |
| 10 | [uniforme] x_i <= tope de la ronda (presupuesto restante R_i(t)) (en cada ronda) | Sí | 4 de 4 rondas |
| 11 | [uniforme] utilidad recalculada coincide (en cada ronda) | Sí | 4 de 4 rondas |
| 12 | [uniforme] ganancias del reparto no crecientes (en cada ronda) | Sí | 4 de 4 rondas |
| 13 | [uniforme] ninguna transferencia de una unidad mejora el reparto (en cada ronda) | Sí | 4 de 4 rondas |
| 14 | [uniforme] no sobra presupuesto que algún nodo aproveche (en cada ronda) | Sí | 4 de 4 rondas |
| 15 | [uniforme] reparto voraz = programación dinámica (con topes) (en cada ronda) | Sí | 4 de 4 rondas |
| 16 | [uniforme] ningún caído participa (en cada ronda) | Sí | 4 de 4 rondas |
| 17 | [uniforme] plan de gasto según la política y con suma B | Sí | plan = [5, 5, 5, 5], B = 20 |
| 18 | [uniforme] arrastre: a_t = b_t + c_(t-1) y c_t = a_t - s_t >= 0 | Sí |  |
| 19 | [uniforme] gastado + sin gastar al final = B | Sí | 20 + 0 = 20 |
| 20 | [uniforme] ningún nodo gasta más que su presupuesto total | Sí |  |
| 21 | [uniforme] presupuesto restante = total - gastado, y >= 0 | Sí |  |
| 22 | [concentrado] \|A\| = k (en cada ronda) | Sí | 4 de 4 rondas |
| 23 | [concentrado] nodos de A válidos, sin repetir y elegibles (en cada ronda) | Sí | 4 de 4 rondas |
| 24 | [concentrado] f(A) de la traza = f(A) recalculada (en cada ronda) | Sí | 3 de 3 rondas |
| 25 | [concentrado] ganancias de la selección no crecientes (en cada ronda) | Sí | 3 de 3 rondas |
| 26 | [concentrado] garantía f(voraz) >= (1 - 1/e) f(óptimo) (en cada ronda) | Sí | 4 de 4 rondas |
| 27 | [concentrado] k_t = min(k, \|E_t\|) (en cada ronda) | Sí | 4 de 4 rondas |
| 28 | [concentrado] x_i entero >= 0 (en cada ronda) | Sí | 4 de 4 rondas |
| 29 | [concentrado] x_i = 0 si el nodo no participa (en cada ronda) | Sí | 4 de 4 rondas |
| 30 | [concentrado] suma de x_i <= B (en cada ronda) | Sí | 4 de 4 rondas |
| 31 | [concentrado] x_i <= tope de la ronda (presupuesto restante R_i(t)) (en cada ronda) | Sí | 4 de 4 rondas |
| 32 | [concentrado] utilidad recalculada coincide (en cada ronda) | Sí | 4 de 4 rondas |
| 33 | [concentrado] ganancias del reparto no crecientes (en cada ronda) | Sí | 3 de 3 rondas |
| 34 | [concentrado] ninguna transferencia de una unidad mejora el reparto (en cada ronda) | Sí | 4 de 4 rondas |
| 35 | [concentrado] no sobra presupuesto que algún nodo aproveche (en cada ronda) | Sí | 4 de 4 rondas |
| 36 | [concentrado] reparto voraz = programación dinámica (con topes) (en cada ronda) | Sí | 4 de 4 rondas |
| 37 | [concentrado] ningún caído participa (en cada ronda) | Sí | 4 de 4 rondas |
| 38 | [concentrado] plan de gasto según la política y con suma B | Sí | plan = [8, 6, 4, 2], B = 20 |
| 39 | [concentrado] arrastre: a_t = b_t + c_(t-1) y c_t = a_t - s_t >= 0 | Sí |  |
| 40 | [concentrado] gastado + sin gastar al final = B | Sí | 20 + 0 = 20 |
| 41 | [concentrado] ningún nodo gasta más que su presupuesto total | Sí |  |
| 42 | [concentrado] presupuesto restante = total - gastado, y >= 0 | Sí |  |
| 43 | las fallas salen de la semilla (mismas en las dos políticas) | Sí | semilla 36923 |
