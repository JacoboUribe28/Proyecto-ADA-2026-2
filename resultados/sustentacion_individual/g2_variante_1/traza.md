# g2_variante_1

Costos de participación, W = 50, 60 elementos.

## Voraz por razón (ganancia / costo)

| Iteración | Elegido | Ganancia | Costo | Razón | Decisión | Costo acumulado | f |
|---|---|---|---|---|---|---|---|
| 1 | N03 | 8 | 4 | 2.000 | agregado | 4 | 8 |
| 2 | N13 | 8 | 4 | 2.000 | agregado | 8 | 16 |
| 3 | N23 | 8 | 4 | 2.000 | agregado | 12 | 24 |
| 4 | N33 | 8 | 4 | 2.000 | agregado | 16 | 32 |
| 5 | N43 | 8 | 4 | 2.000 | agregado | 20 | 40 |
| 6 | N04 | 4 | 7 | 0.571 | agregado | 27 | 44 |
| 7 | N14 | 4 | 7 | 0.571 | agregado | 34 | 48 |
| 8 | N24 | 4 | 7 | 0.571 | agregado | 41 | 52 |
| 9 | N34 | 4 | 7 | 0.571 | agregado | 48 | 56 |
| 10 | N44 | 4 | 7 | 0.571 | descartado | 48 | 56 |
| 11 | N41 | 2 | 5 | 0.400 | descartado | 48 | 56 |
| 12 | N42 | 2 | 5 | 0.400 | descartado | 48 | 56 |
| 13 | N47 | 2 | 6 | 0.333 | descartado | 48 | 56 |
| 14 | N50 | 2 | 6 | 0.333 | descartado | 48 | 56 |
| 15 | N45 | 1 | 6 | 0.167 | descartado | 48 | 56 |
| 16 | N46 | 2 | 12 | 0.167 | descartado | 48 | 56 |
| 17 | N49 | 1 | 8 | 0.125 | descartado | 48 | 56 |
| 18 | N30 | 1 | 12 | 0.083 | descartado | 48 | 56 |
| 19 | N01 | 0 | 5 | 0.000 | descartado | 48 | 56 |
| 20 | N02 | 0 | 5 | 0.000 | descartado | 48 | 56 |
| 21 | N05 | 0 | 6 | 0.000 | descartado | 48 | 56 |
| 22 | N06 | 0 | 6 | 0.000 | descartado | 48 | 56 |
| 23 | N07 | 0 | 6 | 0.000 | descartado | 48 | 56 |
| 24 | N08 | 0 | 12 | 0.000 | descartado | 48 | 56 |
| 25 | N09 | 0 | 8 | 0.000 | descartado | 48 | 56 |
| 26 | N10 | 0 | 11 | 0.000 | descartado | 48 | 56 |
| 27 | N11 | 0 | 5 | 0.000 | descartado | 48 | 56 |
| 28 | N12 | 0 | 5 | 0.000 | descartado | 48 | 56 |
| 29 | N15 | 0 | 6 | 0.000 | descartado | 48 | 56 |
| 30 | N16 | 0 | 11 | 0.000 | descartado | 48 | 56 |
| 31 | N17 | 0 | 10 | 0.000 | descartado | 48 | 56 |
| 32 | N18 | 0 | 9 | 0.000 | descartado | 48 | 56 |
| 33 | N19 | 0 | 6 | 0.000 | descartado | 48 | 56 |
| 34 | N20 | 0 | 9 | 0.000 | descartado | 48 | 56 |
| 35 | N21 | 0 | 5 | 0.000 | descartado | 48 | 56 |
| 36 | N22 | 0 | 5 | 0.000 | descartado | 48 | 56 |
| 37 | N25 | 0 | 6 | 0.000 | descartado | 48 | 56 |
| 38 | N26 | 0 | 7 | 0.000 | descartado | 48 | 56 |
| 39 | N27 | 0 | 11 | 0.000 | descartado | 48 | 56 |
| 40 | N28 | 0 | 11 | 0.000 | descartado | 48 | 56 |
| 41 | N29 | 0 | 11 | 0.000 | descartado | 48 | 56 |
| 42 | N31 | 0 | 5 | 0.000 | descartado | 48 | 56 |
| 43 | N32 | 0 | 5 | 0.000 | descartado | 48 | 56 |
| 44 | N35 | 0 | 6 | 0.000 | descartado | 48 | 56 |
| 45 | N36 | 0 | 7 | 0.000 | descartado | 48 | 56 |
| 46 | N37 | 0 | 9 | 0.000 | descartado | 48 | 56 |
| 47 | N38 | 0 | 7 | 0.000 | descartado | 48 | 56 |
| 48 | N39 | 0 | 7 | 0.000 | descartado | 48 | 56 |
| 49 | N40 | 0 | 12 | 0.000 | descartado | 48 | 56 |
| 50 | N48 | 0 | 12 | 0.000 | descartado | 48 | 56 |

- Voraz por razón: N03, N13, N23, N33, N43, N04, N14, N24, N34 con f = 56 y costo 48.
- Mejor nodo individual: N10 con f = 9 (costo 11).
- Se entrega (voraz por razón): **N03, N13, N23, N33, N43, N04, N14, N24, N34**, f = 56, costo 48.
- Evaluaciones: 1325 = N'(N'+1)/2 + N' con N' = 50.
- Regla 1 (sacar un nodo y meter otro que quepa): 220 intercambios que caben probados, 0 aceptados.

## Referencias

- Exacto: se omite (demasiados grupos factibles para este tamaño).
- Enumeración parcial: se omite por tamaño.
- Voraz que ignora los costos: N10, N13, N23, N39, N43, N02, N14, N24, f = 52.

## Chequeos

- cumple: el grupo entregado cabe en W
- cumple: se devuelve el mejor entre el voraz por razón y el mejor individual
- cumple: evaluaciones = N'(N'+1)/2 + N'

Tiempo: 0.958 ms. Versión 3.0.0.
