# Resumen de la ejecución

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0 · Python 3.13.18, Linux*

Tiempo = mediana de las repeticiones de selección + reparto, sin escribir trazas.

## Solución base

| Caso | N | k | B | f(A) | f óptimo | Utilidad | Tiempo (ms) | ¿Cumple? |
|---|---|---|---|---|---|---|---|---|
| control_costos | 3 | 1 | 6 | 10 | 10 | 15.5673 | 0.005 | Sí |
| control_rondas | 4 | 2 | 5 | 4 | 4 | 22.0000 | 0.003 | Sí |
| control_vecinos | 2 | 2 | 2 | 2 | 2 | 11.0000 | 0.002 | Sí |
| control_vecinos_aditivo | 4 | 4 | 5 | 4 | 4 | 20.0000 | 0.004 | Sí |

## Variantes

Cada variante está en `resultados/<caso>/variante_<nombre>/` (salida.json, traza.md, traza.json y CSV).

| Caso | Variante | Decisión | Objetivo | Utilidad | Tiempo (ms) | ¿Cumple? |
|---|---|---|---|---|---|---|
| control_costos | costos | N2 | f = 10 (óptimo 10); costo 10 de L = 10; mejor individual | 15.5673 | 0.009 | Sí |
| control_rondas | rondas | T = 4, q = 0.3, B = 20 | uniforme 80.0000 vs concentrado 77.0000 (gana uniforme); sin gastar 0 / 0 | 80.0000 | 0.038 | Sí |
| control_vecinos | vecinos | competencia: A=0 B=2 | gamma = 1; aditivo 13.0000 (óptimo 13.0000); competencia voraz 7.0000, heurística 9.0000, óptimo 9.0000 | 9.0000 | 0.023 | Sí |
| control_vecinos_aditivo | vecinos | competencia: H1=3 H2=1 H3=1 C=0 | gamma = 1; aditivo 26.0000 (óptimo 26.0000); competencia voraz 20.0000, heurística 20.0000, óptimo 20.0000 | 20.0000 | 0.049 | Sí |
