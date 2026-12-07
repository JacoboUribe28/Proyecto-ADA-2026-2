"""VARIANTE 1 — Selección con costos de participación (presupuesto L en lugar de un cupo k fijo).

Problema SEL-C::

    max f(A)   sujeto a   c(A) = suma de c_j (j en A) <= L,   con c_j > 0

Con c_j = 1 y L = k se recupera la selección base, así que SEL-C también es NP-difícil.

La garantía 1 - 1/e del voraz por cupo NO se traslada a los costos: el voraz que ignora los costos y
el voraz que solo mira la razón Delta_j / c_j pueden quedar arbitrariamente lejos del óptimo (ver el
informe y las pruebas). Versiones correctas para cobertura con presupuesto (budgeted maximum coverage):

* ``seleccion_costos_voraz`` (voraz modificado; Khuller, Moss y Naor, 1999): el mejor entre el voraz por
  razón y el mejor nodo individual. Garantía f >= (1/2)(1 - 1/e) f* ~ 0.316 f*. N'(N'+1)/2 + N'
  evaluaciones, Theta(N'^2).
* ``seleccion_costos_enumeracion`` (enumeración parcial; KMN 1999, Sviridenko 2004): el mejor grupo
  factible de 1 o 2 nodos y cada grupo factible de 3 nodos completado con el voraz por razón.
  Garantía f >= (1 - 1/e) f*. O(N'^5) evaluaciones.
* ``seleccion_costos_exacta``: árbol incluir / no incluir con poda por costo; una hoja por grupo
  factible (a lo sumo 2^N). Solo como referencia en casos pequeños.

N' es el número de nodos con c_j <= L: los demás no caben ni solos y nunca se consideran.
"""

from __future__ import annotations

import math
from itertools import combinations
from typing import Any, Dict, List, Optional, Sequence, Tuple

EPS = 1e-9  # tolerancia para comparar sumas de costos reales con L
GARANTIA_VORAZ_MODIFICADO = 0.5 * (1 - 1 / math.e)  # ~ 0.316
GARANTIA_ENUMERACION = 1 - 1 / math.e  # ~ 0.632

PasoCostos = Dict[str, Any]


def candidatos_factibles(costos: Sequence[float], L: float) -> List[int]:
    """Nodos que caben solos en el presupuesto (c_j <= L). O(N)."""
    return [j for j, c in enumerate(costos) if c <= L + EPS]


def _validar(masks: Sequence[int], costos: Sequence[float], L: float, pesos: Optional[Sequence[float]]) -> None:
    if len(costos) != len(masks):
        raise ValueError(f"se esperaban {len(masks)} costos y llegaron {len(costos)}.")
    if any(not (c > 0) for c in costos):
        raise ValueError("los costos de participación deben ser > 0.")
    if not (L >= 0):
        raise ValueError("el presupuesto de participación L debe ser >= 0.")
    if pesos is not None and len(pesos) != len(masks):
        raise ValueError(f"se esperaban {len(masks)} pesos y llegaron {len(pesos)}.")


def _clave(f: int, A: Sequence[int], peso: Sequence[float]) -> Tuple[int, int, float]:
    """Orden entre soluciones: más cobertura; a igual cobertura, más nodos y más peso total
    (así, a igual f, se prefiere el grupo que más aprovecha el reparto de la Parte 1)."""
    return (f, len(A), sum(peso[j] for j in A))


def voraz_por_razon(
    masks: Sequence[int],
    costos: Sequence[float],
    L: float,
    pesos: Optional[Sequence[float]] = None,
    inicial: Sequence[int] = (),
    candidatos: Optional[Sequence[int]] = None,
    traza: Optional[List[PasoCostos]] = None,
    intercambio: bool = False,
    registro: Optional[Dict[str, Any]] = None,
) -> Tuple[List[int], int, float, int]:
    """Voraz por razón con descarte (procedimiento Greedy de Khuller, Moss y Naor).

    Con ``intercambio=True`` (regla 1 de la sustentación individual), al terminar se mejora el
    conjunto armado: se prueba sacar un nodo y meter otro que quepa en L; si f sube, se acepta el
    mejor de esos cambios y se repite hasta que ningún intercambio suba f. Si se da ``registro``, ahí
    quedan cuántos intercambios se probaron y cuáles se aceptaron.

    En cada iteración toma, entre los candidatos que quedan, el de mayor razón Delta_j / c_j (empate:
    mayor peso_j / c_j y luego menor índice). Si cabe en lo que queda de L, lo agrega; si no, lo
    descarta. Cada iteración saca un candidato, así que hay N' iteraciones y
    N' + (N'-1) + ... + 1 = N'(N'+1)/2 evaluaciones de la ganancia.

    Solo, NO tiene garantía constante (contraejemplo en el informe); la garantía es del voraz
    modificado (``seleccion_costos_voraz``) y de la enumeración parcial.

    Returns:
        ``(A, f(A), c(A), evaluaciones)``; A en orden de entrada (``inicial`` primero).
    """
    N = len(masks)
    peso = pesos if pesos is not None else [0.0] * N
    A = list(inicial)
    en_A = set(A)
    cubierto = 0
    for j in A:
        cubierto |= masks[j]
    gastado = sum(costos[j] for j in A)
    base = range(N) if candidatos is None else candidatos
    restantes = [j for j in base if j not in en_A and costos[j] <= L + EPS]
    evaluaciones = 0
    iteracion = 0
    while restantes:  # N' iteraciones
        iteracion += 1
        mejor, mejor_clave, mejor_g = -1, None, 0
        vistos: Dict[int, Tuple[int, float]] = {}
        for j in restantes:  # O(N') candidatos por iteración
            g = (masks[j] & ~cubierto).bit_count()
            evaluaciones += 1
            r = g / costos[j]
            if traza is not None:
                vistos[j] = (g, r)
            clave = (r, peso[j] / costos[j], -j)
            if mejor_clave is None or clave > mejor_clave:
                mejor, mejor_clave, mejor_g = j, clave, g
        restantes.remove(mejor)
        cabe = gastado + costos[mejor] <= L + EPS
        nuevas = masks[mejor] & ~cubierto
        if cabe:
            A.append(mejor)
            cubierto |= masks[mejor]
            gastado += costos[mejor]
        if traza is not None:
            traza.append(
                {
                    "iteracion": iteracion,
                    "nodo": mejor,
                    "ganancia": mejor_g,
                    "costo": costos[mejor],
                    "razon": mejor_g / costos[mejor],
                    "decision": "agregado" if cabe else "descartado",
                    "nuevas": nuevas if cabe else 0,
                    "costo_acumulado": gastado,
                    "f_acumulada": cubierto.bit_count(),
                    "candidatos": vistos,
                }
            )
    if intercambio:  # Regla 1: con el conjunto ya armado, sacar uno y meter otro que quepa.
        fuera = [j for j in base if costos[j] <= L + EPS]  # candidatos (los que caben solos)
        probados, aceptados = 0, []
        while True:
            f_actual = cubierto.bit_count()
            cambio: Optional[Tuple[Tuple[int, float, int, int], int, int, float]] = None
            for sale in A:
                resto = 0  # cobertura del conjunto sin el nodo que sale
                for j in A:
                    if j != sale:
                        resto |= masks[j]
                for entra in fuera:
                    if entra in A:
                        continue
                    costo_nuevo = gastado - costos[sale] + costos[entra]
                    if costo_nuevo > L + EPS:  # el que entra debe caber
                        continue
                    f_nuevo = (resto | masks[entra]).bit_count()
                    probados += 1
                    if f_nuevo > f_actual:
                        orden = (f_nuevo, -costo_nuevo, -sale, -entra)
                        if cambio is None or orden > cambio[0]:
                            cambio = (orden, sale, entra, costo_nuevo)
            if cambio is None:  # ningún intercambio sube f: termina
                break
            orden_c, sale, entra, costo_nuevo = cambio
            f_nuevo = orden_c[0]
            aceptados.append({"sale": sale, "entra": entra, "f_antes": f_actual, "f_despues": f_nuevo})
            A[A.index(sale)] = entra
            cubierto = 0
            for j in A:
                cubierto |= masks[j]
            gastado = costo_nuevo
            iteracion += 1
            if traza is not None:
                traza.append(
                    {
                        "iteracion": iteracion,
                        "nodo": entra,
                        "sale": sale,
                        "ganancia": f_nuevo - f_actual,
                        "costo": costos[entra],
                        "razon": (f_nuevo - f_actual) / costos[entra],
                        "decision": "intercambio",
                        "nuevas": 0,
                        "costo_acumulado": gastado,
                        "f_acumulada": f_nuevo,
                        "candidatos": {},
                    }
                )
        if registro is not None:
            registro.update({"probados": probados, "aceptados": aceptados})
    return A, cubierto.bit_count(), gastado, evaluaciones


def voraz_ignorando_costos(masks: Sequence[int], costos: Sequence[float], L: float) -> Tuple[List[int], int]:
    """Lo que NO sirve: el voraz del cupo aplicado sin mirar los costos (toma el mayor Delta_j que
    todavía cabe). Se incluye solo para mostrar, en las pruebas y en el informe, que la garantía
    1 - 1/e no se traslada: puede quedar arbitrariamente lejos del óptimo."""
    A: List[int] = []
    cubierto, gastado = 0, 0.0
    while True:
        mejor, mejor_g = -1, -1
        for j in range(len(masks)):
            if j not in A and gastado + costos[j] <= L + EPS:
                g = (masks[j] & ~cubierto).bit_count()
                if g > mejor_g:
                    mejor, mejor_g = j, g
        if mejor < 0:
            return A, cubierto.bit_count()
        A.append(mejor)
        cubierto |= masks[mejor]
        gastado += costos[mejor]


def seleccion_costos_voraz(
    masks: Sequence[int],
    costos: Sequence[float],
    L: float,
    pesos: Optional[Sequence[float]] = None,
    traza: Optional[List[PasoCostos]] = None,
) -> Tuple[List[int], int, Dict[str, Any]]:
    """Voraz modificado: el mejor entre el voraz por razón y el mejor nodo individual.

    Garantía (Khuller, Moss y Naor, 1999; demostración en el informe): si f es normalizada, monótona y
    submodular, f(A) >= (1/2)(1 - 1/e) f(A*) ~ 0.316 f(A*).

    Returns:
        ``(A, f(A), info)``; ``info`` trae el resultado del voraz por razón, el mejor individual, cuál
        se eligió y las evaluaciones (N'(N'+1)/2 + N').
    """
    _validar(masks, costos, L, pesos)
    N = len(masks)
    peso = pesos if pesos is not None else [0.0] * N
    cands = candidatos_factibles(costos, L)
    regla1: Dict[str, Any] = {}
    A_g, f_g, c_g, ev = voraz_por_razon(
        masks, costos, L, pesos, candidatos=cands, traza=traza, intercambio=True, registro=regla1
    )
    mejor_j, mejor_clave = -1, None
    for j in cands:  # N' evaluaciones más
        clave = (masks[j].bit_count(), peso[j] / costos[j], -j)
        if mejor_clave is None or clave > mejor_clave:
            mejor_j, mejor_clave = j, clave
    ev += len(cands)
    f_j = masks[mejor_j].bit_count() if mejor_j >= 0 else 0
    usa_individual = mejor_j >= 0 and f_j > f_g  # empate: se queda el voraz (más nodos participan)
    A = [mejor_j] if usa_individual else A_g
    info = {
        "voraz_razon": {"A": A_g, "f": f_g, "costo": c_g},
        "mejor_individual": {"nodo": mejor_j, "f": f_j, "costo": costos[mejor_j] if mejor_j >= 0 else 0.0},
        "eleccion": "mejor individual" if usa_individual else "voraz por razón",
        "candidatos": len(cands),
        "evaluaciones": ev,
        "regla1": regla1,
    }
    return A, (f_j if usa_individual else f_g), info


def seleccion_costos_enumeracion(
    masks: Sequence[int],
    costos: Sequence[float],
    L: float,
    pesos: Optional[Sequence[float]] = None,
    tam: int = 3,
) -> Tuple[List[int], int, Dict[str, Any]]:
    """Enumeración parcial + voraz por razón (Algoritmo 2 de Khuller, Moss y Naor; Sviridenko, 2004).

    1. Evalúa todos los grupos factibles de 1 a ``tam`` - 1 nodos.
    2. Cada grupo factible de ``tam`` nodos (una *semilla*) se completa con ``voraz_por_razon``.
    3. Devuelve el mejor de todos.

    Con ``tam`` = 3 la garantía es f(A) >= (1 - 1/e) f(A*). Si todos los grupos de 3 caben, hace
    N' + C(N',2) + C(N',3) (1 + (N'-3)(N'-2)/2) evaluaciones: O(N'^5).

    Returns:
        ``(A, f(A), info)`` con ``semillas`` (grupos de tamaño ``tam`` que cupieron), la semilla
        ganadora y las evaluaciones.
    """
    _validar(masks, costos, L, pesos)
    if tam < 1:
        raise ValueError("tam debe ser >= 1")
    N = len(masks)
    peso = pesos if pesos is not None else [0.0] * N
    cands = candidatos_factibles(costos, L)
    mejor_A: List[int] = []
    mejor_clave = _clave(0, [], peso)
    origen = "vacío"
    evaluaciones = 0
    for r in range(1, tam):  # grupos pequeños, evaluados directamente
        for G in combinations(cands, r):
            if sum(costos[j] for j in G) <= L + EPS:
                cub = 0
                for j in G:
                    cub |= masks[j]
                evaluaciones += 1
                clave = _clave(cub.bit_count(), G, peso)
                if clave > mejor_clave:
                    mejor_A, mejor_clave, origen = list(G), clave, f"grupo de {r}"
    semillas = 0
    semilla_ganadora: List[int] = []
    for G in combinations(cands, tam):
        if sum(costos[j] for j in G) > L + EPS:
            continue
        semillas += 1
        evaluaciones += 1  # f de la semilla
        A, fA, _, ev = voraz_por_razon(masks, costos, L, pesos, inicial=G, candidatos=cands)
        evaluaciones += ev
        clave = _clave(fA, A, peso)
        if clave > mejor_clave:
            mejor_A, mejor_clave, origen, semilla_ganadora = A, clave, "semilla completada", list(G)
    info = {
        "semillas": semillas,
        "semilla_ganadora": semilla_ganadora,
        "origen": origen,
        "candidatos": len(cands),
        "evaluaciones": evaluaciones,
        "tam": tam,
    }
    return mejor_A, mejor_clave[0], info


def evaluaciones_enumeracion(n: int, tam: int = 3) -> int:
    """Evaluaciones de ``seleccion_costos_enumeracion`` cuando todo grupo de hasta ``tam`` nodos cabe
    (peor caso). Para tam = 3: n + C(n,2) + C(n,3) * (1 + (n-3)(n-2)/2)."""
    pequenos = sum(math.comb(n, r) for r in range(1, tam))
    resto = n - tam
    return pequenos + math.comb(n, tam) * (1 + resto * (resto + 1) // 2)


def cota_grupos_factibles(costos: Sequence[float], L: float) -> int:
    """Cota superior del número de grupos factibles (hojas del exacto) sin enumerarlos.

    Si caben a lo sumo r nodos (los r más baratos suman <= L), hay como mucho sum_{i<=r} C(N, i).
    """
    orden = sorted(costos)
    r, acumulado = 0, 0.0
    for c in orden:
        if acumulado + c > L + EPS:
            break
        acumulado += c
        r += 1
    return sum(math.comb(len(costos), i) for i in range(r + 1))


def seleccion_costos_exacta(
    masks: Sequence[int],
    costos: Sequence[float],
    L: float,
    pesos: Optional[Sequence[float]] = None,
) -> Tuple[List[int], int, int]:
    """Óptimo exacto con el árbol incluir / no incluir y poda por costo.

    ``explorar(i)``: si i = N, hoja (un grupo factible: se evalúa f). Si no, (a) incluir i, solo si
    cabe; (b) no incluir i. La rama (a) se poda cuando i no cabe, así que hay una hoja por grupo
    factible. Sin poda (L >= suma de los costos): T(n) = 2T(n-1) + c, Theta(2^N). Si nada cabe:
    T(n) = T(n-1) + c, Theta(N).

    Returns:
        ``(A*, f(A*), hojas)``; ``hojas`` = número de grupos factibles (incluido el vacío).
    """
    _validar(masks, costos, L, pesos)
    N = len(masks)
    peso = pesos if pesos is not None else [0.0] * N
    hojas = 0
    A: List[int] = []
    mejor: Dict[str, Any] = {"clave": _clave(0, [], peso), "A": []}

    def explorar(i: int, gastado: float, cub: int) -> None:
        nonlocal hojas
        if i == N:  # hoja: un grupo factible
            hojas += 1
            clave = _clave(cub.bit_count(), A, peso)
            if clave > mejor["clave"]:
                mejor["clave"], mejor["A"] = clave, list(A)
            return
        if gastado + costos[i] <= L + EPS:  # (a) incluir i, si cabe
            A.append(i)
            explorar(i + 1, gastado + costos[i], cub | masks[i])
            A.pop()
        explorar(i + 1, gastado, cub)  # (b) no incluir i

    explorar(0, 0.0, 0)
    return mejor["A"], mejor["clave"][0], hojas
