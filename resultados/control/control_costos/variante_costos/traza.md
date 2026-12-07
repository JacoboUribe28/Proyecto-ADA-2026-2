# Traza de la variante «costos de participación» · caso «control_costos»

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0*

*Control de la variante 1 (costos de participación). El voraz por razón Δ/c toma N1 (razón 2/1), descarta N2 (10/10 = 1: ya no cabe, 1 + 10 > 10) y agrega N3 (aporta solo K13: razón 1/2): f = 3. El mejor nodo que cabe solo es N2, que cubre 10 categorías con costo 10. Se entrega el mejor de los dos: {N2}, f = 10, que es el óptimo. El voraz por razón, solo, queda en 3/10 = 0.30 del óptimo, por debajo de (1/2)(1 - 1/e) ≈ 0.316: por eso el voraz modificado compara con el mejor nodo individual.*

| Dato | Valor |
|---|---|
| Nodos (N), presupuesto de participación (L), presupuesto de ruido (B) | 3, 10, 6 |
| Costos de participación | dados en el archivo de entrada |
| Presupuesto L | dado en el archivo de entrada (presupuesto_participacion_L) |
| Restricción | suma de los costos de los elegidos <= L (reemplaza al cupo k = 1) |
| Método entregado | voraz modificado: el mejor entre el voraz por razón Δ/c y el mejor nodo individual (garantía (1/2)(1 - 1/e), Khuller, Moss y Naor, 1999) |
| Nodos elegidos | N2 (mejor individual) |
| Costo del grupo | 10 de L = 10 |
| Categorías cubiertas f(A) | 10 de 13 |
| Óptimo exacto f* (referencia) | 10 (5 grupos factibles); razón f/f* = 1.0000 ≥ (1/2)(1 − 1/e) ≈ 0.3161 |
| Utilidad total del reparto | 15.5673 |
| Tiempo (voraz modificado + reparto) | 0.009 ms, mediana de 5 |
| ¿Cumple todo? | Sí |

## A. Costo y aporte de cada nodo

| Nodo | Costo c_j | Categorías | Δ inicial | Razón inicial Δ/c |
|---|---|---|---|---|
| N1 | 1 | K01, K02 | 2 | 2.000 |
| N2 | 10 | K03, K04, K05, K06, K07, K08, K09, K10, K11, K12 | 10 | 1.000 |
| N3 | 2 | K01, K13 | 2 | 1.000 |

## B. Voraz por razón (primera mitad del voraz modificado)

En cada iteración se toma, entre los candidatos que quedan, el de mayor razón Δ/c (categorías nuevas por unidad de costo). Si cabe en lo que queda de L se agrega; si no, se descarta. Empates: mayor peso/costo (peso = ganancia de la primera unidad de presupuesto) y luego menor posición. Un nodo con Δ = 0 se agrega si cabe: no baja f y le da al reparto un participante más.

| Iteración | Candidato | Δ | Costo | Razón Δ/c | Decisión | Costo acumulado | f acumulada |
|---|---|---|---|---|---|---|---|
| 1 | N1 | 2 | 1 | 2.000 | agregado | 1 | 2 |
| 2 | N2 | 10 | 10 | 1.000 | descartado | 1 | 2 |
| 3 | N3 | 1 | 2 | 0.500 | agregado | 3 | 3 |

## C. Voraz modificado: el mejor de los dos (lo que se entrega)

| Candidato | Nodos | Costo | f |
|---|---|---|---|
| Voraz por razón | N1, N3 | 3 | 3 |
| Mejor nodo individual (que cabe solo) | N2 | 10 | 10 |

Se entrega **mejor individual** (f = 10; en un empate se queda el voraz por razón, que hace participar a más nodos). Garantía (Khuller, Moss y Naor, 1999): f ≥ (1/2)(1 − 1/e) f* ≈ 0.3161 f*, con 9 evaluaciones de la ganancia (N'(N'+1)/2 + N', N' = 3).

**Referencias (no se entregan; sirven para comprobar la garantía):**

| Método | Nodos | Costo | f(A) | Trabajo | Tiempo | Garantía |
|---|---|---|---|---|---|---|
| Enumeración parcial (semillas de 3) | N2 | 10 | 10 | 4 evaluaciones | 0.013 ms | ≥ 0.6321 f* |
| Exacto (árbol con poda por costo) | N2 | 10 | 10 | 5 hojas | 0.012 ms | óptimo |

## D. Reparto de B entre los elegidos (voraz con montículo)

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

## Caso de control: números esperados frente a obtenidos

| Dato | ¿Coincide? | Detalle |
|---|---|---|
| voraz_por_razon.seleccion | Sí | esperado ['N1', 'N3'], obtenido ['N1', 'N3'] |
| voraz_por_razon.f | Sí | esperado 3, obtenido 3 |
| voraz_por_razon.costo | Sí | esperado 3, obtenido 3 |
| mejor_individual.nodo | Sí | esperado N2, obtenido N2 |
| mejor_individual.f | Sí | esperado 10, obtenido 10 |
| mejor_individual.costo | Sí | esperado 10, obtenido 10 |
| eleccion | Sí | esperado mejor individual, obtenido mejor individual |
| seleccion | Sí | esperado ['N2'], obtenido ['N2'] |
| f | Sí | esperado 10, obtenido 10 |
| costo | Sí | esperado 10, obtenido 10 |
| f_optimo | Sí | esperado 10, obtenido 10 |

## E. ¿Se cumplen las restricciones?

| # | Comprobación | ¿Cumple? | Detalle |
|---|---|---|---|
| 1 | costo de A <= L | Sí | costo = 10, L = 10 |
| 2 | nodos de A válidos y sin repetir | Sí |  |
| 3 | f(A) reportada = f(A) recalculada | Sí | 10 vs 10 |
| 4 | razones del voraz no crecientes | Sí | consecuencia de la submodularidad |
| 5 | entregado = mejor entre voraz por razón e individual | Sí | max(3, 10) = 10 |
| 6 | evaluaciones = N'(N'+1)/2 + N' | Sí | 9 con N' = 3 |
| 7 | garantía f(entregado) >= (1/2)(1 - 1/e) f* | Sí | 10 >= 3.1606 |
| 8 | x_i entero >= 0 | Sí |  |
| 9 | x_i = 0 si el nodo no participa | Sí |  |
| 10 | suma de x_i <= B | Sí | suma = 6, B = 6 |
| 11 | utilidad recalculada coincide | Sí | 15.567281 vs 15.567281 |
| 12 | ganancias del reparto no crecientes | Sí | consecuencia de la concavidad |
| 13 | ninguna transferencia de una unidad mejora el reparto | Sí | mejor cambio = 0.00e+00 |
| 14 | no sobra presupuesto que algún nodo aproveche | Sí | sobran 0 unidades |
| 15 | reparto voraz = programación dinámica | Sí | 15.567281 vs 15.567281 |
