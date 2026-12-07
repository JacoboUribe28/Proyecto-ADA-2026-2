# Manual de usuario · Proyecto ADA 2026-2 (Red)

> **Autor:** Jacobo Uribe Montoya · **Código:** 36921 · **Versión:** 3.0.0 (archivo `VERSION`)
> Análisis y Diseño de Algoritmos 2026-2 · Universidad de Caldas

Este manual explica cómo **usar** el programa sin entrar en el código. Cómo funciona por dentro está en el [manual técnico](manual_tecnico.md).

**Índice:** [1 Qué hace](#1-qué-hace) · [2 Antes de empezar](#2-antes-de-empezar) · [3 Primer uso](#3-primer-uso-en-tres-pasos) · [4 Leer los resultados](#4-cómo-leer-los-resultados) · [5 Tutorial](#5-tutorial-un-caso-de-tres-nodos) · [6 Casos de la profesora](#6-casos-de-la-profesora) · [6b Casos de control](#6b-casos-de-control) · [7 Caso propio](#7-escribir-un-caso-propio) · [8 Opciones](#8-opciones) · [9 Problemas](#9-solución-de-problemas) · [10 Preguntas](#10-preguntas-frecuentes) · [11 Chuleta](#11-chuleta-de-comandos)

---

## 1. Qué hace

Una red de N nodos entrena un modelo en conjunto, y en cada ronda hay que decidir dos cosas:

- **Quiénes participan.** Solo caben k nodos. Cada nodo aporta ciertas **categorías de datos** (K01, K07…) y unas se repiten entre nodos. El programa elige los k nodos que juntos cubren **más categorías distintas**.
- **Cuánto presupuesto recibe cada uno.** Hay B unidades de presupuesto de ruido, y cada unidad extra le sirve un poco menos a un mismo nodo. El programa las reparte para obtener la **mayor utilidad total**.

Además resuelve tres **variantes** del problema:

| Variante | Qué cambia |
|---|---|
| **Costos** | Participar le cuesta distinto a cada nodo y hay un presupuesto de participación L en lugar de un cupo fijo k. Se entrega el mejor entre «elegir por categorías nuevas por unidad de costo» y «el mejor nodo solo» |
| **Rondas** | La decisión se repite en T rondas; en cada una, cada nodo falla con probabilidad q. Hay un presupuesto total para las T rondas y se comparan dos formas de gastarlo: parejo (uniforme) o más al principio (concentrado). Lo que una ronda no gasta pasa a la siguiente |
| **Grafo** | Los nodos están conectados: dar presupuesto a uno mueve la curva de sus vecinos. En el caso **aditivo** la sube (los ayuda); en el de **competencia** la corre (les quita) |

Para cada caso entrega la decisión, el tiempo, una **traza** paso a paso y la **verificación** de las condiciones del problema, para la solución base y para cada variante.

## 2. Antes de empezar

| Necesito | Para qué | Cómo comprobarlo |
|---|---|---|
| Python 3.10 o superior | Todo | `python --version` |
| Nada más | Ejecutar casos y pruebas | Solo usa la biblioteca estándar |
| `matplotlib` y `numpy` (opcional) | Gráficas de tiempo | `pip install -r requirements.txt` |

**Obtener el proyecto.** En GitHub: **Code → Download ZIP**, y descomprimir. Después, abrir una terminal **dentro de la carpeta del proyecto** (la que tiene `README.md`, `src/` y `casos/`). En Windows: abrir la carpeta, escribir `cmd` en la barra de direcciones y presionar Enter. Si `python` no se reconoce, usar `py` en todos los comandos.

## 3. Primer uso en tres pasos

**Paso 1 · Comprobar que todo funciona**

```bash
python -m unittest discover -s tests
```

Debe terminar con `Ran 85 tests … OK` (unos 6 segundos).

**Paso 2 · Ejecutar el caso de la profesora**

```bash
python src/ejecutar_casos.py
```

```
Proyecto ADA 2026-2 v3.0.0 · Jacobo Uribe Montoya (36921)
  entrada_G2_red_15_nodos: N=15 k=5 B=30 | f(A)=20 | utilidad=99.5821 | 0.019 ms | cumple
    variante costos: f = 20 (óptimo 20); costo 16 de L = 16; voraz por razón | utilidad=112.1765 | 0.039 ms | cumple
    variante rondas: uniforme 486.3461 vs concentrado 471.7843 (gana uniforme); sin gastar 0 / 0 | utilidad=486.3461 | 0.171 ms | cumple
    variante vecinos: gamma = 0.1; aditivo 104.3133 (óptimo 104.3133); competencia voraz 89.4772, heurística 92.0395, óptimo 92.0395 | utilidad=92.0395 | 0.173 ms | cumple
    modelo con coeficientes: N10 N04 N12 N06 N08 | F=112.6900 (óptimo 112.6900) | cumple
Resultados en .../resultados
```

Los tiempos cambian según el equipo. La palabra que importa es **cumple**, en las cinco líneas. La última es una comparación, no una variante: resuelve el mismo caso con una utilidad conjunta que usa solo los coeficientes (ver la sección 4).

**Paso 3 · Ver los resultados.** Abrir `resultados/resumen.md` y las trazas `resultados/entrada_G2_red_15_nodos/traza.md` y `…/variante_*/traza.md`. En GitHub o en VS Code se ven como tablas.

## 4. Cómo leer los resultados

```
resultados/
├── resumen.md · resumen.csv · resumen_variantes.csv · resumen_coeficientes.csv
├── control/                          ← los casos de control (sección 6b)
└── entrada_G2_red_15_nodos/
    ├── traza.md                      ← solución base: para leer y explicar
    ├── salida.json · traza.json      ← lo mismo en formato máquina
    ├── traza_seleccion.csv · traza_reparto.csv
    ├── variante_costos/              ← traza.md, salida.json, traza.json, CSV
    ├── variante_rondas/              ← traza.md, salida.json, traza.json, rondas.csv, traza_reparto.csv, montecarlo.csv
    ├── variante_vecinos/             ← traza.md, salida.json, traza.json, traza_aditivo.csv, traza_competencia.csv, aristas.csv
    └── modelo_coeficientes/          ← comparación: traza.md, salida.json, traza_seleccion.csv
```

Cada `traza.md` empieza con una **ficha** del caso (datos, de dónde salen, resultado, tiempo y si cumple todo) y sigue con sus partes:

| Traza | Partes | En el caso de la profesora |
|---|---|---|
| Base | **A** selección (Δ = categorías **nuevas** de cada elegido) · **B** reparto (g = lo que aporta cada unidad) · **C** verificación | N04, N15, N14, N13, N06 cubren 20 de 20; reparto 7-5-6-5-7; 12 chequeos |
| Costos | **A** costo y aporte de cada nodo · **B** voraz por razón (Δ/costo), con qué se agrega y qué se descarta · **C** el mejor de los dos (lo que se entrega) y las referencias · **D** reparto · **E** verificación | 7 nodos con costo 16 = L cubren 20 de 20; 15 chequeos |
| Rondas | **A** fallas y plan de gasto · **B** y **C** resumen por ronda de cada política (caídos, elegidos, lo planeado, lo que entra de antes, lo disponible, lo gastado, lo que pasa a la siguiente) · **D** comparación con muchas trayectorias de fallas · **E** detalle de cada ronda · **F** verificación | Con las mismas fallas, uniforme 486.35 y concentrado 471.78; en la ronda 2 del concentrado pasan 15 unidades a la 3; 43 chequeos |
| Grafo | **A** selección · **B** caso aditivo (bono de cada nodo y reparto) · **C** caso de competencia (voraz unidad por unidad, los tres candidatos de la heurística y el óptimo) · **D** verificación | Aditivo 104.3133 (óptimo); en la competencia el voraz deja fuera a N13 (89.48) y la heurística llega al óptimo (92.04); 19 chequeos |
| Modelo con coeficientes | **A** selección voraz sobre F (cuánto sube la mejor utilidad del reparto al agregar cada nodo) · **B** reparto · **C** comparación con la cobertura · **D** verificación | Elige N10, N04, N12, N06 y N08 (los cinco mayores coeficientes), utilidad 112.69 = óptimo; cubre 15 de 20 categorías; 6 chequeos |

Las columnas Δ y g nunca suben de una fila a la siguiente: cada nodo o unidad nueva aporta igual o menos que la anterior. Es lo esperado (en costos lo que no sube es la razón Δ/costo).

En `resumen.md`, **f óptimo** solo aparece en casos pequeños: si hay demasiadas combinaciones, no se calcula y queda vacío.

## 5. Tutorial: un caso de tres nodos

`casos/ejemplos/ej00_tres_nodos.json`:

| Nodo | Categorías | Coeficiente |
|---|---|---|
| N1 | K1, K2, K3, K4 | 4.0 |
| N2 | K1, K2, K5 | 6.0 |
| N3 | K3, K4, K6 | 5.0 |

Con k = 2 y B = 6.

**1 · Ejecutar en una carpeta de prueba** (así no se toca `resultados/`):

```bash
python src/ejecutar_casos.py --casos casos/ejemplos/ej00_tres_nodos.json --salida resultados_tutorial
```

```
  ej00_tres_nodos: N=3 k=2 B=6 | f(A)=5 | utilidad=14.0511 | 0.008 ms | cumple
    variante costos: f = 6 (óptimo 6); costo 7 de L = 8; voraz por razón | utilidad=15.2492 | 0.013 ms | cumple
    variante rondas: uniforme 45.5260 vs concentrado 42.1288 (gana uniforme); sin gastar 6 / 6 | utilidad=45.5260 | 0.065 ms | cumple
    variante vecinos: gamma = 0.1; aditivo 14.6511 (óptimo 14.6511); competencia voraz 13.2337, heurística 13.2337, óptimo 13.2337 | utilidad=13.2337 | 0.039 ms | cumple
    modelo con coeficientes: N2 N3 | F=15.2492 (óptimo 15.2492) | cumple
```

**2 · Selección** (`resultados_tutorial/ej00_tres_nodos/traza.md`, parte A):

| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |
|---|---|---|---|---|---|
| 1 | N1 | 4 | K1, K2, K3, K4 | 4 | N2 (3) |
| 2 | N2 | 1 | K5 | 5 | N3 (1) |

N1 aporta más al principio. En el paso 2, N2 y N3 aportan solo una categoría nueva cada uno; empatan y gana N2 porque su coeficiente es mayor (6.0 frente a 5.0).

**3 · ¿Es lo mejor?** La ficha dice `Óptimo exacto f* = 6 (razón 0.8333)`: N2 y N3 juntos cubren las 6. El método rápido **no siempre** encuentra el óptimo, pero garantiza al menos el 63 %; aquí logró el 83 %.

**4 · Reparto** (parte B): las 6 unidades quedan N1 = 2 y N2 = 4 (utilidad 14.0511). N2 recibe más porque su coeficiente es mayor.

**5 · Con costos** (`variante_costos/traza.md`): el caso no trae costos, así que se generan N1 = 5, N2 = 4, N3 = 3 y L = 8. El programa mira las categorías nuevas **por unidad de costo**: primero N3 (3 por 3 = 1.0), después N2 (3 nuevas por 4 = 0.75, cabe: 3 + 4 = 7) y N1 ya no cabe. Después compara ese grupo (6 categorías) con el mejor nodo que cabe solo (N1, 4 categorías) y entrega el mejor: el grupo, que aquí es el óptimo.

**6 · Rondas y grafo.** En `variante_rondas/traza.md`: hay 6 × 5 = 30 unidades para cinco rondas y cada nodo puede gastar 8 en total. En la ronda 3 solo está vivo N2 y ya gastó sus 8, así que nadie participa y las 6 unidades pasan a la ronda 4; ahí solo puede participar N1, y lo que no gasta pasa a la 5. Al final quedan 6 unidades sin gastar, porque los tres nodos juntos solo pueden gastar 24. En `variante_vecinos/traza.md`, N1 y N2 son vecinos. En el caso aditivo, cada unidad de uno sube 0.1 la curva del otro: el reparto queda igual (N1 = 2, N2 = 4) y la utilidad sube de 14.0511 a 14.6511. En la competencia, cada unidad de uno le quita 0.1 de presupuesto efectivo al otro, y la utilidad baja a 13.2337 con el mismo reparto, que aquí sigue siendo el óptimo.

## 6. Casos de la profesora

1. Copiar el `.json` **tal como se recibió** en `casos/`. No hay que editarlo.
2. Ejecutar `python src/ejecutar_casos.py`. Se procesan todos los `.json` de `casos/` (no entra en `casos/ejemplos/`).

Si el caso **no trae categorías** (como `entrada_G2_red_15_nodos.json`), el programa las genera al leerlo, siempre iguales (semilla 36921, 20 categorías, entre 3 y 7 por nodo), sin modificar el archivo. Lo mismo con los datos de las variantes: costos (semilla 36922), rondas y fallas (semilla 36923) y relaciones entre nodos (semilla 36924). Cada traza dice de dónde salió cada dato («sintéticos…», «supuesto…» o «dado en el archivo de entrada»). Si el caso sí trae esos datos, se usan los suyos.

Para ver las categorías sintéticas en un archivo (opcional):

```bash
python src/completar_categorias.py casos/entrada_G2_red_15_nodos.json -o con_categorias.json
```

Si un caso tiene un error, se informa con `[ERROR]`, **los demás siguen** y el programa termina con código 1.

## 6b. Casos de control

La guía de la segunda entrega pide, para cada caso de control, el resultado, el tiempo y la traza, con semilla fija. Están en `casos/control/` y se ejecutan así:

```bash
python src/ejecutar_casos.py --casos casos/control --salida resultados/control
```

```
  control_costos: ... | cumple
    variante costos: f = 10 (óptimo 10); costo 10 de L = 10; mejor individual | ... | cumple
  control_rondas: ... | cumple
    variante rondas: uniforme 80.0000 vs concentrado 77.0000 (gana uniforme); sin gastar 0 / 0 | ... | cumple
  control_vecinos: ... | cumple
    variante vecinos: gamma = 1; aditivo 13.0000 (óptimo 13.0000); competencia voraz 7.0000, heurística 9.0000, óptimo 9.0000 | ... | cumple
  control_vecinos_aditivo: ... | cumple
    variante vecinos: gamma = 1; aditivo 26.0000 (óptimo 26.0000); ... | cumple
```

Cada archivo dice qué piezas le tocan y qué números debe dar; si alguno no coincide, la línea dice **NO CUMPLE**. En `resultados/control/<caso>/variante_*/traza.md` está la sección «Caso de control: números esperados frente a obtenidos». El de la guía es `control_vecinos.json`: dos nodos A y B, γ = 1, B = 2, uA = (0, 6, 7) y uB = (0, 5, 9). En la competencia el voraz da (2, 0) con utilidad 7, el óptimo es (0, 2) con 9 y la heurística llega a 9. Para correr uno solo: `python src/ejecutar_casos.py --casos casos/control/control_vecinos.json --salida resultados/control`.


## 6c. Datos de prueba de la segunda entrega

La profesora entregó archivos de prueba en otro formato (`variante_1.json`, `variante_2.json` y `variante_3.json` del grupo 2). Están sin modificar en `casos/segunda_entrega/g2/` y se ejecutan con otro programa:

```bash
python src/segunda_entrega.py                                     # los tres
python src/segunda_entrega.py casos/segunda_entrega/g2/variante_2.json   # uno solo
python src/segunda_entrega.py otra_carpeta/ --salida resultados_prueba   # archivos nuevos con el mismo formato
```

```
g2_variante_1: costos -> voraz por razón {N01, N08, N05, N02} f = 12 (costo 12); mejor individual {N05} f = 4; se devuelve voraz por razón: {N01, N08, N05, N02} f = 12, costo 12; óptimo f = 12  [5/5 chequeos]
g2_variante_2: rondas -> uniforme 344 (plan [5, 5, 5]), concentrado 326 (plan [7, 5, 3]); mismas fallas; gana uniforme  [8/8 chequeos]
g2_variante_3: grafo -> aditivo voraz 118 (DP 118); competencia voraz {N10: 2} = 16, heurística {N09: 2} = 18, óptimo 18  [4/4 chequeos]
```

La traza paso a paso queda en `resultados/segunda_entrega/<archivo>/traza.md`. Con archivos grandes (por ejemplo, 50 nodos) los exactos de referencia se omiten cuando no caben en el tiempo (exacto de costos con más de 2 000 000 de grupos factibles, enumeración parcial con más de 3 000 000 de evaluaciones, exacto de la competencia con más de 400 000 repartos) y la salida lo dice; los algoritmos entregados corren siempre. Si por error se le pasa uno de estos archivos a `ejecutar_casos.py`, el mensaje indica el comando correcto.

## 7. Escribir un caso propio

```json
{
  "parametros": {
    "numero_nodos": 3,
    "cupo_participantes_por_ronda_k": 2,
    "presupuesto_ruido_por_ronda_B": 6
  },
  "nodos": [
    {"id": "N1", "coeficiente_utilidad": 4.0, "categorias": ["K1", "K2", "K3", "K4"]},
    {"id": "N2", "coeficiente_utilidad": 6.0, "categorias": ["K1", "K2", "K5"]},
    {"id": "N3", "coeficiente_utilidad": 5.0, "categorias": ["K3", "K4", "K6"]}
  ]
}
```

| Campo | Regla |
|---|---|
| `numero_nodos` | Igual a la cantidad de nodos |
| `cupo_participantes_por_ronda_k` | Entero, al menos 1 y como mucho el número de nodos |
| `presupuesto_ruido_por_ronda_B` | Entero, 0 o más |
| `id` | Texto o entero, sin repetir |
| `coeficiente_utilidad` | Número mayor que 0 |
| `categorias` | **Lista** de textos, no vacía: `["K1"]`, no `"K1"` |
| `funcion_utilidad` (opcional) | `{"tipo": "log"}` (por defecto), `"raiz"` o `"saturada"` |

**Datos de las variantes (todos opcionales):**

| Para… | Agregar | Ejemplo |
|---|---|---|
| Costos | en cada nodo `costo_participacion`; en `parametros` `presupuesto_participacion_L` | `"costo_participacion": 3`, `"presupuesto_participacion_L": 7` |
| Rondas | en `parametros` `numero_rondas_T`, `probabilidad_falla_q`, `presupuesto_total_rondas_B`, `semilla_fallas`; en cada nodo `presupuesto_ruido_total` | `"numero_rondas_T": 4`, `"probabilidad_falla_q": 0.3`, `"presupuesto_total_rondas_B": 20` |
| Fallas fijas | en la raíz `fallas_por_ronda` (qué nodos están caídos en cada ronda) | `"fallas_por_ronda": {"2": ["N3"]}` |
| Grafo | en la raíz `aristas` (pares de ids, con peso opcional); en `parametros` `efecto_vecinos_gamma` | `"aristas": [["N1", "N2"], ["N2", "N3", 0.5]]`, `"efecto_vecinos_gamma": 1` |
| Caso de control | en la raíz `variantes` (piezas que corre) y `control_esperado` (números que debe dar) | ver `casos/control/` |

El manual técnico (§7) tiene un ejemplo completo y los nombres alternativos de cada clave. El nombre del archivo es el nombre del caso. Las claves que el programa no conoce se ignoran. Existe también un formato extendido, en el que cada nodo trae su propia utilidad y un tope.

## 8. Opciones

### `python src/ejecutar_casos.py`

| Opción | Qué hace | Por defecto |
|---|---|---|
| `--casos A B …` | Archivos `.json` o carpetas a ejecutar (no entra en subcarpetas como `casos/ejemplos/`) | `casos` |
| `--salida CARPETA` | Dónde guardar los resultados | `resultados` |
| `--variantes …` | Qué variantes ejecutar: `costos`, `rondas`, `vecinos` o `ninguna` (un caso de control corre solo las suyas) | las tres |
| `--sin-coeficientes` | No ejecutar el modelo de comparación con coeficientes | — |
| `--repeticiones N` | Veces que se mide el tiempo (se reporta la mediana) | 5 |
| `--utilidad log·raiz·saturada` | Forma de u_i para todos los casos de la profesora | `log` |
| `--sin-optimo` | No calcular los óptimos exactos (más rápido en casos grandes) | — |
| `--help` | Ver todas las opciones | — |

**Importante:** cada ejecución reescribe los resúmenes de la carpeta de salida. Para pruebas, usar `--salida resultados_algo`. Las carpetas `resultados_*` no se suben a Git.

### `python src/completar_categorias.py`

| Opción | Por defecto | Qué hace |
|---|---|---|
| `-o ARCHIVO` | (obligatoria) | Archivo nuevo con categorías (opcional: el programa ya las genera al leer el caso) |
| `--universo` | 20 | Cuántas categorías distintas existen |
| `--min` · `--max` | 3 · 7 | Categorías por nodo |
| `--semilla` | 36921 | Misma semilla, mismas categorías |
| `--reemplazar` | — | Reemplazar las categorías que ya existan |

## 9. Solución de problemas

| Mensaje o síntoma | Qué pasa | Qué hacer |
|---|---|---|
| `python` no se reconoce | Python no está en el PATH (Windows) | Usar `py`, o reinstalar marcando *Add Python to PATH* |
| `can't open file '…ejecutar_casos.py'` | La terminal no está en la carpeta del proyecto | Entrar a la carpeta que tiene `src/` y `casos/` |
| `No se encontraron casos .json` | La carpeta no tiene `.json` | Revisar la ruta de `--casos` |
| `'categorias' debe ser una lista de textos` | Se escribió `"K1"` en vez de `["K1"]` | Usar corchetes |
| `se exige 1 <= k <= N (k=16, N=15)` | El cupo es mayor que el número de nodos, o es 0 | Corregir `cupo_participantes_por_ronda_k` |
| `B debe ser un entero >= 0` | Presupuesto negativo, decimal o `true` | Usar un entero, p. ej. `30` |
| `numero_nodos=… pero la lista tiene … nodos` | El parámetro no coincide | Corregir `numero_nodos` |
| `hay 'id' de nodos repetidos` | Dos nodos con el mismo id | Cambiar uno |
| `coeficiente_utilidad debe ser un número > 0` | 0, negativo o texto | Usar un número positivo |
| `faltan costos de participación en los nodos …` | Unos nodos traen costo y otros no | Poner el costo en todos, o en ninguno |
| `la probabilidad de falla q debe estar en [0, 1]` | Probabilidad mal escrita (p. ej. 20 en vez de 0.2) | Usar un número entre 0 y 1 |
| `control: … NO` en una traza | El resultado no coincide con un número de `control_esperado` | Ver la sección «Caso de control» de la traza: dice qué se esperaba y qué salió |
| `la ronda '9' de fallas_por_ronda debe ser…` | El calendario nombra una ronda que no existe | Usar rondas entre 1 y T |
| `la arista (N01, N99) … usa un id inexistente` | La arista nombra un nodo que no está | Revisar los ids de `aristas` o `vecinos` |
| `Expecting value: line …` | El JSON está mal escrito | Revisar comas, llaves y comillas |
| `Ningún caso pudo ejecutarse` | Todos los casos tenían error | Leer los `[ERROR]` de arriba |
| `NO CUMPLE` en la terminal | Falló una verificación | Ver la parte de verificación de la `traza.md` correspondiente |
| `ModuleNotFoundError: matplotlib` | Falta la librería de gráficas | `pip install -r requirements.txt` |

## 10. Preguntas frecuentes

- **¿Por qué cambia el tiempo?** Depende del equipo; por eso se reporta la mediana. Los nodos y el reparto siempre salen iguales.
- **¿Siempre encuentra la mejor selección?** No siempre (§5), pero garantiza al menos el 63 % del óptimo; en el caso de la profesora coincide con el óptimo. El reparto base sí es siempre el mejor posible.
- **¿Y con costos?** Se entrega el mejor entre «elegir por categorías nuevas por unidad de costo» y «el mejor nodo solo», que garantiza al menos el 31.6 % del óptimo (½(1 − 1/e)). Mirar solo la razón categorías/costo puede fallar por mucho (el caso de control lo muestra: 3 contra 10); por eso se compara con el mejor nodo solo.
- **¿Cuál política de gasto es mejor en las rondas?** Depende. Sin fallas, la uniforme nunca pierde. Con fallas, la concentrada al inicio puede ganar, porque deja menos presupuesto para el final, cuando ya nadie puede gastarlo. En el caso de la profesora gana la uniforme; en el caso de control, en promedio, gana la concentrada desde q = 0.2.
- **¿Por qué en las rondas a veces queda presupuesto sin gastar?** Porque los nodos vivos ya gastaron su presupuesto total o porque en una ronda nadie puede participar. Lo que no se gasta pasa a la ronda siguiente; solo se pierde lo que queda al final.
- **¿Con el grafo el reparto sigue siendo el mejor posible?** En el caso aditivo, sí (está demostrado). En la competencia ya no: el voraz puede fallar (en el control de la guía da 7 cuando se puede 9) y por eso se usa una heurística, que en el control llega a 9 y en el caso de la profesora llega al óptimo.
- **¿Hay que tocar el código para un caso nuevo?** No: basta con el `.json`.
- **¿Qué pasa si hay empate?** Si dos nodos aportan las mismas categorías nuevas, gana el de mayor coeficiente; si también empatan, el que aparece primero en el archivo.
- **¿Por qué hay datos sintéticos?** La entrada de la profesora no trae categorías, costos, rondas ni relaciones. El programa los genera con semillas fijas al leer el caso y cada salida lo declara.
- **¿Por qué la selección no toma a N10, el nodo de mayor coeficiente?** Porque la selección busca categorías **distintas** y las de N10 ya las cubren otros nodos. En `modelo_coeficientes/` está la otra mirada: si la utilidad de un grupo es la de su mejor reparto, se eligen los cinco mayores coeficientes (con N10) y la utilidad sube a 112.69, pero se cubren 15 de las 20 categorías. Con esa utilidad el problema se resuelve exacto y ya no es NP-difícil (informe, §5.3).

## 11. Chuleta de comandos

| Quiero… | Comando |
|---|---|
| Probar la instalación | `python -m unittest discover -s tests` |
| Ejecutar los casos de la profesora (base y variantes) | `python src/ejecutar_casos.py` |
| Solo la solución base | `python src/ejecutar_casos.py --variantes ninguna` |
| Sin el modelo de comparación con coeficientes | `python src/ejecutar_casos.py --sin-coeficientes` |
| Solo una variante | `python src/ejecutar_casos.py --variantes rondas` |
| Los casos de control | `python src/ejecutar_casos.py --casos casos/control --salida resultados/control` |
| Ejecutar los ejemplos | `python src/ejecutar_casos.py --casos casos/ejemplos --salida resultados_ejemplos` |
| Un caso sin tocar `resultados/` | `python src/ejecutar_casos.py --casos mi_caso.json --salida resultados_prueba` |
| Otra utilidad | `python src/ejecutar_casos.py --utilidad raiz` |
| Ver las categorías sintéticas en un archivo | `python src/completar_categorias.py entrada.json -o salida.json` |
| Gráficas de tiempo | `python Informe/code/experimentos.py` |
| Leer el informe | Abrir `Informe/main.pdf` |
| Recompilar el informe | `cd Informe` y `pdflatex main.tex` (tres veces) |
| Regenerar los ejemplos | `python src/generar_casos_ejemplo.py` |
