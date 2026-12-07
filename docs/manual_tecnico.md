# Manual técnico · Proyecto ADA 2026-2 (Red)

> **Autor:** Jacobo Uribe Montoya · **Código:** 36921 · **Versión del código:** 3.0.0 (archivo `VERSION`)
> Análisis y Diseño de Algoritmos 2026-2 · Universidad de Caldas · Segunda entrega (Grupo 2 · Red)

Para usar el programa sin entrar en el código, ver el [manual de usuario](manual_usuario.md). La teoría completa (reducción, deducciones, demostraciones de las variantes y experimentos) está en el informe, `Informe/main.pdf`.

**Índice:** [1 Resumen](#1-resumen) · [2 Modelo](#2-modelo-matemático) · [3 Arquitectura](#3-arquitectura) · [4 Algoritmos](#4-algoritmos-y-funciones-de-eficiencia) · [5 Recorrido guiado](#5-recorrido-guiado-del-código) · [6 Ejecución](#6-pasos-de-ejecución) · [7 Entrada](#7-formatos-de-entrada) · [8 Salida](#8-salidas) · [9 Verificación](#9-verificación-de-restricciones) · [10 Pruebas](#10-pruebas-automáticas) · [11 Experimentos](#11-validación-experimental) · [12 Limitaciones](#12-limitaciones)

---

## 1. Resumen

| Problema | Algoritmo | Función de eficiencia | Garantía |
|---|---|---|---|
| Parte 2 · Selección de k nodos | Voraz por ganancia marginal | kN − k(k−1)/2 evaluaciones = Θ(N·k) | f ≥ (1 − 1/e)·óptimo |
| Parte 2 (referencia) | Árbol «incluir / no incluir» con poda | C(N, k) evaluaciones | Exacto, solo N pequeño |
| Parte 1 · Reparto de B | Voraz con montículo | Θ(N + B log N) peor caso | Exacto |
| Parte 1 (referencia) | Programación dinámica | N(B+1)(B+2)/2 = Θ(N·B²) | Exacto |
| Variante 1 · Costos (**entregado**) | Voraz modificado: el mejor entre el voraz por razón Δ/c y el mejor nodo individual | N'(N'+1)/2 + N' = Θ(N'²) | f ≥ ½(1 − 1/e) ≈ 0.316·óptimo (Khuller, Moss y Naor, 1999) |
| Variante 1 (referencia) | Enumeración parcial (semillas de 3) | E(N') ~ N'⁵/12 = Θ(N'⁵) | f ≥ (1 − 1/e)·óptimo |
| Variante 1 (referencia) | Árbol con poda por costo | Θ(2^N) peor caso | Exacto |
| Variante 2 · Rondas | Plan uniforme o concentrado; en cada ronda, la solución base con lo disponible (arrastre) | O(T(Nkτ + N + B log N)); más fino, O(T(Nkτ + N) + B log k) | 1 − 1/e y reparto exacto en cada ronda; sin fallas el uniforme es el mejor plan |
| Variante 3 · Grafo, aditivo | Voraz de la Parte 1 con ganancias u_i(x+1) − u_i(x) + γ s_i | O(n + m + B log n) | Exacto (teorema del caso aditivo) |
| Variante 3 · Grafo, competencia | Voraz de la Parte 1 sobre U_co, con montículo y actualización a distancia 2 | O(n + m + B(d³ + d² log(n + Bd²))) | Ninguna (control: 7 contra 9) |
| Variante 3 · Grafo, competencia | Heurística: el mejor de voraz, reparto base y conjunto independiente | voraz + O(n log n + m + B log n) | U ≥ máx p_i ≥ OPT/min(n, B) |
| Variante 3 (referencia) | Enumeración de repartos con suma ≤ B | C(B+n, n)·O(n + m) | Exacto |

El programa ejecuta, para cada caso, la solución base (primero la selección y después el reparto entre los elegidos) y luego las tres variantes, cada una con su propia carpeta de resultados. Un caso de control (`casos/control/`) corre solo las piezas que declara y compara sus números con los esperados.

## 2. Modelo matemático

**Selección (Parte 2).** Nodos V = {1, …, N}. El nodo j aporta un conjunto S_j de categorías de datos. La utilidad conjunta es la cobertura:

```
f(A) = | ⋃_{j ∈ A} S_j |        (categorías distintas que cubre el grupo A)
```

Objetivo: max f(A) con |A| = k, 1 ≤ k ≤ N. f es normalizada (f(∅) = 0), monótona y submodular. La ganancia marginal es Δ_j(A) = f(A ∪ {j}) − f(A) = |S_j ∖ C(A)|, con C(A) lo ya cubierto. El problema es NP-difícil (reducción desde Cobertura Máxima; ver el informe).

**Reparto (Parte 1).** Para cada nodo elegido, una utilidad u_i creciente y cóncava. Objetivo: max Σ u_i(x_i) con Σ x_i ≤ B y x_i entero ≥ 0 (opcionalmente x_i ≤ tope_i). La ganancia de la unidad x + 1 es g_i(x) = u_i(x+1) − u_i(x), y la concavidad significa g_i(0) ≥ g_i(1) ≥ ….

**Variante 1 (costos).** Cada nodo tiene un costo c_j > 0 y hay un presupuesto de participación L: max f(A) con Σ_{j∈A} c_j ≤ L (reemplaza al cupo k). Con c_j = 1 y L = k es la selección base, así que también es NP-difícil.

**Variante 2 (rondas).** T rondas y un presupuesto total B para todas. En cada ronda t, cada nodo está caído con probabilidad q (independiente de las demás rondas y de las decisiones). R_i(t) es lo que le queda al nodo i de su presupuesto total ε_i. Un plan b_1, …, b_T con suma B: **uniforme** b_t = ⌊B/T⌋ o **concentrado** b_t = ⌊B(T − t + 1)/S⌋ con S = T(T+1)/2, para t < T; en los dos, b_T = B − Σ_{t<T} b_t. En la ronda t se dispone de a_t = b_t + c_{t−1} y lo no gastado, c_t = a_t − s_t, pasa a la siguiente (c_0 = 0; c_T queda sin gastar). Elegibles E_t = {i no caído : R_i(t) ≥ 1}, cupo k_t = min(k, |E_t|); se resuelve la solución base sobre E_t con a_t unidades y topes x_i ≤ R_i(t), y R_i(t+1) = R_i(t) − x_i. Objetivo: la utilidad total Σ_t Σ_i u_i(x_{i,t}).

**Variante 3 (grafo).** Grafo no dirigido con pesos a_ij > 0 e intensidad γ ≥ 0. Poner x_i unidades en i mueve la curva de cada vecino j:
- **Aditivo** (la curva sube): ũ_j(x_j) = u_j(x_j) + γ Σ_{i vecino de j} a_ij·x_i. Reagrupando, U_ad(x) = Σ_i [u_i(x_i) − u_i(0) + γ s_i x_i], con s_i = Σ_{j vecino de i} a_ij: separable y cóncava.
- **Competencia** (la curva se corre): y_j = max(0, x_j − γ Σ_{i vecino de j} a_ij·x_i) y U_co(x) = Σ_j [u_j(y_j) − u_j(0)]. No es separable ni monótona; con γ ≥ 1 es NP-difícil (reducción desde Conjunto Independiente, informe §8).

**Tamaño de la entrada.** Selección: (N, k), más τ, el costo de evaluar una ganancia. Reparto: (N, B); B cuenta como valor, por eso las cotas del reparto son pseudo-polinomiales. Costos: N' = número de nodos con c_j ≤ L. Rondas: (N, k, B, T), con B el presupuesto total. Grafo: (n, B, m, d): nodos que reciben presupuesto, presupuesto, aristas entre ellos y grado máximo.

## 3. Arquitectura

```mermaid
flowchart TB
    CLI["src/ejecutar_casos.py<br/>(línea de comandos)"] --> IO["red/io_casos.py<br/>lee y valida el JSON"]
    IO --> IOV["red/io_variantes.py<br/>datos de las variantes"]
    CLI --> PIPE["red/pipeline.py<br/>resolver(caso): base"]
    CLI --> VAR["red/variantes.py<br/>resolver_costos / rondas / vecinos"]
    CLI --> CONJ["red/conjunta.py<br/>comparación con la utilidad<br/>de los coeficientes"]
    CONJ --> RPT
    CLI --> REP["red/reporte.py · reporte_variantes.py<br/>traza.md, JSON, CSV, resumen"]
    VERS["VERSION"] --> INIT["red/__init__.py<br/>versión y autoría"]
    IO --> UT["red/utilidad.py<br/>u_i(x) cóncavas"]
    PIPE --> SEL["red/seleccion.py<br/>voraz · exacto · f"]
    PIPE --> RPT["red/reparto.py<br/>montículo · DP"]
    PIPE --> VER["red/verificacion.py<br/>chequeos"]
    VAR --> COS["red/costos.py"]
    VAR --> RON["red/rondas.py"]
    VAR --> VEC["red/vecinos.py<br/>aditivo · competencia"]
    CTRL["casos/control/*.json<br/>variantes + control_esperado"] --> IO
    VAR --> VER
    RON --> SEL
    RON --> RPT
    HER["src/completar_categorias.py<br/>src/generar_casos_ejemplo.py"] --> GEN["red/generador.py"]
    EXP["Informe/code/experimentos.py"] --> SEL
    EXP --> COS
    EXP --> VEC
```

Todo el código está en `src/`; el paquete `red` es `src/red/`.

| Módulo | Responsabilidad | Funciones principales |
|---|---|---|
| `red/__init__.py` | Versión (leída del archivo `VERSION`) y autoría | `__version__`, `PROYECTO`, `AUTOR`, `CODIGO` |
| `red/io_casos.py` | Lee y valida los dos formatos de caso, y las claves de los casos de control (`variantes`, `control_esperado`) | `cargar_caso`, `parsear_caso` |
| `red/io_variantes.py` | Lee los datos de las variantes o los genera y declara su origen | `leer_variantes` |
| `red/utilidad.py` | Utilidades cóncavas u_i(x), definidas también en reales | `Log`, `Raiz`, `Saturada`, `Tabla`, `para_coeficiente`, `desde_dict` |
| `red/seleccion.py` | Parte 2 | `f_cobertura`, `seleccion_voraz`, `seleccion_exacta`, `desde_cobertura_maxima` |
| `red/reparto.py` | Parte 1 | `repartir_voraz`, `repartir_dp` (solo para verificar) |
| `red/costos.py` | Variante 1 (entrega `seleccion_costos_voraz`) | `voraz_por_razon`, `seleccion_costos_voraz`, `seleccion_costos_enumeracion` (referencia), `seleccion_costos_exacta` (referencia), `voraz_ignorando_costos` (contraejemplo) |
| `red/rondas.py` | Variante 2 | `caidos_por_ronda`, `plan_gasto`, `ejecutar_politica`, `comparar_politicas` (Monte Carlo), `POLITICAS` |
| `red/vecinos.py` | Variante 3 | Aditivo: `ConBonoLineal`, `repartir_aditivo_voraz`, `utilidad_aditiva`. Competencia: `repartir_competencia_voraz`, `repartir_competencia_ingenuo`, `repartir_competencia_heuristica`, `conjunto_independiente_voraz`, `repartir_competencia_exacto`, `utilidad_competencia` |
| `red/variantes.py` | Resuelve, mide y verifica cada variante; compara los números de los casos de control | `resolver_costos`, `resolver_rondas`, `resolver_vecinos`, `comparar_control` |
| `red/conjunta.py` | Comparación: utilidad conjunta F(A) = mejor utilidad del reparto del grupo (usa solo las u_i) | `utilidad_de_grupo`, `seleccion_voraz_reparto`, `seleccion_exacta_reparto` (DP), `seleccion_fuerza_bruta_reparto`, `resolver_coeficientes`, `escribir_coeficientes` |
| `red/verificacion.py` | Restricciones y propiedades teóricas | `verificar`, `verificar_seleccion`, `verificar_reparto` |
| `red/pipeline.py` | Solución base: mide tiempos y compara con óptimos | `resolver` |
| `red/reporte.py`, `red/reporte_variantes.py` | Textos legibles y archivos de salida | `traza_md`, `resumen_md`, `escribir_costos`, `escribir_rondas`, `escribir_vecinos` |
| `red/generador.py` | Datos sintéticos reproducibles | `generar_caso`, `completar_categorias` |
| `src/ejecutar_casos.py` | Programa principal | `main`, `escribir_caso`, `fila_resumen`, `fila_variante` |
| `Informe/code/experimentos.py` | Validación experimental y figuras del informe | `medir_intercalado`, `ajustar`, `experimento` |
| `Informe/code/analisis_variantes.py` | Números de las variantes del informe (contraejemplos, instancias aleatorias contra el exacto, políticas con presupuestos justos, sensibilidad a γ) | — |
| `Informe/code/diagnostico_*.py` | Diagnósticos de las desviaciones de los experimentos | — |
| `Informe/code/conteo_operaciones.py` | Conteo exacto de comparaciones del montículo en «Reparto vs N» (no depende de la máquina) | `repartir_contado` |

**Representación de los conjuntos.** Cada S_j es un entero cuyo bit c está encendido si el nodo tiene la categoría c (*bitmask*). La unión es `|`, «lo que falta» es `& ~cubierto` y el tamaño es `bit_count()`. Así, una ganancia marginal cuesta τ = O(|U|/w) operaciones de palabra, con w = 64 bits.

**Flujo de `resolver` (base) y de cada `resolver_*` (variantes).** (1) Mide la resolución **sin traza** (mediana de `--repeticiones`). (2) Si el caso es pequeño, calcula los óptimos exactos de referencia. (3) Resuelve una vez **con traza**: los algoritmos son deterministas y deciden igual que al medir. (4) Verifica restricciones y garantías.

## 4. Algoritmos y funciones de eficiencia

### 4.1 Selección voraz (`seleccion_voraz`)

```
A ← ∅;  cubierto ← ∅
para paso = 1..k:
    para cada j ∉ A:  Δ_j ← |S_j ∖ cubierto|          # una evaluación de la ganancia
    agregar a A el j con mayor Δ_j        # empate: mayor p_j = u_j(1) − u_j(0); luego, menor índice
    cubierto ← cubierto ∪ S_j
```

En el paso i quedan N − i + 1 candidatos: Σ_{i=1..k} (N − i + 1) = kN − k(k−1)/2 evaluaciones. Como k ≤ N, eso queda entre kN/2 y kN, así que es **Θ(N·k)** evaluaciones y Θ(N·k·τ) de tiempo. El recorrido no depende de los datos: el mejor y el peor caso coinciden. **Garantía:** f(A) ≥ (1 − 1/e)·f(A*) ≈ 0.632·f(A*) (Nemhauser, Wolsey y Fisher, 1978), porque f es normalizada, monótona y submodular. No se puede mejorar en tiempo polinomial salvo que P = NP (Feige, 1998).

**Desempate.** p_j = u_j(1) − u_j(0) es la ganancia de la primera unidad de presupuesto del nodo j; con u_j(x) = w_j·ln(1 + x) vale w_j·ln 2, así que gana el de mayor coeficiente. Solo decide entre candidatos con el mismo Δ máximo, así que f(A) en cada paso, la garantía y el conteo de evaluaciones no cambian; sí cambia qué grupo se entrega cuando varios cubren lo mismo. En el caso de la profesora, 33 grupos cubren las 20 categorías y su utilidad va de 91.06 a 107.04: desempatando por índice (versión 1.0.0) salía 92.58; por coeficiente sale 99.58.

### 4.2 Selección exacta (`seleccion_exacta`, solo para comparar)

Recorre el árbol «incluir / no incluir» el nodo i: (1) si |A| = k, evalúa f (hoja); (2) si quedan menos nodos que lugares libres, poda; (3) si no, ramifica en incluir i y no incluir i. Si L(n, r) cuenta las hojas con n nodos por decidir y r lugares libres:

```
L(n, r) = L(n−1, r−1) + L(n−1, r),   L(n, 0) = 1,   L(n, r) = 0 si r > n   ⇒   L(N, k) = C(N, k)
```

Es la regla de Pascal. El algoritmo evalúa f exactamente **C(N, k)** veces (las pruebas lo comprueban) y tarda O(C(N, k)·(N + τ_f)), con τ_f = O(k·|U|/w) el costo de calcular f(A) desde cero en cada hoja. Sin cupo, la recurrencia T(n) = 2T(n−1) + c da (τ_f + c)·2^N − c ∈ Θ(2^N). Con k = N/2, C(N, N/2) ≥ 2^N/(N+1): exponencial.

### 4.3 Reparto voraz (`repartir_voraz`)

```
x_i ← 0;  H ← montículo de máximos con (g_i(0), i)          # O(N)
mientras se hayan dado menos de B unidades y H no esté vacío:
    (g, i) ← máximo de H;  si g ≤ 0: terminar
    x_i ← x_i + 1
    si x_i alcanzó su tope: sacar i de H
    si no: reemplazar el máximo por (g_i(x_i), i)             # O(log N), heapreplace
```

Es **óptimo**, por intercambio: por concavidad, el voraz toma las B mayores ganancias disponibles (con topes, cada nodo ofrece solo sus primeras tope_i ganancias). Si un reparto óptimo difiere, mover una unidad hacia el voraz no empeora la utilidad. Costo: construir el montículo O(N) más B pasos de O(log N), es decir **Θ(N + B log N)** en el peor caso y Θ(N + B) en el mejor. Es pseudo-polinomial en B. En el programa se reparte entre los k elegidos, así que allí el costo es **O(k + B log k)**.

**Detalles de Python.** `heapq` es de mínimos, por eso se guarda `(-g, i)`. El índice rompe empates a favor del menor. `heapreplace` hace la extracción y la inserción en una sola operación O(log N).

### 4.4 Programación dinámica del reparto (`repartir_dp`, solo para verificar)

D[i][b] = mejor utilidad con los i primeros nodos y exactamente b unidades; D[i][b] = max_{0 ≤ x ≤ min(b, tope_i)} D[i−1][b−x] + u_i(x). La celda (i, b) prueba b + 1 valores, así que Σ_i Σ_{b=0..B} (b+1) = **N(B+1)(B+2)/2 = Θ(N·B²)** pasos, en el mejor y en el peor caso.

### 4.5 Variante 1: costos (`costos.py`)

```
voraz_por_razon:   C ← {j : c_j ≤ L}
                   mientras C ≠ ∅:
                       j ← el de mayor Δ_j / c_j en C   # empate: mayor p_j / c_j; luego, menor índice
                       sacar j de C
                       si cabe en lo que queda de L: agregarlo;  si no: descartarlo
voraz modificado:  el mejor entre voraz_por_razon y el mejor nodo individual {s*}     ← LO QUE SE ENTREGA
enumeración:       el mejor grupo factible de 1 o 2 nodos, y cada grupo factible de 3 nodos completado con voraz_por_razon
exacto:            árbol incluir / no incluir; la rama «incluir i» solo si i cabe
```

- **Se entrega el voraz modificado**, como pide la guía de la segunda entrega: cada iteración saca un candidato, así que hace N'(N'+1)/2 evaluaciones más N' del mejor individual: **Θ(N'²)**. Garantía **½(1 − 1/e) ≈ 0.316** (Khuller, Moss y Naor, 1999; la demostración completa está en el informe: lema del paso del voraz, producto acotado por 1/e con la desigualdad entre medias y subaditividad). En un empate entre los dos candidatos se queda el voraz por razón (participan más nodos).
- **Por qué hace falta el mejor individual:** el voraz solo por razón (a cubre 2 con costo 1; b cubre M con costo M; L = M → f = 2, óptimo M) queda arbitrariamente lejos; el que ignora los costos también. El caso de control `control_costos.json` es el primero con M = 10 y un tercer nodo: el voraz por razón da 3 y el mejor individual 10.
- **Enumeración parcial (referencia):** E(N') ∼ N'⁵/12 = **Θ(N'⁵)** evaluaciones (36 065 con N' = 15), garantía 1 − 1/e. Solo se calcula como referencia, si E(N') ≤ 3·10⁶.
- **Exacto (referencia):** una hoja por grupo factible; si todo cabe, T(n) = 2T(n−1) + c ⇒ **Θ(2^N)**. Se ejecuta si la cota Σ_{i≤r} C(N, i) es ≤ 2·10⁶.
- Un nodo con Δ = 0 se agrega si cabe: no baja f y suma un participante al reparto.

### 4.6 Variante 2: rondas (`rondas.py`)

```
caidos_por_ronda:   para t = 1..T: un u ~ U[0,1) por nodo, en orden fijo (random.Random(semilla));
                    el nodo está caído en la ronda t si u < q              # O(N·T); las dos políticas ven las mismas fallas
plan_gasto:         uniforme b_t = ⌊B/T⌋; concentrado b_t = ⌊B(T−t+1)/S⌋ (t < T); b_T = B − Σ_{t<T} b_t
ejecutar_politica:  c ← 0
                    para t = 1..T:
                        E_t ← no caídos con R_i ≥ 1;  k_t ← min(k, |E_t|)     # O(N)
                        A_t ← seleccion_voraz sobre E_t                        # k_t|E_t| − k_t(k_t−1)/2 evaluaciones
                        a_t ← b_t + c
                        x_t ← repartir_voraz entre A_t con a_t y topes R_i     # O(k_t + s_t log k_t)
                        R_i ← R_i − x_{i,t};  c ← a_t − s_t                    # lo no gastado pasa
comparar_politicas: para cada q y r = 0..R−1: fallas con semilla + r; las dos políticas con esas fallas
```

Costo **O(T(Nkτ + N + B log N))**: por ronda O(N) para las fallas y los elegibles, Θ(|E_t|·k_t·τ) la selección y O(k_t + s_t log k_t) el reparto, con s_t ≤ a_t ≤ B. Más fino: Σ_t s_t ≤ B, así que el reparto completo cuesta O(Tk + B log k) y el total es O(T(Nkτ + N) + B log k). Garantías: en cada ronda, f(A_t) ≥ (1 − 1/e)·OPT_t sobre los elegibles y el reparto es óptimo con a_t y los topes. **Sin fallas** (q = 0, presupuestos que no limitan, u_i estrictamente crecientes y B mod T ≤ 1), el uniforme es el mejor plan (V(b), la utilidad del reparto de b unidades, es cóncava). **Con fallas, ninguna política domina**: un nodo con ganancias 4, 3, 2, 1, B = 6, T = 2 → sin fallas uniforme 18 y concentrado 17; si el nodo cae en la ronda 2, uniforme 9 y concentrado 10.

La salida de la variante trae las dos políticas con las mismas fallas (con la traza de cada ronda) y, si el caso no es muy grande, una comparación de Monte Carlo: 200 trayectorias por cada q ∈ {0, 0.1, …, 0.5} (y la q del caso), con semillas semilla + 1000 + r.

### 4.7 Variante 3: grafo (`vecinos.py`)

**Caso aditivo.** `repartir_aditivo_voraz` calcula s_i = Σ_j a_ij (O(n + m)) y corre `repartir_voraz` con `ConBonoLineal(u_i, γ s_i)`, cuya ganancia es u_i(x + 1) − u_i(x) + γ s_i: el voraz de la Parte 1 con un bono por unidad. Costo **O(n + m + B log n)**. **Es exacto** (informe, teorema del caso aditivo): U_ad es separable y cada término es cóncavo, así que vale el argumento de intercambio de la Parte 1. La salida lo compara con la programación dinámica de la Parte 1 sobre las v_i y, en casos pequeños, con la fuerza bruta sobre la definición del modelo. Si el efecto se sumara al presupuesto (y_j = x_j + γ Σ a_ij x_i) ya no sería separable y el voraz fallaría (3.5 contra 4; prueba automática).

**Caso de competencia.**

```
H ← montículo con (Δ_l, l, versión 0) para cada nodo                      # O(n + m)
para cada unidad:
    sacar entradas con versión vieja o de nodos en su tope
    (g, i) ← cima;  si g ≤ 0: terminar                                       # U_co no es monótona
    x_i += 1;  z_i += 1;  z_j −= γ·a_ij para cada vecino j                    # O(d)
    para cada l a distancia ≤ 2 de i: versión_l += 1; insertar (Δ_l, l, versión_l)   # O(d²) nodos × O(d)
```

con z_j = x_j − γ Σ a_ij x_i sin recortar y Δ_l = [u_l(max(0, z_l + 1)) − u_l(max(0, z_l))] + Σ_{j vecino de l} [u_j(max(0, z_j − γ a_lj)) − u_j(max(0, z_j))]. Costo **O(n + m + B(d³ + d² log(n + Bd²)))**. `repartir_competencia_ingenuo` recalcula las n ganancias en cada paso (Θ(B(n + 2m))) y decide igual. **No es exacto**: en el control de la guía (A–B, γ = 1, B = 2, u_A = (0, 6, 7), u_B = (0, 5, 9)) da (2, 0) con 7 y el óptimo es (0, 2) con 9.

**Heurística** (`repartir_competencia_heuristica`): el mejor de (1) el voraz anterior, (2) el reparto base que ignora el grafo y (3) el reparto de la Parte 1 sobre un conjunto independiente I armado de forma voraz por potencial p_i = u_i(min(B, c_i)) − u_i(0) (`conjunto_independiente_voraz`). En un empate gana el primero. Costo: el del voraz + O(n log n + m + B log n). Garantía: U ≥ máx_i p_i ≥ OPT/min(n, B) (con γ a_ij ≥ 1, OPT/min(α(G), B)). En el control llega a 9 con I = {B} (p_A = 7, p_B = 9).

**Exacto** (`repartir_competencia_exacto`): enumera los C(B + n, n) repartos con suma ≤ B y evalúa U_co en cada uno: Θ(C(B + n, n)(n + m)). Se ejecuta si hay ≤ 400 000 repartos (en el caso de la profesora, 324 632).

### 4.8 Comparación: utilidad conjunta con solo los coeficientes (`conjunta.py`)

F(A) = máx { Σ_{i∈A} [u_i(x_i) − u_i(0)] : Σ x_i ≤ B, 0 ≤ x_i ≤ c_i }, la utilidad del mejor reparto del grupo. Por el teorema de optimalidad del reparto, F(A) es la suma de las B mayores ganancias marginales de los nodos de A; de ahí que F sea **monótona y submodular** (informe §5.3) y que el voraz garantice 1 − 1/e. El voraz calcula cada ganancia F(A + j) − F(A) en **O(log B)**: el nodo j reemplaza las r menores de las B ganancias que usa el grupo por sus r primeras, y el mejor r se halla por búsqueda binaria. Total: kN − k(k−1)/2 evaluaciones, O(Nk log B + kB log B). El exacto es una **DP** sobre (nodo, elegidos, unidades): (kN − k(k−1)/2)(B+1)(B+2)/2 = Θ(NkB²) pasos sin topes. Con F el problema deja de ser NP-difícil (pseudo-polinomial), y por eso es solo una comparación: el modelo principal sigue siendo la cobertura. En el caso de la profesora elige N10, N04, N12, N06 y N08 (los cinco mayores coeficientes) con 112.69, igual al óptimo, y cubre 15 de 20 categorías.

## 5. Recorrido guiado del código

### 5.1 Reparto a mano

Dos nodos con ganancias marginales (utilidad `Tabla`): nodo 0 = 5, 3, 2, 1; nodo 1 = 4, 4, 1, 0.5; B = 4.

| Unidad | Montículo antes (−g, i) | Elegido | Ganancia | Total |
|---|---|---|---|---|
| 1 | (−5, 0), (−4, 1) | 0 | 5 | 5 |
| 2 | (−4, 1), (−3, 0) | 1 | 4 | 9 |
| 3 | (−4, 1), (−3, 0) | 1 | 4 | 13 |
| 4 | (−3, 0), (−1, 1) | 0 | 3 | 16 |

Resultado: x = (2, 2) y utilidad 16, que es la suma de las cuatro mayores ganancias: 5 + 4 + 4 + 3.

### 5.2 Selección a mano (caso `ej00_tres_nodos`)

S_N1 = {K1, K2, K3, K4}, S_N2 = {K1, K2, K5}, S_N3 = {K3, K4, K6}, k = 2.

1. **Paso 1:** Δ = 4, 3, 3; gana N1 y quedan cubiertas K1 a K4.
2. **Paso 2:** a N2 solo le falta K5 (Δ = 1) y a N3 solo K6 (Δ = 1). Empatan y gana N2 por tener mayor coeficiente (6.0 frente a 5.0). f = 5.
3. **Óptimo:** {N2, N3} cubre las 6 categorías. Razón 5/6 ≈ 0.833 ≥ 0.632. **El voraz no siempre es óptimo.**

Con bitmasks: K1 a K6 son los bits 0 a 5. N1 = 0b001111, N2 = 0b010011, N3 = 0b101100. En el paso 2, `N2 & ~0b001111` = 0b010000, que tiene un solo bit.

### 5.3 La variante de costos en el mismo caso

Costos sintéticos N1 = 5, N2 = 4, N3 = 3 y L = 8. Razones iniciales: N3 = 3/3 = 1.0, N1 = 4/5 = 0.8, N2 = 3/4 = 0.75. El voraz por razón toma N3; luego a N1 le quedan 2 categorías nuevas (2/5 = 0.4) y a N2 tres (3/4 = 0.75), así que toma N2 (costo 3 + 4 = 7 ≤ 8) y descarta N1 (no cabe). f = 6. El mejor individual es N1 (4 categorías), así que el voraz modificado entrega {N3, N2}: **con costos se encuentra el óptimo {N2, N3} que el voraz por cupo no encontraba.**

### 5.4 El caso de la profesora

El archivo se lee tal como se recibió; como no trae categorías, `io_casos.py` las genera en memoria (semilla 36921). Selección: N04 (Δ = 7; empata con N06, N13, N14 y N15 y gana por coeficiente, 12.0), N15 (6; empata con N13 y gana por 9.5 frente a 8.3), N14 (4), N13 (2), N06 (1; empata con N05 y N11): f = 20 de 20. Reparto: N04 = 7, N15 = 5, N14 = 6, N13 = 5, N06 = 7, con utilidad 99.5821. Variantes: con costos, el voraz modificado elige N04, N09, N11, N03, N14, N15 y N07 (costo 16 = L, f = 20, utilidad 112.1765); en 5 rondas con q = 0.2 y B = 150, con las mismas fallas, el gasto uniforme rinde 486.3461 y el concentrado 471.7843; en el grafo (γ = 0.1), el caso aditivo da 104.3133 (óptimo) y en la competencia el voraz da 89.4772 y la heurística 92.0395, igual al óptimo por enumeración. Todo está en `resultados/entrada_G2_red_15_nodos/`.

### 5.5 Cómo extender

| Quiero… | Dónde |
|---|---|
| Otra forma de u_i | Clase nueva en `utilidad.py`, registrada en `desde_dict` y en `para_coeficiente`/`TIPOS_COEFICIENTE`; debe estar definida en reales ≥ 0 para la variante de vecinos |
| Otra utilidad conjunta f | `f_cobertura` y la línea de Δ en `seleccion_voraz`, `seleccion_exacta` y `voraz_por_razon` |
| Otro formato de caso o nombres de claves | `io_casos.py` (base) e `io_variantes.py` (diccionario `CLAVES`) |
| Otro chequeo | Una entrada más del diccionario `r` en `verificacion.py` o en el `resolver_*` de la variante |
| Combinar variantes (p. ej. rondas con costos) | `ejecutar_politica` llama a `seleccion_voraz` y `repartir_voraz`; se cambian por las de `costos.py` o `vecinos.py` |
| Otra política de gasto | `plan_gasto` (y su nombre en `POLITICAS`) |
| Un caso de control nuevo | Un `.json` en `casos/control/` con `variantes` y `control_esperado` (§7) |

## 6. Pasos de ejecución

Requisito: Python 3.10 o superior. La solución solo usa la biblioteca estándar; `matplotlib` y `numpy` hacen falta únicamente para los experimentos del informe. Todos los comandos se ejecutan desde la carpeta del proyecto (la que contiene `src/` y `casos/`); en Windows, si `python` no se reconoce, usar `py`.

1. **(Opcional) Comprobar la instalación:** `python -m unittest discover -s tests` → `Ran 85 tests … OK` (unos 6 segundos).
2. **Agregar los casos:** copiar cada `.json` de la profesora, sin modificarlo, a `casos/`. Si no trae categorías o datos de las variantes, se generan al leerlo.
3. **Ejecutar:** `python src/ejecutar_casos.py`. Por cada caso imprime la solución base y una línea por variante, con su objetivo, utilidad, tiempo y si cumple.
4. **Revisar:** `resultados/resumen.md` (una fila por caso y por variante), `resultados/<caso>/traza.md` (base) y `resultados/<caso>/variante_*/traza.md`.
4b. **Casos de control:** `python src/ejecutar_casos.py --casos casos/control --salida resultados/control` (o uno: `--casos casos/control/control_vecinos.json`). Cada caso corre la base y sus piezas, y compara sus números esperados.
5. **(Opcional) Experimentos y gráficas:** `pip install -r requirements.txt` y `python Informe/code/experimentos.py` (3 a 5 minutos; `--grupos base exactos costos rondas vecinos` para correr solo algunos).
6. **(Opcional) Recompilar el informe:** `cd Informe` y `pdflatex main.tex` (tres veces, para el índice y las referencias).

Opciones de `src/ejecutar_casos.py`: `--casos` (archivos o carpetas), `--salida` (carpeta de resultados), `--repeticiones` (mediana del tiempo, 5 por defecto), `--utilidad log|raiz|saturada`, `--sin-optimo` y `--variantes costos rondas vecinos | ninguna`. El programa termina con código 0 si todos los casos y variantes cumplen, y con 1 si alguno no cumple o no se pudo leer.

## 7. Formatos de entrada

**Formato de la profesora** (se reconoce por la clave `parametros`; `categorias` es opcional):

```json
{
  "parametros": {"numero_nodos": 3, "cupo_participantes_por_ronda_k": 2, "presupuesto_ruido_por_ronda_B": 6},
  "funcion_utilidad": {"tipo": "log"},
  "nodos": [{"id": "N1", "coeficiente_utilidad": 4.0, "categorias": ["K1", "K2", "K3", "K4"]}]
}
```

Si un nodo no trae `categorias` (como en el archivo de la profesora), `io_casos.py` las genera en una copia en memoria con `generador.completar_categorias` (semilla 36921, universo 20, entre 3 y 7 por nodo): son las mismas que escribe `src/completar_categorias.py`, el archivo no se modifica y la salida lo declara en `origen_categorias`. u_i(x) = w_i·ln(1 + x) con w_i = `coeficiente_utilidad` (supuesto de modelado). También se puede usar `raiz` o `saturada`, con `funcion_utilidad` o con `--utilidad`.

**Datos de las variantes (opcionales).** Van en `parametros` o en la raíz del JSON (los parámetros) y en cada nodo (los datos por nodo). Si faltan, se generan y la salida declara el origen de cada uno.

| Variante | Clave (nombres alternativos) | Si falta |
|---|---|---|
| Costos | nodo: `costo_participacion` (`costo`, `cost`) | entero al azar entre 1 y 5, semilla 36922 |
| Costos | `presupuesto_participacion_L` (`presupuesto_participacion`, `L`) | L = k · costo promedio, redondeado |
| Rondas | `numero_rondas_T` (`numero_rondas`, `rondas`, `T`) | T = 5 |
| Rondas | `probabilidad_falla_q` (`probabilidad_falla`, `p_falla`, `q`) | q = 0.2 |
| Rondas | `presupuesto_total_rondas_B` (`presupuesto_total_rondas`, `presupuesto_total_B`): el B de las T rondas | T × (presupuesto por ronda del caso): 150 en el caso de la profesora |
| Rondas | `semilla_fallas` | 36923 |
| Rondas | nodo: `presupuesto_ruido_total` (`presupuesto_total`, `epsilon_total`), o `presupuesto_ruido_total_por_nodo` para todos | ⌈B/(2k)⌉ con el B total (15 en el caso de la profesora) |
| Rondas | `fallas_por_ronda` (`fallas`): `{"2": ["N03"], "3": ["N03", "N07"]}`, o nodo: `rondas_caido: [2, 3]` | cada nodo caído con probabilidad q en cada ronda, con la semilla |
| Grafo | `efecto_vecinos_gamma` (`efecto_vecinos`, `gamma`) | γ = 0.1 (se usa en los dos casos, aditivo y competencia) |
| Grafo | `aristas` (`conexiones`): `[["N01", "N02"], ["N01", "N05", 0.5]]`, o nodo: `vecinos: ["N02", {"id": "N05", "peso": 0.5}]` | grafo aleatorio, cada par con probabilidad 4/(N − 1), semilla 36924, pesos 1 |
| Control | `variantes`: lista con `costos`, `rondas`, `vecinos`, `coeficientes` | se corren las tres variantes y la comparación |
| Control | `control_esperado`: `{"costos": {...}, "rondas": {...}, "vecinos": {...}}` con los números que debe reproducir | sin comparación |

Ejemplo con todos los datos:

```json
{
  "parametros": {"numero_nodos": 3, "cupo_participantes_por_ronda_k": 2, "presupuesto_ruido_por_ronda_B": 6,
                 "presupuesto_participacion_L": 7, "numero_rondas_T": 3, "probabilidad_falla_q": 0.1,
                 "presupuesto_total_rondas_B": 18, "semilla_fallas": 7, "efecto_vecinos_gamma": 0.2},
  "fallas_por_ronda": {"2": ["N3"]},
  "aristas": [["N1", "N2"], ["N2", "N3", 0.5]],
  "nodos": [{"id": "N1", "coeficiente_utilidad": 4.0, "categorias": ["K1", "K2"], "costo_participacion": 3, "presupuesto_ruido_total": 10},
            {"id": "N2", "coeficiente_utilidad": 6.0, "categorias": ["K2", "K3"], "costo_participacion": 4, "presupuesto_ruido_total": 10},
            {"id": "N3", "coeficiente_utilidad": 5.0, "categorias": ["K4"], "costo_participacion": 2, "presupuesto_ruido_total": 10}]
}
```

**Formato extendido** (propio; cada nodo con su utilidad y un tope opcional por ronda):

```json
{"nombre": "ej01", "k": 3, "B": 20,
 "nodos": [{"id": 0, "cobertura": [1, 5, 7], "utilidad": {"tipo": "log", "a": 3.0}, "cap": 20}]}
```

**Caso de control** (formato extendido con las dos claves de control; es `casos/control/control_vecinos.json`, el de la guía). `tabla` da las ganancias marginales: uA = (0, 6, 7) son las ganancias 6 y 1.

```json
{"nombre": "control_vecinos", "variantes": ["vecinos"], "k": 2, "B": 2,
 "efecto_vecinos_gamma": 1, "aristas": [["A", "B"]],
 "nodos": [{"id": "A", "cobertura": [0], "utilidad": {"tipo": "tabla", "ganancias": [6, 1]}},
           {"id": "B", "cobertura": [1], "utilidad": {"tipo": "tabla", "ganancias": [5, 4]}}],
 "control_esperado": {"vecinos": {
     "competencia": {"voraz": {"reparto": {"A": 2, "B": 0}, "utilidad": 7},
                     "optimo": {"reparto": {"A": 0, "B": 2}, "utilidad": 9},
                     "heuristica": {"reparto": {"A": 0, "B": 2}, "utilidad": 9}},
     "aditivo": {"voraz": {"reparto": {"A": 1, "B": 1}, "utilidad": 13}, "optimo": {"utilidad": 13}}}}}
```

`comparar_control` recorre `control_esperado`: cada hoja (número, texto, lista o reparto completo) debe coincidir con el resultado (tolerancia relativa 1e−6). Cada comparación es un chequeo más («control: competencia.voraz.utilidad»), así que una diferencia marca el caso como **NO CUMPLE** y el programa termina con código 1. Claves que se pueden comparar: en costos, `seleccion`, `f`, `costo`, `eleccion`, `f_optimo`, `voraz_por_razon` y `mejor_individual`; en rondas, por política (`uniforme`, `concentrado`) `plan`, `utilidad_total`, `gastado_total`, `sin_gastar_final`, `f_total`, `gastado_por_ronda`, `arrastre_por_ronda`, y además `gana` y `caidos_por_ronda`; en el grafo, `aditivo.voraz`, `aditivo.optimo`, `competencia.voraz`, `competencia.heuristica` y `competencia.optimo` (cada uno con `reparto` y `utilidad`).

**Validación** (`ValueError` con un mensaje que nombra el caso y el nodo): JSON con forma de objeto; claves obligatorias; `numero_nodos` igual a la cantidad de nodos; 1 ≤ k ≤ N; B entero ≥ 0 (no se acepta `true`); ids únicos; coeficiente numérico finito > 0; categorías como **lista** de textos no vacía; utilidad creciente y cóncava; topes enteros ≥ 0. Variantes: costos > 0 en todos los nodos o en ninguno; L ≥ 0; T entero ≥ 1; q en [0, 1]; presupuesto total de las rondas entero ≥ 0; semilla entera; presupuestos por nodo enteros ≥ 0; rondas del calendario entre 1 y T con ids existentes; aristas entre ids existentes, sin lazos y con peso > 0; γ ≥ 0; `variantes` con piezas conocidas; `control_esperado` como objeto. Las claves desconocidas se ignoran.

**Datos de prueba de la segunda entrega** (formato de la profesora, en `casos/segunda_entrega/g2/`; se reconocen por `parametros.variante` o por las claves `aditivo` y `competencia`). Los lee `src/red/segunda_entrega.py` y los ejecuta `python src/segunda_entrega.py [archivos o carpetas] [--salida carpeta]`:

| Archivo | Claves | Cómo se traduce |
|---|---|---|
| `variante_1` (`costos_participacion`) | `presupuesto_participacion_W`; por nodo `costo_participacion` y `cubre` | L = W; f = elementos distintos de `cubre`; no hay reparto de ruido |
| `variante_2` (`rondas_con_fallas`) | `numero_rondas`, `cupo_participantes_por_ronda_k`, `presupuesto_ruido_B` (total de las rondas); `fallas.por_ronda`; por nodo `utilidad`, `presupuesto_total_nodo` y `cubre` | Las fallas se usan tal cual (no se sortean); `utilidad` es la tabla de valores u(0), u(1), … y se guarda como ganancias u(x+1) − u(x), que deben ser ≥ 0 y no crecientes; ε_i = `presupuesto_total_nodo`; desempate de la selección: u_i(1) − u_i(0) |
| `variante_3` (`aditivo` y `competencia`) | `presupuesto_ruido_B`, `gamma`, `grafo` (aristas `u`–`v`, no dirigidas, peso 1), `h` (solo aditivo); por nodo `utilidad` y `presupuesto_total_nodo` (tope) | Aditivo: cada unidad de i le suma γ·(h(x_i) − h(0)) a cada vecino, así que v_i(x) = u_i(x) − u_i(0) + γ·s_i·(h(x) − h(0)) (clase `ConBono`); sin `h`, el efecto es γ·x_i. Competencia: el modelo de siempre, y_j = max(0, x_j − γ Σ a_ij x_i) |

Por cada archivo escribe `resultados/segunda_entrega/<archivo>/traza.md` y `salida.json` con el resultado, el tiempo, la traza y los chequeos (costos: cabe en W, f ≤ óptimo, garantía ½(1 − 1/e), conteo de evaluaciones; rondas: gastado + sin gastar = B, reparto = DP con topes en cada ronda, presupuestos por nodo, ningún caído participa; grafo: aditivo = DP y = definición, heurística ≥ voraz y ≤ óptimo). Si a `ejecutar_casos.py` se le pasa uno de estos archivos, el mensaje de error indica el comando correcto.

## 8. Salidas

Por cada caso, en `resultados/<caso>/` (solución base):

| Archivo | Contenido |
|---|---|
| `salida.json` | Versión, parámetros, origen de las categorías, criterio de desempate, selección, f(A), reparto, utilidad, tiempos, óptimo exacto (si aplica), comparación con la DP y los 12 chequeos |
| `traza.json` | La traza completa en formato máquina: selección con la ganancia de **todos** los candidatos en cada paso, reparto unidad por unidad y verificación |
| `traza.md` | A. selección paso a paso (Δ, categorías nuevas, segundo mejor) · B. reparto unidad por unidad · C. verificación |
| `traza_seleccion.csv` | paso, nodo, ganancia_marginal, f_acumulada, categorias_nuevas |
| `traza_reparto.csv` | unidad, nodo, ganancia_marginal, unidades_del_nodo |

Y una subcarpeta por variante:

| Carpeta | Archivos | Qué tiene `traza.md` |
|---|---|---|
| `variante_costos/` | `salida.json` (`metodo_entregado`, `voraz_por_razon`, `mejor_individual`, `eleccion`, selección, f, reparto, referencias), `traza.json`, `traza.md`, `traza_seleccion.csv` (iteración, candidato, Δ, costo, razón, decisión, costo y f acumulados), `traza_reparto.csv` | A. costo y aporte de cada nodo · B. voraz por razón iteración por iteración · C. el mejor de los dos (lo entregado) y las referencias (enumeración y exacto) · D. reparto · control · E. verificación |
| `variante_rondas/` | `salida.json` (fallas por ronda, `politicas` con el plan, las rondas y los totales de cada una, `comparacion` con las mismas fallas y Monte Carlo), `traza.json`, `traza.md`, `rondas.csv` (política, ronda, caídos, elegidos, f, b_t, entra, a_t, s_t, sale, utilidad), `traza_reparto.csv` (política, ronda, unidad, nodo, ganancia, unidades, tope), `montecarlo.csv` | A. fallas y plan · B y C. resumen por ronda de cada política · D. Monte Carlo · E. selección y reparto de cada ronda · control · F. verificación |
| `variante_vecinos/` | `salida.json` (`aditivo` y `competencia`, con voraz, heurística, óptimo y sensibilidad a γ), `traza.json`, `traza.md`, `traza_aditivo.csv`, `traza_competencia.csv` (ganancia total, propia y de los vecinos), `aristas.csv`, `sensibilidad_gamma.csv` (si el caso es pequeño) | A. selección · B. caso aditivo (bono de cada nodo, reparto unidad por unidad, comparación con el base) · C. competencia (voraz unidad por unidad, los tres candidatos de la heurística, presupuestos efectivos, sensibilidad a γ) · control · D. verificación |

Los casos de control escriben lo mismo en `resultados/control/<caso>/` (la base y la pieza que les corresponde), con la sección «Caso de control: números esperados frente a obtenidos» en la `traza.md` de la pieza.

Y la comparación con la utilidad de los coeficientes:

| Carpeta | Archivos | Qué tiene `traza.md` |
|---|---|---|
| `modelo_coeficientes/` | `salida.json`, `traza.md`, `traza_seleccion.csv` (paso, nodo, ganancia de F, F acumulada, unidades) | Ficha (grupo, F del voraz, óptimo por DP) · A. selección voraz sobre F · B. reparto · C. comparación con la cobertura · D. 6 chequeos (incluye DP = fuerza bruta) |

Se omite con `--sin-coeficientes`. Además, `resultados/resumen.md`, `resumen.csv`, `resumen_variantes.csv` y `resumen_coeficientes.csv`. **Tiempo:** mediana de `--repeticiones` (5 por defecto) sin trazas, con `time.perf_counter`; en costos es el del voraz modificado más el reparto, en rondas el de las T rondas de cada política (y su suma), y en el grafo el de la selección, el voraz aditivo y la heurística de la competencia (cada uno por separado en `salida.json`). Código de salida: 0 si todo cumple y no hubo casos inválidos; 1 en otro caso.

## 9. Verificación de restricciones

**Solución base (12 chequeos):**

| # | Chequeo | Qué garantiza |
|---|---|---|
| 1 | \|A\| = k | Cupo respetado |
| 2 | Nodos de A válidos y sin repetir | Selección bien formada |
| 3 | f(A) de la traza = f(A) recalculada | La cuenta incremental es correcta |
| 4 | Ganancias de la selección no crecientes | Submodularidad observada |
| 5 | f(voraz) ≥ (1 − 1/e)·f(óptimo) | Garantía, cuando se calculó el óptimo |
| 6 | x_i entero ≥ 0 | Reparto factible |
| 7 | x_i = 0 si el nodo no participa | Solo reciben los elegidos |
| 8 | Σ x_i ≤ B (y x_i ≤ tope) | Presupuesto respetado |
| 9 | Utilidad recalculada coincide | La suma reportada es correcta |
| 10 | Ganancias del reparto no crecientes | Concavidad observada |
| 11 | Ninguna transferencia de una unidad mejora | Optimalidad: con u_i cóncavas, equivale al óptimo global |
| 12 | No sobra presupuesto que algún nodo aproveche | No se dejan unidades útiles sin usar |

**Variantes:**

| Variante | Chequeos propios (además de los del reparto) |
|---|---|
| Costos (15) | costo de A ≤ L · f reportada = recalculada · razones del voraz no crecientes · lo entregado = mejor entre voraz por razón e individual · evaluaciones = N'(N'+1)/2 + N' · f ≥ ½(1 − 1/e)·f* cuando se conoce f* · reparto = programación dinámica |
| Rondas (21 por política, más 1) | En cada ronda: \|A_t\| = k_t = min(k, \|E_t\|); nodos elegibles; ningún caído participa; garantía de la selección; Σ x ≤ a_t y x_i ≤ R_i(t); reparto = programación dinámica con topes. En total: el plan sigue la fórmula y suma B; a_t = b_t + c_{t−1} y c_t = a_t − s_t ≥ 0; gastado + sin gastar = B; nadie gasta más que su presupuesto total; restante = total − gastado. Y las fallas salen de la semilla o del calendario |
| Grafo (19 o 20) | Aditivo: reparto válido; U del voraz = U con la definición; ganancias no crecientes; voraz = programación dinámica (y = fuerza bruta si es pequeño); no pierde frente al base; γ = 0 → base. Competencia: repartos válidos; U recalculada; montículo = ingenuo; heurística ≥ voraz y ≥ mayor potencial; γ = 0 → base; exacto ≥ heurística; OPT ≤ min(n, B)·p* |
| Casos de control | Un chequeo por número de `control_esperado` (11 en costos, 14 en rondas, 9 y 3 en el grafo) |

## 10. Pruebas automáticas

`python -m unittest discover -s tests -v` (o `python -m pytest -q`): **85 pruebas**, solo biblioteca estándar.

| Archivo y grupo | Pruebas | Qué comprueban |
|---|---|---|
| `test_proyecto.py` · Reparto | 4 | Voraz = DP en 300 instancias (con y sin topes); B = 0; utilidades crecientes y cóncavas; una utilidad **no** cóncava rompe el voraz (3 frente a 11) |
| `test_proyecto.py` · Selección | 10 | Cota 1 − 1/e frente a fuerza bruta; desempate por peso; contraejemplo 5 frente a 6; exacto = C(N, k) evaluaciones; voraz = kN − k(k−1)/2 evaluaciones; traza coherente; monotonía y submodularidad; reducción desde Cobertura Máxima (150 instancias); k inválido |
| `test_proyecto.py` · Entrada, verificación, caso de la profesora, línea de comandos, versión | 19 | Formatos y validación; categorías generadas sin modificar el archivo; detección de repartos no óptimos; resultado publicado; ejecución completa; misma versión en todos lados |
| `test_variantes.py` · Costos | 7 | Exacto = fuerza bruta (200); garantías 0.316 y 0.632 (300); conteo de evaluaciones; razones no crecientes; los dos contraejemplos; se entrega el voraz modificado; costos unitarios con L = k = selección base |
| `test_variantes.py` · Grafo, aditivo | 4 | Voraz = fuerza bruta sobre la definición y = DP (250); γ = 0 o sin aristas = base; bono lineal; el efecto sumado al presupuesto no es exacto (3.5 frente a 4) |
| `test_variantes.py` · Grafo, competencia | 7 | El control de la guía sin empates; montículo = ingenuo (300); exacto = fuerza bruta y C(B+n, n) hojas (150); heurística ≥ voraz, ≥ base, ≥ potencial, ≤ óptimo y su cota (300); γ = 0 = base; con γ ≥ 1 los que rinden son independientes (300); reducción desde Conjunto Independiente (60 grafos) |
| `test_variantes.py` · Rondas | 7 | Fórmulas del plan (200); fallas reproducibles y con frecuencia q; invariantes del arrastre y DP con topes (120); una ronda sin fallas = base; sin fallas el uniforme es el mejor plan (40); ninguna política domina (18/17 y 9/10); presupuesto por defecto |
| `test_variantes.py` · Entrada, caso de la profesora, controles, línea de comandos | 14 | Datos sintéticos declarados; datos leídos; claves de control; datos inválidos; las tres variantes cumplen; resultados publicados; los cuatro controles y uno que no coincide; carpetas de variantes y de controles; `--variantes ninguna` |
| `test_segunda_entrega.py` · Datos de prueba de la segunda entrega | 7 | Reconoce el formato; tabla de valores u(x) creciente y cóncava; resultados de las variantes 1, 2 y 3; aditivo con h: voraz = DP y = definición (150 instancias); línea de comandos |
| `test_conjunta.py` · Modelo con coeficientes | 6 | F monótona y submodular; voraz rápido = voraz que recalcula F; DP = fuerza bruta y conteo exacto de pasos; misma forma → los k mayores coeficientes; caso de la profesora; línea de comandos |

Calidad estática: `ruff check .` y `mypy src/red` sin errores.

## 11. Validación experimental

`python Informe/code/experimentos.py` mide 19 experimentos de 6 o 7 tamaños (semillas fijas). Cada punto es la mediana de 5 o 7 mediciones tomadas en vueltas que **intercalan** los tamaños (si la máquina se pone lenta unos segundos, el retraso cae en una vuelta de varios tamaños y la mediana lo descarta), tras una ejecución de calentamiento por tamaño y un calentamiento general, con el recolector de basura apagado. Luego ajusta t ≈ c·T(n) por mínimos cuadrados y guarda `Informe/img/*.png` y `Informe/code/experimentos*.csv`. El análisis está en la sección 11 del informe y, para cada pieza de la segunda entrega, en la subsección «Medición» de su sección (6, 7 y 8).

| Experimento | T(n) teórico | R² | Medido / teórico (último tamaño frente al primero) |
|---|---|---|---|
| Reparto vs B | N + B ln N | 0.9956 | ×30.4 / ×31.6 |
| Reparto vs N (B = 20N) | N + 20N ln N | 0.9748 | ×145 / ×46.5 (memoria del montículo; ver `diagnostico_heap.py`). Las comparaciones contadas crecen ×45.4 frente a ×46.6 de B log₂ N (`conteo_operaciones.py`) |
| Selección vs N | N·k | 0.9963 | ×33.5 / ×32.0 |
| Selección vs k | kN − k(k−1)/2 | 0.9985 | ×35.6 / ×31.7 (empates tardíos; ver `diagnostico_empates.py`) |
| Selección exacta (k = N/2) | C(N, N/2) | 0.9991 | ×3169 / ×2639 |
| Reparto por DP | N(B+1)(B+2)/2 | 0.9997 | ×818 / ×915 |
| Costos: voraz modificado (entregado) | N(N+1)/2 + N | 0.9999 | ×1022 / ×1001 |
| Costos: enumeración parcial (referencia) | E(N) ~ N⁵/12 | 0.9987 | ×633 / ×980 |
| Costos: exacto (referencia) | 2^N | 0.9985 | ×1295 / ×1024 |
| Rondas vs T (B = 100T) | T(Nk + N) + B ln k | 0.9995 | ×33.2 / ×32.0 |
| Rondas vs N | T(Nk + N) + B ln k | 0.9995 | ×31.7 / ×30.8 |
| Rondas vs B | T(Nk + N) + B ln k | 1.0000 | ×30.3 / ×29.4 |
| Aditivo vs B | n + m + B ln n | 0.9998 | ×26.6 / ×30.9 |
| Aditivo vs n (B = 10n) | n + m + B ln n | 0.9952 | ×59.3 / ×47.4 (memoria del montículo) |
| Competencia, voraz vs B | B ln(n + Bd²) | 0.9968 | ×42.3 / ×42.9 |
| Competencia, voraz vs n (B = 2n) | B ln(n + Bd²) | 0.9920 | ×60.9 / ×43.4 (nodos de más grado y memoria; ver `diagnostico_vecinos.py`) |
| Competencia, voraz vs grado d | nd + B(1+d+d²)(1+d) | 0.9915 | ×51.7 / ×82.6 |
| Competencia, heurística vs n (B = 2n) | B ln(n + Bd²) | 0.9943 | ×80.0 / ×43.4 |
| Competencia, exacto vs B (n = 4) | C(B+4, 4) | 0.9997 | ×603 / ×635 |

Los tiempos dependen de la máquina; lo que se compara es el crecimiento.

## 12. Limitaciones

1. La utilidad conjunta implementada es la cobertura sin pesos, y la forma u_i(x) = w_i·ln(1 + x) es un supuesto de modelado; se cambia con `--utilidad`. `modelo_coeficientes/` la compara con la utilidad del mejor reparto, que usa solo los coeficientes pero vuelve el problema pseudo-polinomial (informe §5.3).
2. Las categorías, los costos, las rondas, las fallas y las relaciones del caso de la profesora son sintéticos (semillas 36921 a 36924), porque la entrada no los trae; el resultado depende de ellos. Si llegan en el archivo, se usan en lugar de generarlos. La guía resume cada variante en una línea; donde no da la fórmula exacta (cómo fallan los nodos, cómo se mueve la curva en la competencia) se usó la más simple que reproduce sus números, declarada en el informe.
3. Selección y reparto se resuelven en secuencia, así que no se garantiza el óptimo conjunto: en el caso de la profesora el programa entrega 99.58 y el mejor grupo con cobertura completa llega a 107.04.
4. En las rondas, cada ronda decide sin mirar las siguientes: cuando los presupuestos por nodo se agotan, las rondas quedan acopladas y no hay garantía para el plan de T rondas (sí para cada ronda). Cuál política gana depende de q, de la concavidad y de qué tan justos son los presupuestos; por eso se comparan con las mismas fallas y en Monte Carlo.
5. En la competencia, la heurística no siempre llega al óptimo (en el caso de la profesora con γ = 0.25, razón 0.91) y su garantía demostrada es débil; con γ ≥ 1 no puede haber una mucho mejor en tiempo polinomial salvo que P = NP. El exacto solo es viable con n y B pequeños.
6. El presupuesto es entero y las cotas del reparto son pseudo-polinomiales.
7. Los óptimos exactos solo se calculan en casos pequeños (C(N, k) ≤ 500 000; k·B² ≤ 3·10⁶; cota de grupos factibles ≤ 2·10⁶; repartos de la competencia ≤ 400 000); si no, se entrega el aproximado con su garantía sin compararlo con el óptimo. La enumeración parcial se calcula como referencia si hace ≤ 3·10⁶ evaluaciones, y el Monte Carlo de las rondas solo si cabe en unos 2·10⁷ pasos.
8. Las utilidades son de punto flotante y las comparaciones usan una tolerancia de 1e−9.
