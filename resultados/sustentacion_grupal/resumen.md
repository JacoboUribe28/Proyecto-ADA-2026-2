# Resumen de la ejecución

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0 · Python 3.14.5, Windows*

Tiempo = mediana de las repeticiones de selección + reparto, sin escribir trazas.

## Solución base

| Caso | N | k | B | f(A) | f óptimo | Utilidad | Tiempo (ms) | ¿Cumple? |
|---|---|---|---|---|---|---|---|---|
| control_vecinos | 2 | 2 | 2 | 2 | 2 | 11.0000 | 0.007 | Sí |

## Variantes

Cada variante está en `resultados/<caso>/variante_<nombre>/` (salida.json, traza.md, traza.json y CSV).

| Caso | Variante | Decisión | Objetivo | Utilidad | Tiempo (ms) | ¿Cumple? |
|---|---|---|---|---|---|---|
| control_vecinos | vecinos | competencia: A=0 B=2 | gamma = 1; aditivo 13.0000 (óptimo 13.0000); competencia voraz (A=2, B=0) = 7.0000, heurística (A=0, B=2) = 9.0000, óptimo (A=0, B=2) = 9.0000 | 9.0000 | 0.065 | Sí |
