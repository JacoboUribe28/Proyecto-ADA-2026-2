"""Segundo modelo de utilidad conjunta: la mejor utilidad del reparto (usa solo los coeficientes).

Para un grupo A de nodos::

    F(A) = max { sum_{i en A} [u_i(x_i) - u_i(0)] :  sum_i x_i <= B,  0 <= x_i <= c_i }

es decir, la utilidad que logra el voraz exacto de la Parte 1 al repartir B entre los nodos de A.
No necesita categorías: con el caso de la profesora usa solo los coeficientes w_i que trae el archivo.

Propiedades (Informe, Sección 5.3):

* Por el Teorema 4.1, F(A) es la suma de las B mayores ganancias marginales de la unión de las
  listas de ganancias de los nodos de A. De ahí sale que F es normalizada, monótona y submodular,
  así que el voraz de selección sobre F garantiza (1 - 1/e) (Nemhauser, Wolsey y Fisher, 1978).
* Con F, la selección se resuelve EXACTA por programación dinámica en O(N k B^2): es
  pseudo-polinomial, así que ya no es el problema NP-difícil de la Sección 3 (salvo que P = NP, MaxCover
  no se reduce a este modelo con B polinomial). Por eso el modelo principal del proyecto es la
  cobertura, que es justo el caso de la reducción.

Funciones:

* ``utilidad_de_grupo``: F(A) con el voraz de la Parte 1, O(|A| + B log |A|).
* ``seleccion_voraz_reparto``: voraz sobre F. Cada ganancia F(A + j) - F(A) cuesta O(log B):
  búsqueda binaria sobre la lista ordenada de las B ganancias que usa el grupo.
* ``seleccion_exacta_reparto``: óptimo exacto por programación dinámica, O(N k B^2).
* ``seleccion_fuerza_bruta_reparto``: control, evalúa F en los C(N, k) grupos.
* ``resolver_coeficientes`` y ``escribir_coeficientes``: ejecutan el modelo sobre un caso, lo
  comparan con la cobertura y escriben ``resultados/<caso>/modelo_coeficientes/``.
"""

from __future__ import annotations

import csv
import itertools
import json
import math
import os
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import AUTOR, CODIGO, PROYECTO, __version__
from .reparto import repartir_voraz
from .seleccion import f_cobertura, seleccion_voraz
from .utilidad import Utilidad

COTA = 1.0 - 1.0 / math.e
LIM_DP_CONJUNTA = 3_000_000  # máximo de pasos internos N k (B+1)(B+2)/2 para la DP exacta
LIM_FUERZA_BRUTA = 20_000  # máximo de grupos C(N, k) para el control por fuerza bruta
DECIMALES_EMPATE = 9  # ganancias que coinciden hasta 1e-9 se tratan como empate

# Un paso de la traza: paso, nodo, ganancia (Delta F), acumulado (F tras agregarlo),
# unidades (cuántas de las B unidades pasa a usar el nodo), candidatos ({nodo: Delta F}).
PasoConjunta = Dict[str, Any]


def _topes(N: int, B: int, caps: Optional[Sequence[int]]) -> List[int]:
    """Cuántas unidades puede recibir cada nodo: min(B, c_i)."""
    return [B if caps is None else max(0, min(B, int(caps[i]))) for i in range(N)]


def _validar(utilidades: Sequence[Utilidad], k: int, B: int, caps: Optional[Sequence[int]]) -> None:
    N = len(utilidades)
    if k < 0 or k > N:
        raise ValueError(f"k debe cumplir 0 <= k <= N (k={k}, N={N}).")
    if B < 0:
        raise ValueError("El presupuesto B debe ser >= 0.")
    if caps is not None and len(caps) != N:
        raise ValueError(f"se esperaban {N} topes y llegaron {len(caps)}.")


def utilidad_de_grupo(
    utilidades: Sequence[Utilidad],
    A: Sequence[int],
    B: int,
    caps: Optional[Sequence[int]] = None,
) -> float:
    """F(A): utilidad del reparto óptimo de B entre los nodos de A (voraz exacto de la Parte 1)."""
    sub_u = [utilidades[i] for i in A]
    sub_c = None if caps is None else [caps[i] for i in A]
    return repartir_voraz(sub_u, B, sub_c)[1]


def _ganancia(u: Utilidad, tope: int, usadas: Sequence[float], pref: Sequence[float]) -> Tuple[float, int]:
    """F(A + j) - F(A) y cuántas unidades tomaría j.

    ``usadas`` son las B ganancias que usa el grupo, en orden creciente (con ceros si sobran
    unidades), y ``pref[r]`` la suma de las r menores. Agregar j cambia las r menores por las r
    primeras ganancias de j; el término g_j(m-1) - usadas[m-1] no crece con m (las de j bajan, las
    usadas suben), así que conviene el mayor r con término positivo: se halla por búsqueda binaria.
    """
    lo, hi = 0, tope
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if u.marginal(mid - 1) > usadas[mid - 1]:
            lo = mid
        else:
            hi = mid - 1
    r = lo
    return (u.valor(r) - u.valor(0)) - pref[r], r


def seleccion_voraz_reparto(
    utilidades: Sequence[Utilidad],
    k: int,
    B: int,
    caps: Optional[Sequence[int]] = None,
    traza: Optional[List[PasoConjunta]] = None,
    pesos: Optional[Sequence[float]] = None,
) -> Tuple[List[int], float]:
    """Voraz de selección sobre F: en cada paso agrega el nodo que más sube F.

    Returns:
        ``(A, F(A))`` con A en orden de elección. Empates (hasta 1e-9): gana el de mayor peso
        (en el programa, u_i(1) - u_i(0), como en la solución base) y luego el índice menor.

    Complejidad: kN - k(k-1)/2 ganancias de O(log B) cada una, más O(B log B) por paso para
    actualizar la lista de ganancias usadas: O(N k log B + k B log B).
    """
    _validar(utilidades, k, B, caps)
    N = len(utilidades)
    if pesos is not None and len(pesos) != N:
        raise ValueError(f"se esperaban {N} pesos y llegaron {len(pesos)}.")
    peso = pesos if pesos is not None else [0.0] * N
    tope = _topes(N, B, caps)
    usadas = [0.0] * B  # las B ganancias que usa el grupo, en orden creciente
    pref = [0.0] * (B + 1)
    elegido = [False] * N
    A: List[int] = []
    F = 0.0
    for paso in range(1, k + 1):
        mejor, mejor_clave, mejor_g, mejor_r = -1, None, 0.0, 0
        candidatos: Dict[int, float] = {}
        for j in range(N):  # O(N) candidatos por paso
            if elegido[j]:
                continue
            g, r = _ganancia(utilidades[j], tope[j], usadas, pref)
            if traza is not None:
                candidatos[j] = g
            clave = (round(g, DECIMALES_EMPATE), peso[j], -j)
            if mejor_clave is None or clave > mejor_clave:
                mejor, mejor_clave, mejor_g, mejor_r = j, clave, g, r
        elegido[mejor] = True
        A.append(mejor)
        F += mejor_g
        u = utilidades[mejor]
        nuevas = [u.marginal(m) for m in range(mejor_r)]
        usadas = sorted(usadas[mejor_r:] + nuevas)  # O(B log B)
        for i, v in enumerate(usadas):
            pref[i + 1] = pref[i] + v
        if traza is not None:
            traza.append({"paso": paso, "nodo": mejor, "ganancia": mejor_g, "acumulado": F,
                          "unidades": mejor_r, "candidatos": candidatos})
    return A, F


def seleccion_exacta_reparto(
    utilidades: Sequence[Utilidad],
    k: int,
    B: int,
    caps: Optional[Sequence[int]] = None,
) -> Tuple[List[int], List[int], float, int]:
    """Óptimo exacto de la selección con F, por programación dinámica.

    D_i[t][b] = mejor utilidad con los i primeros nodos, t de ellos elegidos y b unidades usadas::

        D_i[t][b] = max( D_{i-1}[t][b],  max_{0 <= x <= min(b, c_i)} D_{i-1}[t-1][b-x] + u_i(x) - u_i(0) )

    Returns:
        ``(A, x, F(A), pasos)``: el grupo óptimo (orden de índice), su reparto (x global), su valor
        y los pasos internos. Sin topes son exactamente (kN - k(k-1)/2)(B+1)(B+2)/2 = Theta(N k B^2):
        las celdas con t <= i son kN - k(k-1)/2 por cada b, y cada una prueba b + 1 valores de x.
    """
    _validar(utilidades, k, B, caps)
    N = len(utilidades)
    tope = _topes(N, B, caps)
    NEG = float("-inf")
    D = [[NEG] * (B + 1) for _ in range(k + 1)]
    D[0][0] = 0.0
    eleccion: List[List[List[int]]] = []  # eleccion[i][t][b] = unidades de i, o -1 si i no entra
    pasos = 0
    for i in range(N):
        u = utilidades[i]
        val = [u.valor(xi) - u.valor(0) for xi in range(tope[i] + 1)]
        nuevo = [fila[:] for fila in D]  # opción "no elegir a i"
        ch = [[-1] * (B + 1) for _ in range(k + 1)]
        for t in range(1, min(k, i + 1) + 1):
            prev = D[t - 1]
            for b in range(B + 1):
                mejor, mx = nuevo[t][b], -1
                for xi in range(min(b, tope[i]) + 1):
                    pasos += 1
                    p = prev[b - xi]
                    if p == NEG:
                        continue
                    v = p + val[xi]
                    if v > mejor:
                        mejor, mx = v, xi
                nuevo[t][b], ch[t][b] = mejor, mx
        D = nuevo
        eleccion.append(ch)
    b_mejor = max(range(B + 1), key=lambda b: D[k][b])
    valor = D[k][b_mejor]
    A: List[int] = []
    x = [0] * N
    t, b = k, b_mejor
    for i in range(N - 1, -1, -1):  # reconstrucción hacia atrás
        unidades = eleccion[i][t][b]
        if unidades >= 0:
            A.append(i)
            x[i] = unidades
            t, b = t - 1, b - unidades
    A.reverse()
    return A, x, valor, pasos


def seleccion_fuerza_bruta_reparto(
    utilidades: Sequence[Utilidad],
    k: int,
    B: int,
    caps: Optional[Sequence[int]] = None,
) -> Tuple[List[int], float, int]:
    """Control: evalúa F en los C(N, k) grupos. Devuelve ``(A*, F(A*), grupos evaluados)``."""
    _validar(utilidades, k, B, caps)
    mejor: Tuple[float, List[int]] = (float("-inf"), [])
    n = 0
    for A in itertools.combinations(range(len(utilidades)), k):
        n += 1
        v = utilidad_de_grupo(utilidades, A, B, caps)
        if v > mejor[0] + 1e-12:
            mejor = (v, list(A))
    return mejor[1], mejor[0], n


# --------------------------------------------------------------------------------- caso completo
def _cronometrar(fn: Any, repeticiones: int) -> Tuple[float, Any]:
    tiempos, salida = [], None
    for _ in range(max(1, repeticiones)):
        t0 = time.perf_counter()
        salida = fn()
        tiempos.append(time.perf_counter() - t0)
    return sorted(tiempos)[len(tiempos) // 2], salida


def resolver_coeficientes(
    caso: Dict[str, Any],
    repeticiones: int = 5,
    verificar_optimo: bool = True,
) -> Tuple[Dict[str, Any], List[PasoConjunta]]:
    """Resuelve el caso con F como utilidad conjunta y lo compara con el modelo de cobertura."""
    N, k, B = caso["N"], caso["k"], caso["B"]
    utils, caps, ids = caso["utils"], caso["caps"], caso["ids"]
    pesos = caso.get("pesos") or [u.marginal(0) for u in utils]
    t_sel, _ = _cronometrar(lambda: seleccion_voraz_reparto(utils, k, B, caps, None, pesos), repeticiones)
    traza: List[PasoConjunta] = []
    A, F = seleccion_voraz_reparto(utils, k, B, caps, traza, pesos)
    sub_c = None if caps is None else [caps[i] for i in A]
    xs, total = repartir_voraz([utils[i] for i in A], B, sub_c)
    reparto = {str(ids[i]): xs[p] for p, i in enumerate(A)}

    A_cob, f_cob = seleccion_voraz(caso["masks"], k, None, caso.get("pesos"))
    U_cob = utilidad_de_grupo(utils, A_cob, B, caps)
    top = sorted(range(N), key=lambda i: (-pesos[i], i))[:k]

    res: Dict[str, Any] = {
        "version_codigo": __version__, "nombre": caso["nombre"], "N": N, "k": k, "B": B,
        "modelo": "F(A) = utilidad del reparto óptimo de B entre los nodos de A (solo usa u_i)",
        "utilidad_individual": caso.get("utilidad_desc", "dada por nodo"),
        "seleccion": [str(ids[i]) for i in A], "F_voraz": F, "reparto": reparto,
        "utilidad_total": total, "evaluaciones_F": k * N - k * (k - 1) // 2,
        "tiempo_seleccion_s": t_sel, "repeticiones": repeticiones,
        "k_mayor_primera_unidad": [str(ids[i]) for i in top],
        "coincide_con_k_mayor_primera_unidad": sorted(A) == sorted(top),
        "comparacion_cobertura": {
            "seleccion_cobertura": [str(ids[i]) for i in A_cob], "f_cobertura": f_cob,
            "utilidad_cobertura": U_cob, "f_cobertura_del_grupo_F": f_cobertura(caso["masks"], A),
            "categorias_universo": len(caso.get("universo", [])) or None,
            "diferencia_utilidad": total - U_cob,
        },
    }
    checks: List[Dict[str, Any]] = [
        {"chequeo": "|A| = k", "ok": len(A) == k and len(set(A)) == k, "detalle": f"|A| = {len(A)}, k = {k}"},
        {"chequeo": "F(A) de la traza = utilidad del reparto recalculada",
         "ok": abs(F - total) <= 1e-9 * max(1.0, abs(total)), "detalle": f"{F:.6f} vs {total:.6f}"},
        {"chequeo": "ganancias del voraz no crecientes (submodularidad)",
         "ok": all(traza[i + 1]["ganancia"] <= traza[i]["ganancia"] + 1e-9 for i in range(len(traza) - 1)),
         "detalle": ", ".join(f"{p['ganancia']:.4f}" for p in traza)},
        {"chequeo": "reparto: suma <= B y topes", "ok": sum(xs) <= B and (
            sub_c is None or all(v <= c for v, c in zip(xs, sub_c))), "detalle": f"suma {sum(xs)} de B = {B}"},
    ]
    pasos_dp = N * k * (B + 1) * (B + 2) // 2
    if verificar_optimo and pasos_dp <= LIM_DP_CONJUNTA:
        t_dp, (A_opt, x_opt, F_opt, pasos) = _cronometrar(lambda: seleccion_exacta_reparto(utils, k, B, caps), 1)
        razon = F / F_opt if F_opt > 0 else 1.0
        res["optimo_dp"] = {"seleccion": [str(ids[i]) for i in A_opt], "F_opt": F_opt,
                            "reparto": {str(ids[i]): x_opt[i] for i in A_opt}, "pasos_internos": pasos,
                            "tiempo_s": t_dp, "razon_voraz_opt": razon, "cota_1_menos_1_sobre_e": COTA}
        checks.append({"chequeo": "garantía: F(voraz) >= (1 - 1/e) F(óptimo DP)", "ok": razon >= COTA - 1e-12,
                       "detalle": f"razón {razon:.6f}"})
        if math.comb(N, k) <= LIM_FUERZA_BRUTA:
            A_fb, F_fb, grupos = seleccion_fuerza_bruta_reparto(utils, k, B, caps)
            res["optimo_dp"]["fuerza_bruta"] = {"seleccion": [str(ids[i]) for i in A_fb], "F_opt": F_fb,
                                                "grupos": grupos}
            checks.append({"chequeo": "DP = fuerza bruta sobre los C(N, k) grupos",
                           "ok": abs(F_fb - F_opt) <= 1e-9 * max(1.0, abs(F_opt)),
                           "detalle": f"{F_opt:.6f} vs {F_fb:.6f} ({grupos} grupos)"})
    res["verificacion"] = checks
    res["restricciones_ok"] = all(c["ok"] for c in checks)
    return res, traza


def _md(res: Dict[str, Any], caso: Dict[str, Any], traza: Sequence[PasoConjunta]) -> str:
    ids = caso["ids"]
    c = res["comparacion_cobertura"]
    L = [f"# Modelo con coeficientes: F(A) = mejor utilidad del reparto — caso «{res['nombre']}»", "",
         f"*{PROYECTO} · {AUTOR} ({CODIGO}) · versión {res['version_codigo']}*", "",
         "La utilidad conjunta de un grupo es la utilidad del reparto óptimo de B entre sus nodos. "
         "Usa solo las utilidades u_i (con el caso de la profesora, solo los coeficientes): no hay categorías. "
         "F es monótona y submodular, así que el voraz garantiza 1 - 1/e; además, con F la selección se "
         "resuelve exacta por programación dinámica en O(N k B²), así que este modelo no es el problema "
         "NP-difícil de la reducción (Informe, Sección 5.3).", "",
         "| Dato | Valor |", "|---|---|",
         f"| Nodos (N), cupo (k), presupuesto (B) | {res['N']}, {res['k']}, {res['B']} |",
         f"| Utilidad individual u_i(x) | {res['utilidad_individual']} |",
         f"| Grupo del voraz sobre F | {', '.join(res['seleccion'])} |",
         f"| F(A) del voraz | {res['F_voraz']:.4f} |"]
    if "optimo_dp" in res:
        o = res["optimo_dp"]
        L.append(f"| Óptimo exacto (DP, {o['pasos_internos']} pasos) | {', '.join(o['seleccion'])}: "
                 f"{o['F_opt']:.4f} (razón {o['razon_voraz_opt']:.4f}; mínimo garantizado {COTA:.4f}) |")
    coincide = "Sí" if res["coincide_con_k_mayor_primera_unidad"] else "No"
    L += [f"| ¿Coincide con los k nodos de mayor u_i(1) - u_i(0)? | "
          f"{coincide} ({', '.join(res['k_mayor_primera_unidad'])}) |",
          f"| ¿Cumple todo? | {'Sí' if res['restricciones_ok'] else 'No'} |", "",
          "## A. Selección voraz sobre F", "",
          "| Paso | Elegido | ΔF | F acumulada | Unidades que toma | Segundo mejor (ΔF) |", "|---|---|---|---|---|---|"]
    for p in traza:
        otros = sorted(((g, j) for j, g in p["candidatos"].items() if j != p["nodo"]), key=lambda t: (-t[0], t[1]))
        seg = f"{ids[otros[0][1]]} ({otros[0][0]:.4f})" if otros else "—"
        L.append(f"| {p['paso']} | {ids[p['nodo']]} | {p['ganancia']:.4f} | {p['acumulado']:.4f} | "
                 f"{p['unidades']} | {seg} |")
    L += ["", "## B. Reparto de B entre los elegidos (voraz exacto de la Parte 1)", "",
          "| Nodo | Unidades |", "|---|---|"] + [f"| {n} | {x} |" for n, x in res["reparto"].items()]
    L += ["", f"Utilidad total: **{res['utilidad_total']:.4f}**.", "",
          "## C. Comparación con el modelo principal (cobertura)", "",
          "| Modelo | Grupo | Categorías cubiertas | Utilidad del reparto |", "|---|---|---|---|",
          f"| Cobertura (solución base) | {', '.join(c['seleccion_cobertura'])} | {c['f_cobertura']} | "
          f"{c['utilidad_cobertura']:.4f} |",
          f"| Coeficientes (F) | {', '.join(res['seleccion'])} | {c['f_cobertura_del_grupo_F']} | "
          f"{res['utilidad_total']:.4f} |",
          "", "## D. Comprobaciones", "", "| # | Comprobación | ¿Cumple? | Detalle |", "|---|---|---|---|"]
    for i, ch in enumerate(res["verificacion"], 1):
        chequeo, detalle = (str(v).replace("|", "\\|") for v in (ch["chequeo"], ch["detalle"]))
        L.append(f"| {i} | {chequeo} | {'Sí' if ch['ok'] else 'No'} | {detalle} |")
    return "\n".join(L) + "\n"


def escribir_coeficientes(carpeta: str, caso: Dict[str, Any], res: Dict[str, Any],
                          traza: Sequence[PasoConjunta]) -> None:
    """Escribe salida.json, traza.md y traza_seleccion.csv del modelo con coeficientes."""
    os.makedirs(carpeta, exist_ok=True)
    ids = caso["ids"]
    with open(os.path.join(carpeta, "salida.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(carpeta, "traza.md"), "w", encoding="utf-8") as fh:
        fh.write(_md(res, caso, traza))
    with open(os.path.join(carpeta, "traza_seleccion.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["paso", "nodo", "ganancia_F", "F_acumulada", "unidades"])
        w.writerows([(p["paso"], ids[p["nodo"]], f"{p['ganancia']:.10f}", f"{p['acumulado']:.10f}", p["unidades"])
                     for p in traza])
