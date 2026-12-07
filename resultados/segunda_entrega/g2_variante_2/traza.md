# g2_variante_2

T = 3 rondas, k = 4, B = 15 para todas las rondas.

- Ronda 1: caen N09, N10.
- Ronda 2: caen N01, N02, N03, N04, N10.
- Ronda 3: caen N01, N02, N03, N04.

## Política uniforme: plan [5, 5, 5]

| t | Selección (f) | Disponible = plan + arrastre | Reparto | Gastado | Pasa | Utilidad |
|---|---|---|---|---|---|---|
| 1 | N01, N02, N03, N04 (30) | 5 = 5 + 0 | N01=1, N02=1, N03=1, N04=1 | 4 | 1 | 30 |
| 2 | N05, N06, N07, N08 (14) | 6 = 5 + 1 | N05=2, N06=2, N07=1, N08=1 | 6 | 0 | 143 |
| 3 | N10, N05, N06, N07 (18) | 5 = 5 + 0 | N10=3, N05=1, N06=1 | 5 | 0 | 171 |

Total: utilidad 344, gastado 15, sin gastar al final 0.

## Política concentrado: plan [7, 5, 3]

| t | Selección (f) | Disponible = plan + arrastre | Reparto | Gastado | Pasa | Utilidad |
|---|---|---|---|---|---|---|
| 1 | N01, N02, N03, N04 (30) | 7 = 7 + 0 | N01=1, N02=1, N03=1, N04=1 | 4 | 3 | 30 |
| 2 | N05, N06, N07, N08 (14) | 8 = 5 + 3 | N05=2, N06=2, N07=2, N08=2 | 8 | 0 | 178 |
| 3 | N10, N05, N06, N07 (18) | 3 = 3 + 0 | N10=3 | 3 | 0 | 118 |

Total: utilidad 326, gastado 15, sin gastar al final 0.

**Gana: uniforme.**

## Chequeos

- cumple: uniforme: gastado + sin gastar = B
- cumple: uniforme: cada ronda reparte el óptimo con sus topes
- cumple: uniforme: nadie supera su presupuesto total
- cumple: uniforme: ningún caído participa
- cumple: concentrado: gastado + sin gastar = B
- cumple: concentrado: cada ronda reparte el óptimo con sus topes
- cumple: concentrado: nadie supera su presupuesto total
- cumple: concentrado: ningún caído participa

Tiempo: 0.517 ms. Versión 3.0.0.
