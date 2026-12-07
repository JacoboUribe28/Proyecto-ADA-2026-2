# Resumen de la ejecución

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0 · Python 3.13.18, Linux*

Tiempo = mediana de las repeticiones de selección + reparto, sin escribir trazas.

## Solución base

| Caso | N | k | B | f(A) | f óptimo | Utilidad | Tiempo (ms) | ¿Cumple? |
|---|---|---|---|---|---|---|---|---|
| entrada_G2_red_15_nodos | 15 | 5 | 30 | 20 | 20 | 99.5821 | 0.019 | Sí |

## Variantes

Cada variante está en `resultados/<caso>/variante_<nombre>/` (salida.json, traza.md, traza.json y CSV).

| Caso | Variante | Decisión | Objetivo | Utilidad | Tiempo (ms) | ¿Cumple? |
|---|---|---|---|---|---|---|
| entrada_G2_red_15_nodos | costos | N04 N09 N11 N03 N14 N15 N07 | f = 20 (óptimo 20); costo 16 de L = 16; voraz por razón | 112.1765 | 0.039 | Sí |
| entrada_G2_red_15_nodos | rondas | T = 5, q = 0.2, B = 150 | uniforme 486.3461 vs concentrado 471.7843 (gana uniforme); sin gastar 0 / 0 | 486.3461 | 0.171 | Sí |
| entrada_G2_red_15_nodos | vecinos | competencia: N04=7 N15=5 N14=6 N13=5 N06=7 | gamma = 0.1; aditivo 104.3133 (óptimo 104.3133); competencia voraz 89.4772, heurística 92.0395, óptimo 92.0395 | 92.0395 | 0.173 | Sí |

## Modelo con coeficientes (comparación)

Utilidad conjunta F(A) = mejor utilidad del reparto de B entre los nodos de A; usa solo las u_i. Está en `resultados/<caso>/modelo_coeficientes/`.

| Caso | Grupo (voraz sobre F) | F voraz | F óptimo (DP) | Grupo por cobertura | Utilidad por cobertura | ¿Cumple? |
|---|---|---|---|---|---|---|
| entrada_G2_red_15_nodos | N10 N04 N12 N06 N08 | 112.6900 | 112.6900 | N04 N15 N14 N13 N06 | 99.5821 | Sí |
