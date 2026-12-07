# g2_variante_3

## Caso aditivo

gamma = 1, B = 8, h = [0, 3, 5, 6].

Ganancias de v_i = u_i + gamma s_i h (s_i = grado):

- N01 (s = 2): ['12', '8', '4']
- N02 (s = 3): ['14', '9', '4']
- N03 (s = 3): ['16', '10', '5']
- N04 (s = 3): ['13', '9', '4']
- N05 (s = 4): ['20', '13', '6']
- N06 (s = 3): ['12', '8', '4']
- N07 (s = 3): ['15', '9', '5']
- N08 (s = 3): ['14', '8', '4']
- N09 (s = 3): ['13', '9', '5']
- N10 (s = 1): ['12', '6', '3']

Unidades del voraz: N05 (+20), N03 (+16), N07 (+15), N02 (+14), N08 (+14), N04 (+13), N05 (+13), N09 (+13)

- Voraz: {'N02': 1, 'N03': 1, 'N04': 1, 'N05': 2, 'N07': 1, 'N08': 1, 'N09': 1} con U_ad = 118.
- Óptimo por DP: {'N02': 1, 'N03': 1, 'N04': 1, 'N05': 2, 'N07': 1, 'N08': 1, 'N09': 1} con 118.
- Reparto que ignora el grafo: {'N01': 1, 'N02': 1, 'N03': 1, 'N05': 2, 'N07': 1, 'N08': 1, 'N10': 1} con 116.

## Caso de competencia

gamma = 1, B = 2.

Unidades del voraz: N10 (+12: propia 12, vecinos 0), N10 (+4: propia 4, vecinos 0)

- Voraz: {'N10': 2} con U_co = 16.
- Potenciales: N01=5, N02=5, N03=5, N04=5, N05=5, N06=5, N07=5, N08=5, N09=18, N10=16.
- Conjunto independiente por potencial: N09, N01, N04; reparto {'N09': 2}.
- Candidatos: voraz 16, reparto base 0, conjunto independiente 18.
- Heurística (conjunto independiente): {'N09': 2} con 18.
- Óptimo (enumeración de 66 repartos): {'N09': 2} con 18.

## Chequeos

- cumple: aditivo: voraz = DP
- cumple: aditivo: U por la forma reagrupada = U por la definición
- cumple: competencia: heurística >= voraz
- cumple: competencia: heurística <= óptimo

Tiempo: 1.272 ms. Versión 3.0.0.
