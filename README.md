# Proyecto ADA 2026-2 · Red

**Selección de participantes y reparto del presupuesto de ruido** · Segunda entrega (grupo 2, Red)

| | |
|---|---|
| **Autor** | Jacobo Uribe Montoya |
| **Código** | 36921 |
| **Curso** | Análisis y Diseño de Algoritmos 2026-2 · Universidad de Caldas |
| **Docente** | Luz Enith Guerrero Mendieta |
| **Versión** | ver el archivo [`VERSION`](VERSION) (hoy 3.0.0); cada salida la registra |

Una red de N nodos entrena un modelo en conjunto. En cada ronda el programa decide:

1. **Quiénes participan (Parte 2).** Elige k nodos que cubran la mayor cantidad de categorías de datos distintas. El problema es NP-difícil, así que se usa un voraz con garantía de al menos el 63 % del óptimo (1 − 1/e). Si dos nodos aportan lo mismo, gana el de mayor coeficiente.
2. **Cuánto recibe cada uno (Parte 1).** Reparte B unidades de presupuesto de ruido entre los k elegidos para maximizar la utilidad total. El voraz con montículo es exacto y cuesta O(k + B log k).

Y resuelve las **tres variantes**, como las pide la guía de la segunda entrega para el grupo 2:

| Variante | Qué cambia | Qué se entrega |
|---|---|---|
| **Costos** | Cada nodo cuesta c_j y hay un presupuesto de participación L en lugar del cupo k | El **voraz modificado**: el mejor entre el voraz por utilidad/costo y el mejor nodo individual, Θ(N²), con garantía ½(1 − 1/e) ≈ 0.316 (Khuller, Moss y Naor, 1999). La enumeración parcial y el exacto quedan solo como referencia |
| **Rondas** | T rondas; en cada una, cada nodo falla con probabilidad q; hay un presupuesto total B para las T rondas | Gasto **uniforme** (⌊B/T⌋ por ronda) frente a gasto **concentrado al inicio** (proporcional a T − t + 1); lo no gastado pasa a la ronda siguiente. Las dos con las mismas fallas y en Monte Carlo. O(T(Nkτ + N + B log N)) |
| **Grafo** | Poner unidades en un nodo mueve la curva de sus vecinos: la sube (**aditivo**) o la corre a la derecha (**competencia**, con γ) | Aditivo: el voraz de la Parte 1 sigue siendo óptimo (demostración). Competencia: NP-difícil con γ ≥ 1; el voraz falla (control de la guía: 7 contra 9) y la **heurística** propuesta llega a 9 |

```mermaid
flowchart LR
    A[casos/*.json] --> B[validar; si faltan datos,<br/>generarlos y declararlos<br/>io_casos · io_variantes]
    B --> C[solución base<br/>selección 1 - 1/e + reparto exacto]
    B --> V1[variante costos]
    B --> V2[variante rondas]
    B --> V3[variante grafo<br/>aditivo y competencia]
    B --> M[modelo con coeficientes<br/>comparación]
    C --> E[chequeos de<br/>restricciones y garantías]
    V1 --> E
    V2 --> E
    V3 --> E
    M --> E
    E --> F[resultados/caso/, variante_*/ y<br/>modelo_coeficientes/ · salida.json · traza.md]
```

## Ejecutar

Requisito: **Python 3.10 o superior**. La ejecución de casos no necesita instalar nada.

```bash
python src/ejecutar_casos.py                                         # 1. caso de la profesora (base y variantes)
python src/ejecutar_casos.py --casos casos/control --salida resultados/control   # 2. los casos de control
python src/segunda_entrega.py                                         # 3. los datos de prueba de la segunda entrega
python -m unittest discover -s tests                                  # 4. (opcional) 85 pruebas automáticas
```

Después, abrir `resultados/resumen.md`, `resultados/<caso>/traza.md` y `resultados/<caso>/variante_*/traza.md`. En Windows, si `python` no se reconoce, usar `py`.

| Quiero… | Comando |
|---|---|
| Ejecutar un solo caso | `python src/ejecutar_casos.py --casos casos/otro.json` |
| Probar sin tocar `resultados/` | `python src/ejecutar_casos.py --casos mi_caso.json --salida resultados_prueba` |
| Solo algunas variantes | `python src/ejecutar_casos.py --variantes costos vecinos` (`ninguna` = solo la base) |
| Más repeticiones para medir el tiempo | `python src/ejecutar_casos.py --repeticiones 20` |
| Otra forma de u_i(x) | `python src/ejecutar_casos.py --utilidad raiz` (`log`, `raiz`, `saturada`) |
| Ver en un archivo las categorías sintéticas de un caso | `python src/completar_categorias.py entrada.json -o salida.json` |
| Casos de práctica | `python src/ejecutar_casos.py --casos casos/ejemplos --salida resultados_ejemplos` |
| Experimentos y gráficas del informe (3 a 5 min) | `pip install -r requirements.txt` y `python Informe/code/experimentos.py` |
| Números de las variantes del informe | `python Informe/code/analisis_variantes.py` |
| Conteo exacto de operaciones del reparto (no depende de la máquina) | `python Informe/code/conteo_operaciones.py` |
| Sin el modelo de comparación con coeficientes | `python src/ejecutar_casos.py --sin-coeficientes` |
| Recompilar el informe | `cd Informe` y `pdflatex main.tex` (tres veces) |
| Ver todas las opciones | `python src/ejecutar_casos.py --help` |

Para agregar un caso basta con copiar su `.json` a `casos/`, tal como se recibió, y volver a ejecutar; no hay que editar código ni el archivo. Los datos de las variantes son opcionales en el JSON (costos, L, T, q, presupuesto total de las rondas, semilla de las fallas, presupuesto por nodo, calendario de fallas, aristas, γ): si faltan, se generan con semilla fija y la salida lo declara. Los nombres de las claves están en el [manual técnico](docs/manual_tecnico.md#7-formatos-de-entrada).

## Casos de control

Cada caso de control está en `casos/control/`, declara qué piezas le corresponden (`"variantes"`) y los números que debe reproducir (`"control_esperado"`). El programa corre la solución base y esas piezas, compara los números y termina con error si alguno no coincide. La evidencia (resultado, tiempo y traza, con semilla fija) queda en `resultados/control/<caso>/`.

| Caso de control | Qué comprueba | Comando |
|---|---|---|
| `control_costos.json` | Costos: el voraz por razón da f = 3, el mejor individual f = 10; se entrega {N2}, f = 10, el óptimo | `python src/ejecutar_casos.py --casos casos/control/control_costos.json --salida resultados/control` |
| `control_rondas.json` | Rondas: q = 0.3, semilla 36923; planes 5-5-5-5 y 8-6-4-2; arrastre de 4 y de 1 + 5 unidades; uniforme 80 contra concentrado 77; Monte Carlo con 200 trayectorias por q | `python src/ejecutar_casos.py --casos casos/control/control_rondas.json --salida resultados/control` |
| `control_vecinos.json` | **El control de la guía:** dos nodos, γ = 1, B = 2, uA = (0, 6, 7), uB = (0, 5, 9). Competencia: voraz (2, 0) con 7, óptimo (0, 2) con 9, heurística 9. Aditivo: (1, 1) con 13, el óptimo | `python src/ejecutar_casos.py --casos casos/control/control_vecinos.json --salida resultados/control` |
| `control_vecinos_aditivo.json` | Aditivo en una estrella: el voraz de la Parte 1 da C = 1, H1 = 2, H2 = 1, H3 = 1 con 26, el único óptimo; el reparto base vale 25 | `python src/ejecutar_casos.py --casos casos/control/control_vecinos_aditivo.json --salida resultados/control` |
| Los cuatro a la vez | | `python src/ejecutar_casos.py --casos casos/control --salida resultados/control` |

En cada carpeta: `variante_*/traza.md` (para leer, con la sección «Caso de control: números esperados frente a obtenidos»), `salida.json` (resultado, tiempo y verificación) y la traza en JSON y CSV.

## Datos de prueba de la segunda entrega

Los archivos de prueba de la profesora (`variante_1.json`, `variante_2.json` y `variante_3.json` del grupo 2) vienen en otro formato y están, sin modificar, en `casos/segunda_entrega/g2/`. Se ejecutan con `src/segunda_entrega.py`, que traduce la entrada y usa los mismos algoritmos de las variantes:

| Quiero… | Comando |
|---|---|
| Los tres archivos | `python src/segunda_entrega.py` |
| Uno solo, o uno nuevo con el mismo formato | `python src/segunda_entrega.py ruta/variante_2.json` |
| Una carpeta, sin tocar `resultados/` | `python src/segunda_entrega.py otra_carpeta/ --salida resultados_prueba` |

Imprime una línea por archivo y escribe `resultados/segunda_entrega/<archivo>/traza.md` (la traza paso a paso en tablas) y `salida.json` (resultado, tiempo, chequeos y traza completa). Resultados: variante 1, se entrega {N01, N08, N05, N02} con f = 12 y costo 12 (el óptimo); variante 2, uniforme 344 contra concentrado 326; variante 3, aditivo 118 (igual a la programación dinámica) y competencia: voraz {N10: 2} con 16, heurística {N09: 2} con 18, el óptimo. En el caso aditivo con el campo `h`, cada unidad de un nodo le suma γ·h(x_i) a cada vecino (en lugar de γ·x_i); el problema sigue siendo separable y el voraz sigue siendo óptimo.

## Dónde está cada cosa

| Qué busco | Dónde |
|---|---|
| Informe (formalización, NP-dureza, T(n), variantes, resultados, experimentos, sección de análisis de complejidad y tabla de correspondencia con el enunciado) | [Informe/main.pdf](Informe/main.pdf); fuentes LaTeX en `Informe/secciones/` |
| Manual técnico | [docs/manual_tecnico.md](docs/manual_tecnico.md) |
| Manual de usuario | [docs/manual_usuario.md](docs/manual_usuario.md) |
| Caso de la profesora (sin modificar) | [casos/entrada_G2_red_15_nodos.json](casos/entrada_G2_red_15_nodos.json) |
| Resumen de resultados y tiempos | [resultados/resumen.md](resultados/resumen.md) |
| Resultado, tiempo y verificación de la solución base | `resultados/<caso>/salida.json` y `traza.md` |
| Lo mismo para cada variante | `resultados/<caso>/variante_costos/`, `variante_rondas/`, `variante_vecinos/` |
| Casos de control y su evidencia | `casos/control/` y `resultados/control/` |
| Comparación con la utilidad conjunta de los coeficientes | `resultados/<caso>/modelo_coeficientes/` |
| Código de los algoritmos | [seleccion.py](src/red/seleccion.py), [reparto.py](src/red/reparto.py), [costos.py](src/red/costos.py), [rondas.py](src/red/rondas.py), [vecinos.py](src/red/vecinos.py), [conjunta.py](src/red/conjunta.py) |
| Datos de prueba de la segunda entrega y su evidencia | `casos/segunda_entrega/` y `resultados/segunda_entrega/` |
| Pruebas automáticas | [tests/test_proyecto.py](tests/test_proyecto.py), [tests/test_variantes.py](tests/test_variantes.py), [tests/test_conjunta.py](tests/test_conjunta.py) y [tests/test_segunda_entrega.py](tests/test_segunda_entrega.py) |
| Experimentos, diagnósticos y gráficas | `Informe/code/` e `Informe/img/` |

## Resultado del caso de la profesora (`entrada_G2_red_15_nodos`)

N = 15, k = 5, B = 30 y u_i(x) = w_i·ln(1 + x), con w_i el coeficiente dado por la profesora. La entrada no trae categorías de datos, así que son **sintéticas**: el programa las genera al leer el archivo (semilla 36921, 20 categorías, entre 3 y 7 por nodo), sin modificarlo, y la salida lo declara en `origen_categorias`. La forma ln(1 + x) es un supuesto de modelado; se cambia con `--utilidad`.

| Solución base | Resultado |
|---|---|
| Selección | N04, N15, N14, N13, N06: 20 de 20 categorías, igual al óptimo exacto (C(15, 5) = 3003 evaluaciones) |
| Reparto de B = 30 | N04 = 7, N15 = 5, N14 = 6, N13 = 5, N06 = 7 |
| Utilidad | 99.5821, igual al óptimo por programación dinámica para esos cinco nodos |
| Tiempo | 0.019 ms (mediana de 5; depende del equipo) |
| Verificación | 12 de 12 chequeos |

| Variante | Datos del caso (sintéticos y declarados, porque el archivo no los trae) | Resultado | Chequeos |
|---|---|---|---|
| Costos | costos enteros de 1 a 5 (semilla 36922); L = 16 | Voraz modificado: N04, N09, N11, N03, N14, N15, N07, 20 categorías con costo 16 (óptimo 20); utilidad 112.1765 | 15 de 15 |
| Rondas | T = 5, q = 0.2 (semilla 36923), B = 5 × 30 = 150 para las cinco rondas, 15 unidades por nodo | Mismas fallas: uniforme 486.3461 contra concentrado 471.7843; en Monte Carlo el uniforme rinde más con todos los q | 43 de 43 |
| Grafo | grafo aleatorio con 4 vecinos en promedio (semilla 36924), γ = 0.1 | Aditivo: 104.3133, igual a la programación dinámica. Competencia: el voraz deja fuera a N13 (89.4772); la heurística entrega 7-5-6-5-7 con 92.0395, igual al óptimo por enumeración (324 632 repartos) | 19 de 19 |

33 grupos distintos cubren las 20 categorías; al desempatar por coeficiente, el voraz entrega uno con utilidad 99.58 (desempatando por posición, la versión 1.0.0 entregaba 92.58). Selección y reparto se resuelven en secuencia, así que no se garantiza el mejor de esos grupos (107.04).

**Comparación con una utilidad conjunta que usa solo los coeficientes** (`modelo_coeficientes/`, informe §5.3). Si la utilidad de un grupo es la de su mejor reparto, F(A), el voraz elige N10, N04, N12, N06 y N08 (los cinco mayores coeficientes) con utilidad 112.69, igual al óptimo por programación dinámica y por fuerza bruta, pero cubre solo 15 de las 20 categorías. Con F el problema se resuelve exacto en Θ(N k B²): deja de ser el problema NP-difícil de la reducción, y por eso el modelo principal es la cobertura.

## Estructura

```
VERSION  README.md  requirements.txt  pyproject.toml
casos/        entradas .json tal como se reciben · control/ (casos de control) · ejemplos/ (casos de práctica)
src/          ejecutar_casos.py, completar_categorias.py, generar_casos_ejemplo.py
  red/        utilidad, seleccion, reparto            (solución base)
              costos, rondas, vecinos, variantes      (las tres variantes)
              conjunta                                (comparación con la utilidad de los coeficientes)
              io_casos, io_variantes, verificacion, pipeline, reporte, reporte_variantes, generador
resultados/   generado por src/ejecutar_casos.py: <caso>/ (base), <caso>/variante_*/ y <caso>/modelo_coeficientes/;
              control/ (evidencia de los casos de control)
tests/        test_proyecto.py (base), test_variantes.py (variantes y controles), test_conjunta.py (comparación)
docs/         manual_tecnico.md, manual_usuario.md
Informe/      main.tex, main.pdf, formato.sty, secciones/, img/, code/ (experimentos y diagnósticos)
```

## Consistencia de versión

Informe, código, manuales y resultados corresponden a la versión del archivo `VERSION`. Cada `salida.json`, `traza.json`, `traza.md` y `resumen.md` la registra, y una prueba automática comprueba que coincidan. Al cambiar el código o los casos, se actualiza `VERSION` y se vuelven a ejecutar `python src/ejecutar_casos.py` y los casos de control.

| Versión | Qué cambió |
|---|---|
| 3.0.0 | Segunda entrega (guía G2): costos entrega el voraz modificado; rondas con fallas de probabilidad q, gasto uniforme frente a concentrado y arrastre; grafo con caso aditivo y de competencia (heurística); casos de control con sus comandos y su evidencia; mediciones de las piezas nuevas |
| 2.1.0 | Ajustes de la primera entrega: sección de análisis de complejidad, modelo de comparación con coeficientes y conteo exacto de operaciones |

## Créditos y referencias

- **Autor:** Jacobo Uribe Montoya (36921).
- Nemhauser, Wolsey y Fisher (1978), *Mathematical Programming* 14 · Feige (1998), *Journal of the ACM* 45(4) · Khuller, Moss y Naor (1999), *Information Processing Letters* 70(1) · Sviridenko (2004), *Operations Research Letters* 32(1) · Leskovec y colaboradores (2007), *KDD* · Tang y colaboradores (2021), *Proc. ACM Meas. Anal. Comput. Syst.* 5(1) · Zuckerman (2007), *Theory of Computing* 3(6) · Karp (1972), *Complexity of Computer Computations*.
