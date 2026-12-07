# Resumen de la ejecución

*Proyecto ADA 2026-2 · Jacobo Uribe Montoya (36921) · versión 3.0.0 · Python 3.13.18, Linux*

Tiempo = mediana de las repeticiones de selección + reparto, sin escribir trazas.

## Solución base

| Caso | N | k | B | f(A) | f óptimo | Utilidad | Tiempo (ms) | ¿Cumple? |
|---|---|---|---|---|---|---|---|---|
| control_costos | 3 | 1 | 6 | 10 | 10 | 15.5673 | 0.007 | Sí |

## Variantes

Cada variante está en `resultados/<caso>/variante_<nombre>/` (salida.json, traza.md, traza.json y CSV).

| Caso | Variante | Decisión | Objetivo | Utilidad | Tiempo (ms) | ¿Cumple? |
|---|---|---|---|---|---|---|
| control_costos | costos | N2 | voraz por razón {N1, N3} f = 3; mejor individual {N2} f = 10; se devuelve {N2} (mejor individual) f = 10 (óptimo 10); costo 10 de L = 10; regla 1: 0 intercambios que caben probados, 0 aceptados | 15.5673 | 0.016 | Sí |
