# g2_variante_1

Costos de participación, W = 12, 12 elementos.

## Voraz por razón (ganancia / costo)

| Iteración | Elegido | Ganancia | Costo | Razón | Decisión | Costo acumulado | f |
|---|---|---|---|---|---|---|---|
| 1 | N01 | 3 | 2 | 1.500 | agregado | 2 | 3 |
| 2 | N08 | 3 | 2 | 1.500 | agregado | 4 | 6 |
| 3 | N05 | 4 | 5 | 0.800 | agregado | 9 | 10 |
| 4 | N02 | 2 | 3 | 0.667 | agregado | 12 | 12 |
| 5 | N03 | 0 | 4 | 0.000 | descartado | 12 | 12 |
| 6 | N04 | 0 | 1 | 0.000 | descartado | 12 | 12 |
| 7 | N06 | 0 | 3 | 0.000 | descartado | 12 | 12 |
| 8 | N07 | 0 | 6 | 0.000 | descartado | 12 | 12 |
| 9 | N09 | 0 | 4 | 0.000 | descartado | 12 | 12 |
| 10 | N10 | 0 | 5 | 0.000 | descartado | 12 | 12 |

- Voraz por razón: N01, N08, N05, N02 con f = 12 y costo 12.
- Mejor nodo individual: N05 con f = 4 (costo 5).
- Se entrega (voraz por razón): **N01, N08, N05, N02**, f = 12, costo 12.
- Evaluaciones: 65 = N'(N'+1)/2 + N' con N' = 10.

## Referencias

- Exacto: N01, N02, N05, N08, f = 12, costo 12 (216 grupos factibles).
- Enumeración parcial (1 - 1/e): f = 12.
- Voraz que ignora los costos: N05, N01, N08, N02, f = 12.
- Razón entregado / óptimo: 1.000 (garantía: >= 0.316).

## Chequeos

- cumple: el grupo entregado cabe en W
- cumple: se devuelve el mejor entre el voraz por razón y el mejor individual
- cumple: f entregado <= f óptimo
- cumple: garantía 1/2 (1 - 1/e)
- cumple: evaluaciones = N'(N'+1)/2 + N'

Tiempo: 1.864 ms. Versión 3.0.0.
