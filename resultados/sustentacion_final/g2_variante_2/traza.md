# g2_variante_2

T = 6 rondas, k = 12, B = 127 para todas las rondas.

- Ronda 1: caen N44, N45, N46, N47, N48, N49, N50.
- Ronda 2: caen N01, N02, N03, N04, N05, N06, N07, N08, N09, N10, N11, N12, N15, N16, N20, N28, N42, N46.
- Ronda 3: caen N13, N14, N15, N16, N17, N18, N19, N20, N21, N22, N23, N24, N40.
- Ronda 4: caen N01, N03, N05, N07, N09, N11, N26, N27, N28, N29, N30, N31, N32, N33.
- Ronda 5: caen N13, N16, N20, N24, N34, N35, N36, N37, N38, N39, N40, N41, N42, N43.
- Ronda 6: caen N01, N02, N05, N06, N09, N10, N17, N18, N21, N25, N30, N31, N44, N45, N46, N47.

## Política uniforme: plan [21, 21, 21, 21, 21, 22]

| t | Selección (f) | Disponible = plan + arrastre | Reparto | Gastado | Pasa | Utilidad |
|---|---|---|---|---|---|---|
| 1 | N08, N05, N10, N03, N11, N02, N06, N01, N09, N12, N07, N04 (122) | 21 = 21 + 0 | N08=1, N05=1, N10=1, N03=1, N11=1, N02=1, N06=1, N01=1, N09=1, N12=1, N07=1, N04=1 | 12 | 9 | 216 |
| 2 | N49, N44, N33, N35, N48, N40, N39, N30, N38, N22, N13, N36 (76) | 30 = 21 + 9 | N49=3, N44=2, N33=1, N35=1, N48=1, N40=5, N39=2, N30=4, N38=4, N22=2, N13=2, N36=3 | 30 | 0 | 807 |
| 3 | N49, N44, N33, N35, N48, N28, N39, N30, N38, N31, N34, N47 (76) | 21 = 21 + 0 | N49=2, N44=2, N28=1, N39=2, N30=3, N38=3, N31=2, N34=3, N47=3 | 21 | 0 | 623 |
| 4 | N49, N44, N35, N48, N45, N16, N39, N46, N24, N13, N50, N14 (74) | 21 = 21 + 0 | N49=2, N44=1, N45=3, N16=5, N39=2, N24=2, N13=2, N50=3, N14=1 | 21 | 0 | 642 |
| 5 | N32, N47, N48, N45, N25, N28, N50, N31, N18, N27, N14, N22 (71) | 21 = 21 + 0 | N32=2, N47=3, N45=2, N25=3, N28=1, N50=3, N31=1, N18=1, N27=1, N14=2, N22=2 | 21 | 0 | 614 |
| 6 | N32, N36, N35, N33, N13, N40, N48, N38, N19, N16, N27, N23 (70) | 22 = 22 + 0 | N32=2, N36=1, N35=1, N33=1, N13=2, N40=3, N38=2, N19=3, N16=4, N27=1, N23=2 | 22 | 0 | 624 |

Total: utilidad 3526, gastado 127, sin gastar al final 0.

## Política concentrado: plan [36, 30, 24, 18, 12, 7]

| t | Selección (f) | Disponible = plan + arrastre | Reparto | Gastado | Pasa | Utilidad |
|---|---|---|---|---|---|---|
| 1 | N08, N05, N10, N03, N11, N02, N06, N01, N09, N12, N07, N04 (122) | 36 = 36 + 0 | N08=1, N05=1, N10=1, N03=1, N11=1, N02=1, N06=1, N01=1, N09=1, N12=1, N07=1, N04=1 | 12 | 24 | 216 |
| 2 | N49, N44, N33, N35, N48, N40, N39, N30, N38, N22, N13, N36 (76) | 54 = 30 + 24 | N49=5, N44=4, N33=5, N35=1, N48=3, N40=7, N39=4, N30=8, N38=7, N22=3, N13=4, N36=3 | 54 | 0 | 1132 |
| 3 | N49, N44, N33, N35, N48, N28, N39, N30, N38, N31, N34, N47 (76) | 24 = 24 + 0 | N49=2, N44=1, N33=2, N35=1, N48=1, N28=1, N39=2, N30=2, N38=2, N31=2, N34=4, N47=4 | 24 | 0 | 664 |
| 4 | N36, N47, N13, N45, N16, N50, N25, N14, N46, N48, N41, N21 (73) | 18 = 18 + 0 | N36=1, N47=3, N13=2, N45=3, N16=3, N50=2, N25=1, N14=1, N41=1, N21=1 | 18 | 0 | 563 |
| 5 | N32, N48, N17, N45, N25, N28, N50, N31, N29, N18, N27, N22 (71) | 12 = 12 + 0 | N32=1, N45=2, N25=1, N28=1, N50=2, N31=1, N29=3, N22=1 | 12 | 0 | 381 |
| 6 | N32, N35, N48, N16, N13, N27, N50, N43, N24, N28, N15, N19 (71) | 7 = 7 + 0 | N32=1, N16=1, N13=1, N50=2, N43=1, N24=1 | 7 | 0 | 237 |

Total: utilidad 3193, gastado 127, sin gastar al final 0.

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

Tiempo: 12.506 ms. Versión 3.0.0.
