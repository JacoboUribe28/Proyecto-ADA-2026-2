"""VARIANTE 2 — T rondas con fallas de probabilidad q: gasto uniforme frente a gasto concentrado al inicio.

Modelo (Informe, Sección 7):

* Hay un presupuesto total B para las T rondas y cada nodo tiene un presupuesto total de ruido eps_i
  para todo el proyecto (lo que gasta en una ronda ya no lo tiene en las siguientes).
* Fallas: en cada ronda t, cada nodo está caído con probabilidad q, independiente de las otras rondas,
  de los otros nodos y de las decisiones. Se sortea un número por nodo y ronda, en orden fijo y con
  semilla fija (o se da un calendario explícito de caídos), así que las dos políticas ven las mismas
  fallas.
* Política de gasto: un plan b_1, ..., b_T con suma B.
    - uniforme:    b_t = floor(B / T)                          para t < T
    - concentrado: b_t = floor(B (T - t + 1) / S), S = T(T+1)/2 para t < T
  En las dos, b_T = B - (b_1 + ... + b_{T-1}): la última ronda recibe el sobrante del redondeo.
* Arrastre: en la ronda t se dispone de a_t = b_t + c_{t-1} (c_0 = 0); lo que no se gasta,
  c_t = a_t - s_t, pasa a la ronda siguiente. Lo que queda al final (c_T) ya no se gasta.
* Cada ronda resuelve la solución base sobre los elegibles E_t = {i vivo con R_i(t) >= 1}:
  selección voraz de k_t = min(k, |E_t|) nodos (Parte 2) y reparto voraz de a_t unidades con tope
  R_i(t) (Parte 1). Después, R_i(t+1) = R_i(t) - x_{i,t}.

Costo (deducción en el informe): por ronda, O(N) para sortear las fallas y armar E_t,
Theta(|E_t| k_t tau) para la selección y O(k_t + s_t log k_t) para el reparto, con s_t <= a_t <= B.
Sumando las T rondas: O(T (N k tau + N) + T k + B log k), que está en O(T (N k tau + N + B log N)).
"""

from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set

from .reparto import repartir_voraz
from .seleccion import seleccion_voraz
from .utilidad import Utilidad

POLITICAS = ("uniforme", "concentrado")
Ronda = Dict[str, Any]


def caidos_por_ronda(
    N: int,
    T: int,
    q: float,
    semilla: int,
    calendario: Optional[Mapping[int, Set[int]]] = None,
) -> List[Set[int]]:
    """Nodos caídos en cada ronda: lista de T conjuntos de índices.

    Sin ``calendario``, en cada ronda t = 1..T se sortea un número u en [0, 1) por nodo, en orden
    de índice, con ``random.Random(semilla)``; el nodo i está caído en la ronda t si u < q. Se sortea
    para todos los nodos en todas las rondas (N T números), así que las fallas no dependen de las
    decisiones y son las mismas para las dos políticas. Con ``calendario`` ({ronda: índices caídos})
    se usan esas. O(N T).
    """
    if not (0 <= q <= 1):
        raise ValueError("la probabilidad de falla q debe estar en [0, 1].")
    if T < 1:
        raise ValueError("el número de rondas T debe ser >= 1.")
    if calendario is not None:
        return [set(calendario.get(t, set())) for t in range(1, T + 1)]
    rnd = random.Random(semilla)
    caidos: List[Set[int]] = []
    for _ in range(T):
        sorteo = [rnd.random() for _ in range(N)]  # un número por nodo, en orden fijo
        caidos.append({i for i in range(N) if sorteo[i] < q})
    return caidos


def plan_gasto(B: int, T: int, politica: str) -> List[int]:
    """Plan b_1, ..., b_T de la política (enteros >= 0 que suman B). O(T).

    uniforme: b_t = floor(B/T); concentrado: b_t = floor(B (T - t + 1) / S) con S = T(T+1)/2.
    En las dos, la última ronda recibe B menos lo planeado para las anteriores.
    """
    if B < 0 or T < 1:
        raise ValueError("se requiere B >= 0 y T >= 1.")
    if politica == "uniforme":
        plan = [B // T for _ in range(1, T)]
    elif politica == "concentrado":
        S = T * (T + 1) // 2
        plan = [B * (T - t + 1) // S for t in range(1, T)]
    else:
        raise ValueError(f"política desconocida '{politica}'; opciones: {', '.join(POLITICAS)}")
    plan.append(B - sum(plan))
    return plan


def ejecutar_politica(
    masks: Sequence[int],
    utils: Sequence[Utilidad],
    pesos: Optional[Sequence[float]],
    k: int,
    B: int,
    presupuesto_total: Sequence[int],
    caidos: Sequence[Set[int]],
    politica: str,
    con_traza: bool = True,
    caps: Optional[Sequence[int]] = None,
) -> Dict[str, Any]:
    """Ejecuta las T rondas con una política de gasto (T = len(caidos)).

    Args:
        presupuesto_total: eps_i, presupuesto total de ruido de cada nodo para el proyecto.
        caidos: nodos caídos en cada ronda (``caidos_por_ronda``).
        caps: tope por ronda opcional del caso (formato extendido); el tope de la ronda es
            min(R_i(t), cap_i).

    Returns:
        ``{"politica", "plan", "rondas", "utilidad_total", "f_total", "gastado_total",
        "sin_gastar_final", "restante"}``. Cada ronda trae caídos, elegibles, k_t, selección, f,
        b_t, arrastre que entra, disponible a_t, reparto, gasto s_t, arrastre que sale, utilidad y,
        si ``con_traza``, las trazas de selección y de reparto (índices globales).
    """
    N = len(masks)
    T = len(caidos)
    if len(presupuesto_total) != N or any(e < 0 for e in presupuesto_total):
        raise ValueError("se espera un presupuesto total entero >= 0 por nodo.")
    plan = plan_gasto(B, T, politica)
    restante = list(presupuesto_total)
    arrastre = 0
    rondas: List[Ronda] = []
    utilidad_total, f_total, gastado_total = 0.0, 0, 0
    for t in range(1, T + 1):
        caidos_t = caidos[t - 1]
        elegibles = [i for i in range(N) if i not in caidos_t and restante[i] >= 1]  # O(N)
        agotados = [i for i in range(N) if i not in caidos_t and restante[i] < 1]  # vivos sin presupuesto
        k_t = min(k, len(elegibles))
        sub_masks = [masks[i] for i in elegibles]
        sub_pesos = None if pesos is None else [pesos[i] for i in elegibles]
        traza_sel: Optional[List[Any]] = [] if con_traza else None
        A_loc, f_val = seleccion_voraz(sub_masks, k_t, traza_sel, sub_pesos)  # Theta(|E_t| k_t) evaluaciones
        A = [elegibles[a] for a in A_loc]
        topes = [restante[i] if caps is None else min(restante[i], caps[i]) for i in A]
        disponible = plan[t - 1] + arrastre
        traza_rep_loc: Optional[List[Any]] = [] if con_traza else None
        xs, util = repartir_voraz([utils[i] for i in A], disponible, topes, traza_rep_loc)  # O(k_t + s_t log k_t)
        gastado = sum(xs)
        for i, xi in zip(A, xs):
            restante[i] -= xi
        sale = disponible - gastado
        utilidad_total += util
        f_total += f_val
        gastado_total += gastado
        r: Ronda = {
            "ronda": t,
            "caidos": sorted(caidos_t),
            "agotados": agotados,
            "elegibles": elegibles,
            "k_t": k_t,
            "seleccion": A,
            "f": f_val,
            "plan": plan[t - 1],
            "arrastre_entra": arrastre,
            "disponible": disponible,
            "reparto": {i: xi for i, xi in zip(A, xs)},
            "gastado": gastado,
            "arrastre_sale": sale,
            "utilidad": util,
            "tope_ronda": {i: tp for i, tp in zip(A, topes)},
        }
        if con_traza:
            assert traza_sel is not None and traza_rep_loc is not None
            r["traza_seleccion"] = [
                dict(p, nodo=elegibles[p["nodo"]], candidatos={elegibles[j]: g for j, g in p["candidatos"].items()})
                for p in traza_sel
            ]
            r["traza_reparto"] = [(u, A[loc], g, xv) for (u, loc, g, xv) in traza_rep_loc]
        rondas.append(r)
        arrastre = sale
    return {
        "politica": politica,
        "plan": plan,
        "rondas": rondas,
        "utilidad_total": utilidad_total,
        "f_total": f_total,
        "gastado_total": gastado_total,
        "sin_gastar_final": arrastre,
        "restante": restante,
    }


def comparar_politicas(
    masks: Sequence[int],
    utils: Sequence[Utilidad],
    pesos: Optional[Sequence[float]],
    k: int,
    B: int,
    presupuesto_total: Sequence[int],
    T: int,
    qs: Sequence[float],
    repeticiones: int,
    semilla: int,
    caps: Optional[Sequence[int]] = None,
) -> List[Dict[str, Any]]:
    """Comparación de las dos políticas con muchas trayectorias de fallas (Monte Carlo).

    Para cada q y cada repetición r = 0..repeticiones-1 se sortean las fallas con la semilla
    ``semilla + r`` y se ejecutan las dos políticas con esas mismas fallas. Con la misma semilla y q
    mayor, los caídos de q menor siguen caídos (u < q1 implica u < q2), así que los q también se
    comparan con las mismas fallas de fondo.

    Returns:
        Una fila por q con, para cada política, la utilidad media, la cobertura media y el
        presupuesto medio sin gastar al final, y cuántas veces gana cada una (y empates).
    """
    N = len(masks)
    filas: List[Dict[str, Any]] = []
    for q in qs:
        suma = {p: {"utilidad": 0.0, "f": 0.0, "sin_gastar": 0.0} for p in POLITICAS}
        gana = {"uniforme": 0, "concentrado": 0, "empate": 0}
        for r in range(repeticiones):
            caidos = caidos_por_ronda(N, T, q, semilla + r)
            res = {
                p: ejecutar_politica(masks, utils, pesos, k, B, presupuesto_total, caidos, p, False, caps)
                for p in POLITICAS
            }
            for p in POLITICAS:
                suma[p]["utilidad"] += res[p]["utilidad_total"]
                suma[p]["f"] += res[p]["f_total"]
                suma[p]["sin_gastar"] += res[p]["sin_gastar_final"]
            du = res["uniforme"]["utilidad_total"] - res["concentrado"]["utilidad_total"]
            tol = 1e-9 * max(1.0, abs(res["uniforme"]["utilidad_total"]))
            gana["empate" if abs(du) <= tol else ("uniforme" if du > 0 else "concentrado")] += 1
        fila: Dict[str, Any] = {"q": q, "repeticiones": repeticiones}
        for p in POLITICAS:
            fila[p] = {
                "utilidad_media": suma[p]["utilidad"] / repeticiones,
                "f_media": suma[p]["f"] / repeticiones,
                "sin_gastar_medio": suma[p]["sin_gastar"] / repeticiones,
            }
        fila["gana_uniforme"], fila["gana_concentrado"], fila["empates"] = (
            gana["uniforme"],
            gana["concentrado"],
            gana["empate"],
        )
        filas.append(fila)
    return filas


def costo_estimado_ejecucion(N: int, k: int, B: int, T: int) -> float:
    """Operaciones aproximadas de una ejecución de una política, T (N k + N) + B log2(k + 1):
    sirve para decidir cuántas repeticiones de Monte Carlo caben en la salida del caso."""
    return T * (N * k + N) + B * math.log2(k + 1)


def presupuesto_total_por_defecto(B_total: int, k: int) -> int:
    """eps_i = ceil(B_total / (2 k)): la mitad de lo que recibiría un nodo que participara en todas
    las rondas con un reparto uniforme del presupuesto total. Supuesto de modelado (el caso de la
    profesora no lo trae)."""
    return math.ceil(B_total / (2 * k)) if k > 0 else 0
