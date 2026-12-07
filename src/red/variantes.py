"""Resolución de las tres variantes de la segunda entrega sobre un caso ya cargado (``io_casos.cargar_caso``).

Cada ``resolver_*`` devuelve ``(resultado, trazas)``: ``resultado`` va a ``salida.json`` (con los nodos
por su id) y ``trazas`` alimenta ``traza.md`` / ``traza.json`` / CSV (con índices globales).

Igual que en la solución base: (1) se mide el tiempo sin trazas (mediana de varias repeticiones),
(2) si el caso es pequeño se calculan los óptimos exactos de referencia, (3) se resuelve una vez con
traza (los algoritmos son deterministas) y (4) se verifican restricciones y garantías. Si el caso trae
``control_esperado``, además se comparan los números obtenidos con los esperados.
"""

from __future__ import annotations

import itertools
import math
import time
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from . import __version__
from .costos import (
    GARANTIA_ENUMERACION,
    GARANTIA_VORAZ_MODIFICADO,
    candidatos_factibles,
    cota_grupos_factibles,
    evaluaciones_enumeracion,
    seleccion_costos_enumeracion,
    seleccion_costos_exacta,
    seleccion_costos_voraz,
)
from .reparto import repartir_dp, repartir_voraz
from .rondas import (
    POLITICAS,
    caidos_por_ronda,
    comparar_politicas,
    costo_estimado_ejecucion,
    ejecutar_politica,
    plan_gasto,
)
from .seleccion import f_cobertura, seleccion_exacta, seleccion_voraz
from .vecinos import (
    ConBonoLineal,
    numero_repartos_hasta,
    repartir_aditivo_voraz,
    repartir_competencia_exacto,
    repartir_competencia_heuristica,
    repartir_competencia_ingenuo,
    repartir_competencia_voraz,
    subgrafo,
    utilidad_aditiva,
    utilidad_competencia,
)
from .verificacion import EPS, Resultado, verificar_reparto, verificar_seleccion

LIM_EXACTO = 500_000  # C(N, k) máximo para el óptimo exacto de la selección por cupo
LIM_DP = 3_000_000  # k * B^2 máximo para la DP de verificación del reparto
LIM_ENUMERACION = 3_000_000  # evaluaciones máximas de la enumeración parcial (solo como referencia)
LIM_EXACTO_COSTOS = 2_000_000  # cota de grupos factibles para el exacto con costos
LIM_EXACTO_VECINOS = 400_000  # repartos enumerados (suma <= B) para el exacto con competencia
LIM_SENSIBILIDAD = 60_000  # repartos por gamma para la tabla de sensibilidad con el exacto
LIM_MONTECARLO = 20_000_000  # operaciones estimadas para la comparación de políticas en rondas
REPETICIONES_MONTECARLO = 200
QS_MONTECARLO = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5)
GAMMAS_SENSIBILIDAD = (0.0, 0.1, 0.25, 0.5, 1.0, 2.0)


def _mediana(v: List[float]) -> float:
    s = sorted(v)
    return s[len(s) // 2]


def _cronometrar(fn: Callable[[], Any], repeticiones: int) -> Tuple[float, Any]:
    """Mediana del tiempo de ``fn`` en ``repeticiones`` ejecuciones y el resultado de la última."""
    tiempos, salida = [], None
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        salida = fn()
        tiempos.append(time.perf_counter() - t0)
    return _mediana(tiempos), salida


def _global(N: int, A: Sequence[int], valores: Sequence[int]) -> List[int]:
    x = [0] * N
    for i, v in zip(A, valores):
        x[i] = v
    return x


def _todo_ok(r: Resultado) -> bool:
    return all(v[0] for v in r.values())


def _iguales(esperado: Any, obtenido: Any) -> bool:
    if isinstance(esperado, bool) or isinstance(obtenido, bool):
        return esperado == obtenido
    if isinstance(esperado, (int, float)) and isinstance(obtenido, (int, float)):
        return abs(esperado - obtenido) <= 1e-6 * max(1.0, abs(esperado))
    if isinstance(esperado, list) and isinstance(obtenido, list):
        return len(esperado) == len(obtenido) and all(_iguales(a, b) for a, b in zip(esperado, obtenido))
    if isinstance(esperado, dict) and isinstance(obtenido, dict):
        return set(map(str, esperado)) == set(map(str, obtenido)) and all(
            _iguales(v, obtenido[str(c)] if str(c) in obtenido else obtenido.get(c)) for c, v in esperado.items()
        )
    return str(esperado) == str(obtenido)


def comparar_control(esperado: Mapping[str, Any], obtenido: Mapping[str, Any], prefijo: str = "") -> Resultado:
    """Compara los números del caso de control con los obtenidos. Recorre ``esperado``; en las hojas
    (números, textos, listas y los repartos {nodo: unidades}, que se comparan completos) exige
    igualdad, con tolerancia relativa 1e-6 en los números."""
    r: Resultado = {}
    for clave, v in esperado.items():
        ruta = f"{prefijo}.{clave}" if prefijo else str(clave)
        o = obtenido.get(clave) if isinstance(obtenido, Mapping) else None
        if o is None:
            r[f"control: {ruta}"] = (False, "el resultado no trae ese dato")
        elif isinstance(v, dict) and clave not in ("reparto", "caidos_por_ronda"):
            r.update(comparar_control(v, o, ruta))
        else:
            r[f"control: {ruta}"] = (_iguales(v, o), f"esperado {v}, obtenido {o}")
    return r


# ===================================================================================== VARIANTE 1
def resolver_costos(
    caso: Dict[str, Any], repeticiones: int = 5, verificar_optimo: bool = True
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Selección con costos de participación y presupuesto L, y después el reparto de B.

    Se entrega el voraz modificado: el mejor entre el voraz por razón y el mejor nodo individual, con
    la garantía (1/2)(1 - 1/e) de Khuller, Moss y Naor (1999). Como referencia (no se entregan) se
    reportan el óptimo exacto y la enumeración parcial cuando el caso es pequeño.
    """
    v = caso["variantes"]["costos"]
    c, L = v["c"], v["L"]
    masks, pesos, utils, B, N, ids = caso["masks"], caso["pesos"], caso["utils"], caso["B"], caso["N"], caso["ids"]
    caps = caso["caps"]
    n_cand = len(candidatos_factibles(c, L))

    t_mod, _ = _cronometrar(lambda: seleccion_costos_voraz(masks, c, L, pesos), repeticiones)
    traza_sel: List[Dict[str, Any]] = []
    A, f_A, info_m = seleccion_costos_voraz(masks, c, L, pesos, traza_sel)  # misma decisión, con traza
    sub_caps = None if caps is None else [caps[i] for i in A]
    t_rep, _ = _cronometrar(lambda: repartir_voraz([utils[i] for i in A], B, sub_caps), repeticiones)
    traza_rep_loc: List[Any] = []
    xs, U = repartir_voraz([utils[i] for i in A], B, sub_caps, traza_rep_loc)
    x = _global(N, A, xs)
    traza_rep = [(p, A[loc], g, xv) for (p, loc, g, xv) in traza_rep_loc]

    exacto: Optional[Dict[str, Any]] = None
    if verificar_optimo and cota_grupos_factibles(c, L) <= LIM_EXACTO_COSTOS:
        t0 = time.perf_counter()
        A_x, f_x, hojas = seleccion_costos_exacta(masks, c, L, pesos)
        exacto = {
            "f_opt": f_x,
            "A_opt": [ids[i] for i in A_x],
            "costo": sum(c[i] for i in A_x),
            "hojas_grupos_factibles": hojas,
            "tiempo_s": time.perf_counter() - t0,
            "razon_voraz_modificado": f_A / f_x if f_x else 1.0,
        }
    enum: Optional[Dict[str, Any]] = None
    if verificar_optimo and evaluaciones_enumeracion(n_cand) <= LIM_ENUMERACION:
        t0 = time.perf_counter()
        A_e, f_e, info_e = seleccion_costos_enumeracion(masks, c, L, pesos)
        enum = {
            "seleccion": [ids[i] for i in A_e],
            "f": f_e,
            "costo": sum(c[i] for i in A_e),
            "semillas_de_3_que_caben": info_e["semillas"],
            "evaluaciones": info_e["evaluaciones"],
            "garantia": GARANTIA_ENUMERACION,
            "tiempo_s": time.perf_counter() - t0,
            "nota": "referencia: mejora la garantía a 1 - 1/e con Theta(N'^5) evaluaciones; no es la entregada",
        }

    vr, mi = info_m["voraz_razon"], info_m["mejor_individual"]
    res: Dict[str, Any] = {
        "version_codigo": __version__,
        "variante": "costos de participación",
        "nombre": caso["nombre"],
        "N": N,
        "B": B,
        "L": L,
        "k_de_referencia": caso["k"],
        "costos": {str(ids[i]): c[i] for i in range(N)},
        "origen_costos": v["origen_costos"],
        "origen_L": v["origen_L"],
        "utilidad_individual": caso["utilidad_desc"],
        "origen_categorias": caso.get("origen_categorias", ""),
        "candidatos_que_caben_solos": n_cand,
        "metodo_entregado": (
            "voraz modificado: el mejor entre el voraz por razón Δ/c y el mejor nodo individual "
            "(garantía (1/2)(1 - 1/e), Khuller, Moss y Naor, 1999)"
        ),
        "garantia": GARANTIA_VORAZ_MODIFICADO,
        "voraz_por_razon": {"seleccion": [ids[i] for i in vr["A"]], "f": vr["f"], "costo": vr["costo"]},
        "mejor_individual": {
            "nodo": ids[mi["nodo"]] if mi["nodo"] >= 0 else None,
            "f": mi["f"],
            "costo": mi["costo"],
        },
        "eleccion": info_m["eleccion"],
        "evaluaciones": info_m["evaluaciones"],
        "regla1": {
            "probados": info_m["regla1"].get("probados", 0),
            "aceptados": [
                {"sale": ids[a["sale"]], "entra": ids[a["entra"]], "f_antes": a["f_antes"], "f_despues": a["f_despues"]}
                for a in info_m["regla1"].get("aceptados", [])
            ],
        },
        "seleccion": [ids[i] for i in A],
        "f": f_A,
        "costo_seleccion": sum(c[i] for i in A),
        "categorias_universo": len(caso["universo"]),
        "reparto": {str(ids[i]): x[i] for i in A},
        "utilidad_total": U,
        "tiempo_seleccion_s": t_mod,
        "tiempo_reparto_s": t_rep,
        "tiempo_total_s": t_mod + t_rep,
        "repeticiones": repeticiones,
        "seleccion_optima": exacto,
        "enumeracion_parcial_referencia": enum,
    }

    # --------------------------------------------------------------------------- verificación
    r: Resultado = {}
    costo_A = sum(c[i] for i in A)
    r["costo de A <= L"] = (costo_A <= L + EPS, f"costo = {costo_A:g}, L = {L:g}")
    r["nodos de A válidos y sin repetir"] = (all(0 <= i < N for i in A) and len(set(A)) == len(A), "")
    r["f(A) reportada = f(A) recalculada"] = (f_cobertura(masks, A) == f_A, f"{f_cobertura(masks, A)} vs {f_A}")
    razones = [t["razon"] for t in traza_sel]
    r["razones del voraz no crecientes"] = (
        all(razones[j + 1] <= razones[j] + EPS for j in range(len(razones) - 1)),
        "consecuencia de la submodularidad",
    )
    r["entregado = mejor entre voraz por razón e individual"] = (
        f_A == max(vr["f"], mi["f"]),
        f"max({vr['f']}, {mi['f']}) = {f_A}",
    )
    r["evaluaciones = N'(N'+1)/2 + N'"] = (
        info_m["evaluaciones"] == n_cand * (n_cand + 1) // 2 + n_cand,
        f"{info_m['evaluaciones']} con N' = {n_cand}",
    )
    if exacto is not None:
        f_opt = exacto["f_opt"]
        cota_m = GARANTIA_VORAZ_MODIFICADO * f_opt
        r["garantía f(entregado) >= (1/2)(1 - 1/e) f*"] = (f_A >= cota_m - EPS, f"{f_A} >= {cota_m:.4f}")
    r.update(verificar_reparto(utils, B, caps, A, x, U, traza_rep))
    if verificar_optimo and len(A) * B * B <= LIM_DP:
        _, tot = repartir_dp([utils[i] for i in A], B, sub_caps)
        tot -= sum(utils[i].valor(0) for i in A)
        res["reparto_optimo_dp"] = {"utilidad_dp": tot, "diferencia": tot - U, "voraz_es_optimo": abs(tot - U) <= 1e-7}
        r["reparto voraz = programación dinámica"] = (abs(tot - U) <= 1e-7, f"{U:.6f} vs {tot:.6f}")
    control = (caso.get("control") or {}).get("costos")
    if control:
        obtenido = {
            "seleccion": res["seleccion"],
            "f": f_A,
            "costo": costo_A,
            "voraz_por_razon": res["voraz_por_razon"],
            "mejor_individual": res["mejor_individual"],
            "eleccion": res["eleccion"],
            "f_optimo": exacto["f_opt"] if exacto else None,
        }
        r.update(comparar_control(control, obtenido))
        res["control_esperado"] = control
    res["verificacion"] = {n: {"cumple": a, "detalle": b} for n, (a, b) in r.items()}
    res["restricciones_ok"] = _todo_ok(r)
    return res, {"seleccion": traza_sel, "reparto": traza_rep, "A": A, "x": x}


# ===================================================================================== VARIANTE 2
def _verificar_politica(
    caso: Dict[str, Any], sal: Dict[str, Any], caidos: Sequence[Any], verificar_optimo: bool, cache: Dict[Any, int]
) -> Tuple[Resultado, List[Dict[str, Any]]]:
    """Chequeos de una política: los de cada ronda (selección y reparto) y los globales (plan,
    arrastre, presupuestos totales). Devuelve también el resumen por ronda para la salida."""
    masks, utils, k, N, ids = caso["masks"], caso["utils"], caso["k"], caso["N"], caso["ids"]
    v = caso["variantes"]["rondas"]
    eps, B_tot, T = v["eps"], v["B_total"], v["T"]
    agregados: Dict[str, List[bool]] = {}
    detalles: Dict[str, str] = {}
    resumen: List[Dict[str, Any]] = []
    gastado_nodo = [0] * N
    arrastre_ok = True
    for rd in sal["rondas"]:
        t, A = rd["ronda"], rd["seleccion"]
        x = _global(N, A, [rd["reparto"][i] for i in A])
        topes = [0] * N
        for i in A:
            topes[i] = rd["tope_ronda"][i]
        f_opt = None
        clave = (tuple(rd["elegibles"]), rd["k_t"])
        if verificar_optimo and math.comb(len(rd["elegibles"]), rd["k_t"]) <= LIM_EXACTO:
            if clave not in cache:
                cache[clave] = seleccion_exacta([masks[i] for i in rd["elegibles"]], rd["k_t"])[1]
            f_opt = cache[clave]
        chk = verificar_seleccion(masks, N, rd["k_t"], A, rd["traza_seleccion"], f_opt, permitidos=rd["elegibles"])
        chk["k_t = min(k, |E_t|)"] = (rd["k_t"] == min(k, len(rd["elegibles"])), f"k_t = {rd['k_t']}")
        chk.update(
            verificar_reparto(
                utils, rd["disponible"], topes, A, x, rd["utilidad"], rd["traza_reparto"],
                tope_nombre="tope de la ronda (presupuesto restante R_i(t))",
            )
        )
        if verificar_optimo and len(A) * rd["disponible"] ** 2 <= LIM_DP:
            _, tot = repartir_dp([utils[i] for i in A], rd["disponible"], [topes[i] for i in A])
            tot -= sum(utils[i].valor(0) for i in A)
            chk["reparto voraz = programación dinámica (con topes)"] = (
                abs(tot - rd["utilidad"]) <= 1e-7, f"{rd['utilidad']:.4f} vs {tot:.4f}")
        caidos_ok = not (set(A) & set(caidos[t - 1]))
        chk["ningún caído participa"] = (caidos_ok, "")
        arrastre_ok = arrastre_ok and rd["disponible"] == rd["plan"] + rd["arrastre_entra"] and (
            rd["arrastre_sale"] == rd["disponible"] - rd["gastado"] >= 0)
        for nombre, (ok, det) in chk.items():
            agregados.setdefault(nombre, []).append(ok)
            if not ok:
                detalles[nombre] = f"falla en la ronda {t}: {det}"
        for i in A:
            gastado_nodo[i] += rd["reparto"][i]
        resumen.append(
            {
                "ronda": t,
                "caidos": [ids[i] for i in rd["caidos"]],
                "vivos_sin_presupuesto": [ids[i] for i in rd["agotados"]],
                "elegibles": len(rd["elegibles"]),
                "k_t": rd["k_t"],
                "seleccion": [ids[i] for i in A],
                "f": rd["f"],
                "f_opt": f_opt,
                "plan_b_t": rd["plan"],
                "arrastre_entra": rd["arrastre_entra"],
                "disponible_a_t": rd["disponible"],
                "reparto": {str(ids[i]): rd["reparto"][i] for i in A},
                "tope_de_la_ronda": {str(ids[i]): rd["tope_ronda"][i] for i in A},
                "gastado_s_t": rd["gastado"],
                "arrastre_sale": rd["arrastre_sale"],
                "utilidad": rd["utilidad"],
                "cumple": _todo_ok(chk),
            }
        )
    r: Resultado = {}
    for nombre, oks in agregados.items():
        r[f"{nombre} (en cada ronda)"] = (all(oks), detalles.get(nombre, f"{sum(oks)} de {len(oks)} rondas"))
    plan_ok = sal["plan"] == plan_gasto(B_tot, T, sal["politica"]) and sum(sal["plan"]) == B_tot
    r["plan de gasto según la política y con suma B"] = (plan_ok, f"plan = {sal['plan']}, B = {B_tot}")
    r["arrastre: a_t = b_t + c_(t-1) y c_t = a_t - s_t >= 0"] = (arrastre_ok, "")
    r["gastado + sin gastar al final = B"] = (
        sal["gastado_total"] + sal["sin_gastar_final"] == B_tot,
        f"{sal['gastado_total']} + {sal['sin_gastar_final']} = {B_tot}",
    )
    excedidos = [ids[i] for i in range(N) if gastado_nodo[i] > eps[i]]
    r["ningún nodo gasta más que su presupuesto total"] = (
        not excedidos, f"excedidos: {excedidos}" if excedidos else "")
    r["presupuesto restante = total - gastado, y >= 0"] = (
        all(sal["restante"][i] == eps[i] - gastado_nodo[i] >= 0 for i in range(N)), "")
    return r, resumen


def resolver_rondas(
    caso: Dict[str, Any], repeticiones: int = 5, verificar_optimo: bool = True
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """T rondas con fallas de probabilidad q: gasto uniforme frente a gasto concentrado al inicio,
    con las mismas fallas, más una comparación de Monte Carlo con muchas trayectorias de fallas."""
    v = caso["variantes"]["rondas"]
    masks, pesos, utils, k, N, ids, caps = (
        caso["masks"], caso["pesos"], caso["utils"], caso["k"], caso["N"], caso["ids"], caso["caps"],
    )
    T, q, B_tot, eps, semilla = v["T"], v["q"], v["B_total"], v["eps"], v["semilla"]
    caidos = caidos_por_ronda(N, T, q, semilla, v["calendario"])

    salidas: Dict[str, Dict[str, Any]] = {}
    tiempos: Dict[str, float] = {}

    def correr(pol: str, con_traza: bool) -> Dict[str, Any]:
        return ejecutar_politica(masks, utils, pesos, k, B_tot, eps, caidos, pol, con_traza, caps)

    for pol in POLITICAS:
        tiempos[pol], _ = _cronometrar(lambda: correr(pol, False), repeticiones)
        salidas[pol] = correr(pol, True)

    cache: Dict[Any, int] = {}
    politicas: Dict[str, Any] = {}
    r: Resultado = {}
    for pol in POLITICAS:
        sal = salidas[pol]
        chk, resumen = _verificar_politica(caso, sal, caidos, verificar_optimo, cache)
        for nombre, val in chk.items():
            r[f"[{pol}] {nombre}"] = val
        politicas[pol] = {
            "plan": sal["plan"],
            "rondas": resumen,
            "totales": {
                "utilidad": sal["utilidad_total"],
                "f_suma": sal["f_total"],
                "f_suma_optima": (
                    sum(e["f_opt"] for e in resumen) if all(e["f_opt"] is not None for e in resumen) else None
                ),
                "gastado": sal["gastado_total"],
                "sin_gastar_al_final": sal["sin_gastar_final"],
                "restante_final": {str(ids[i]): sal["restante"][i] for i in range(N)},
            },
            "tiempo_s": tiempos[pol],
            "restricciones_ok": _todo_ok(chk),
        }
    if v["calendario"] is None:
        recalc = caidos_por_ronda(N, T, q, semilla)
        r["las fallas salen de la semilla (mismas en las dos políticas)"] = (recalc == caidos, f"semilla {semilla}")
    else:
        sigue = all(caidos[t - 1] == set(v["calendario"].get(t, set())) for t in range(1, T + 1))
        r["las fallas siguen el calendario dado"] = (sigue, "")

    U_u, U_c = salidas["uniforme"]["utilidad_total"], salidas["concentrado"]["utilidad_total"]
    dif = U_u - U_c
    gana = "empate" if abs(dif) <= 1e-9 * max(1.0, abs(U_u)) else ("uniforme" if dif > 0 else "concentrado")
    costo = costo_estimado_ejecucion(N, k, B_tot, T)
    qs = sorted(set(QS_MONTECARLO) | {q})
    rep_mc = min(REPETICIONES_MONTECARLO, int(LIM_MONTECARLO / max(1.0, 2 * len(qs) * costo)))
    montecarlo = None
    t_mc = None
    if rep_mc >= 20:
        t0 = time.perf_counter()
        montecarlo = comparar_politicas(masks, utils, pesos, k, B_tot, eps, T, qs, rep_mc, semilla + 1000, caps)
        t_mc = time.perf_counter() - t0
    res: Dict[str, Any] = {
        "version_codigo": __version__,
        "variante": "T rondas con fallas de probabilidad q",
        "nombre": caso["nombre"],
        "N": N,
        "k": k,
        "T": T,
        "q": q,
        "B_total": B_tot,
        "B_por_ronda_del_caso": caso["B"],
        "semilla_fallas": semilla,
        "origen_T_y_q": v["origen_T"],
        "origen_B_total": v["origen_B_total"],
        "origen_presupuesto_total": v["origen_eps"],
        "origen_fallas": v["origen_fallas"],
        "presupuesto_total_por_nodo": {str(ids[i]): eps[i] for i in range(N)},
        "utilidad_individual": caso["utilidad_desc"],
        "origen_categorias": caso.get("origen_categorias", ""),
        "reglas": {
            "uniforme": "b_t = floor(B/T) para t < T",
            "concentrado": "b_t = floor(B (T - t + 1) / S), S = T(T+1)/2, para t < T",
            "ultima_ronda": "b_T = B - (b_1 + ... + b_(T-1))",
            "arrastre": "a_t = b_t + c_(t-1); c_t = a_t - s_t pasa a la ronda siguiente; c_T queda sin gastar",
        },
        "caidos_por_ronda": {str(t): [ids[i] for i in sorted(caidos[t - 1])] for t in range(1, T + 1)},
        "politicas": politicas,
        "comparacion": {
            "mismas_fallas": {
                "utilidad_uniforme": U_u,
                "utilidad_concentrado": U_c,
                "diferencia_uniforme_menos_concentrado": dif,
                "gana": gana,
                "sin_gastar_uniforme": salidas["uniforme"]["sin_gastar_final"],
                "sin_gastar_concentrado": salidas["concentrado"]["sin_gastar_final"],
            },
            "montecarlo": montecarlo,
            "montecarlo_semillas": (
                f"{semilla + 1000} a {semilla + 1000 + rep_mc - 1}" if montecarlo is not None else None
            ),
            "montecarlo_tiempo_s": t_mc,
            "montecarlo_nota": (
                None if montecarlo is not None
                else "omitida por el tamaño del caso; ver Informe/code/analisis_variantes.py"
            ),
        },
        "tiempo_total_s": sum(tiempos.values()),
        "repeticiones": repeticiones,
    }
    control = (caso.get("control") or {}).get("rondas")
    if control:
        obtenido: Dict[str, Any] = {
            pol: {
                "plan": salidas[pol]["plan"],
                "utilidad_total": salidas[pol]["utilidad_total"],
                "gastado_total": salidas[pol]["gastado_total"],
                "sin_gastar_final": salidas[pol]["sin_gastar_final"],
                "f_total": salidas[pol]["f_total"],
                "gastado_por_ronda": [rd["gastado"] for rd in salidas[pol]["rondas"]],
                "arrastre_por_ronda": [rd["arrastre_sale"] for rd in salidas[pol]["rondas"]],
            }
            for pol in POLITICAS
        }
        obtenido["gana"] = gana
        obtenido["caidos_por_ronda"] = res["caidos_por_ronda"]
        r.update(comparar_control(control, obtenido))
        res["control_esperado"] = control
    res["verificacion"] = {n: {"cumple": a, "detalle": b} for n, (a, b) in r.items()}
    res["restricciones_ok"] = _todo_ok(r)
    return res, {"salidas": salidas, "caidos": caidos}


# ===================================================================================== VARIANTE 3
def _repartos_hasta(B: int, n: int, cap: Sequence[int]) -> List[List[int]]:
    """Todos los repartos enteros con suma <= B y x_i <= cap_i (solo para verificar casos chicos)."""
    out: List[List[int]] = []
    for x in itertools.product(*(range(min(B, c) + 1) for c in cap)):
        if sum(x) <= B:
            out.append(list(x))
    return out


def resolver_vecinos(
    caso: Dict[str, Any], repeticiones: int = 5, verificar_optimo: bool = True
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Selección base y reparto en los dos casos del grafo: aditivo (el voraz de la Parte 1 sigue
    siendo óptimo) y competencia (voraz, heurística propuesta y exacto de referencia)."""
    v = caso["variantes"]["vecinos"]
    gamma, ady_g = v["gamma"], v["ady"]
    masks, pesos, utils, k, B, N, ids, caps = (
        caso["masks"], caso["pesos"], caso["utils"], caso["k"], caso["B"], caso["N"], caso["ids"], caso["caps"],
    )
    t_sel, _ = _cronometrar(lambda: seleccion_voraz(masks, k, None, pesos), repeticiones)
    traza_sel: List[Dict[str, Any]] = []
    A, f_A = seleccion_voraz(masks, k, traza_sel, pesos)
    n = len(A)
    u = [utils[i] for i in A]
    ady = subgrafo(ady_g, A)
    sub_caps = None if caps is None else [caps[i] for i in A]
    cap_ef = [B if sub_caps is None else min(B, sub_caps[j]) for j in range(n)]
    aristas = [(A[i], A[j], a) for i in range(n) for j, a in ady[i] if i < j]
    grado = max((len(lista) for lista in ady), default=0)
    nombre = [str(ids[i]) for i in A]

    def rep(xs: Sequence[int]) -> Dict[str, int]:
        return {nombre[j]: int(xs[j]) for j in range(n)}

    # ------------------------------------------------------------------ caso aditivo
    t_ad, _ = _cronometrar(lambda: repartir_aditivo_voraz(u, B, ady, gamma, sub_caps), repeticiones)
    traza_ad: List[Any] = []
    x_ad, U_ad, s = repartir_aditivo_voraz(u, B, ady, gamma, sub_caps, traza_ad)
    U_ad_def = utilidad_aditiva(u, x_ad, ady, gamma)
    x_base, U_base = repartir_voraz(u, B, sub_caps)
    U_ad_base = utilidad_aditiva(u, x_base, ady, gamma)
    dp_ad = None
    if verificar_optimo and n * B * B <= LIM_DP:
        _, tot = repartir_dp([ConBonoLineal(uj, gamma * sj) for uj, sj in zip(u, s)], B, sub_caps)
        dp_ad = tot - sum(uj.valor(0) for uj in u)
    fb_ad = None
    if verificar_optimo and numero_repartos_hasta(B, n) <= 20_000:
        fb_ad = max(utilidad_aditiva(u, x, ady, gamma) for x in _repartos_hasta(B, n, cap_ef))

    # ------------------------------------------------------------------ caso de competencia
    t_co, _ = _cronometrar(lambda: repartir_competencia_voraz(u, B, ady, gamma, sub_caps), repeticiones)
    t_h, _ = _cronometrar(lambda: repartir_competencia_heuristica(u, B, ady, gamma, sub_caps), repeticiones)
    traza_co: List[Dict[str, Any]] = []
    x_co, U_co, info_co = repartir_competencia_voraz(u, B, ady, gamma, sub_caps, traza_co)
    x_ing, U_ing, _ = repartir_competencia_ingenuo(u, B, ady, gamma, sub_caps)
    x_h, U_h, info_h = repartir_competencia_heuristica(u, B, ady, gamma, sub_caps)
    U_co_rec, y_co = utilidad_competencia(u, x_co, ady, gamma)
    U_h_rec, y_h = utilidad_competencia(u, x_h, ady, gamma)
    U_co_base, _ = utilidad_competencia(u, x_base, ady, gamma)
    exacto: Optional[Dict[str, Any]] = None
    if verificar_optimo and numero_repartos_hasta(B, n) <= LIM_EXACTO_VECINOS:
        t0 = time.perf_counter()
        x_e, U_e, hojas = repartir_competencia_exacto(u, B, ady, gamma, sub_caps)
        exacto = {
            "reparto": rep(x_e),
            "utilidad": U_e,
            "presupuesto_efectivo": {nombre[j]: yj for j, yj in enumerate(utilidad_competencia(u, x_e, ady, gamma)[1])},
            "repartos_enumerados": hojas,
            "tiempo_s": time.perf_counter() - t0,
        }
    sensibilidad = []
    if verificar_optimo and numero_repartos_hasta(B, n) <= LIM_SENSIBILIDAD:
        for g in sorted(set(GAMMAS_SENSIBILIDAD) | {gamma}):
            xv, Uv, _ = repartir_competencia_voraz(u, B, ady, g, sub_caps)
            xh, Uh, _ = repartir_competencia_heuristica(u, B, ady, g, sub_caps)
            xe, Ue, _ = repartir_competencia_exacto(u, B, ady, g, sub_caps)
            sensibilidad.append(
                {
                    "gamma": g,
                    "voraz": {"reparto": xv, "utilidad": Uv},
                    "heuristica": {"reparto": xh, "utilidad": Uh},
                    "exacto": {"reparto": xe, "utilidad": Ue},
                    "razon_voraz": (Uv / Ue) if Ue > 0 else 1.0,
                    "razon_heuristica": (Uh / Ue) if Ue > 0 else 1.0,
                }
            )
    f_opt = None
    if verificar_optimo and math.comb(N, k) <= LIM_EXACTO:
        f_opt = seleccion_exacta(masks, k)[1]

    # ------------------------------------------------------------------ verificación
    r: Resultado = verificar_seleccion(masks, N, k, A, traza_sel, f_opt)
    def validos(xs: Sequence[int]) -> bool:
        return all(isinstance(z, int) and 0 <= z <= cap_ef[j] for j, z in enumerate(xs)) and sum(xs) <= B
    r["[aditivo] reparto entero, suma <= B y dentro de los topes"] = (validos(x_ad), f"suma = {sum(x_ad)}")
    r["[aditivo] U del voraz = U con la definición del modelo"] = (
        abs(U_ad - U_ad_def) <= 1e-6 * max(1.0, abs(U_ad)), f"{U_ad:.6f} vs {U_ad_def:.6f}")
    g_ad = [t[2] for t in traza_ad]
    r["[aditivo] ganancias del voraz no crecientes"] = (
        all(g_ad[j + 1] <= g_ad[j] + EPS for j in range(len(g_ad) - 1)), "concavidad de u_i + gamma s_i x")
    if dp_ad is not None:
        r["[aditivo] voraz = programación dinámica (óptimo)"] = (
            abs(dp_ad - U_ad) <= 1e-7, f"{U_ad:.6f} vs {dp_ad:.6f}")
    if fb_ad is not None:
        r["[aditivo] voraz = fuerza bruta con la definición del modelo"] = (
            abs(fb_ad - U_ad) <= 1e-7 * max(1.0, abs(fb_ad)), f"{U_ad:.6f} vs {fb_ad:.6f}")
    r["[aditivo] no pierde frente al reparto base evaluado en el modelo"] = (
        U_ad >= U_ad_base - 1e-9, f"{U_ad:.6f} >= {U_ad_base:.6f}")
    x0, _, _ = repartir_aditivo_voraz(u, B, ady, 0.0, sub_caps)
    r["[aditivo] con gamma = 0 se recupera el reparto base"] = (x0 == x_base, f"{x0} vs {x_base}")
    r["[competencia] reparto entero, suma <= B y dentro de los topes"] = (
        validos(x_co) and validos(x_h), f"voraz {sum(x_co)}, heurística {sum(x_h)}")
    r["[competencia] U recalculada desde cero coincide (voraz y heurística)"] = (
        abs(U_co_rec - U_co) <= 1e-6 * max(1.0, abs(U_co)) and abs(U_h_rec - U_h) <= 1e-6 * max(1.0, abs(U_h)),
        f"{U_co:.6f} y {U_h:.6f}",
    )
    r["[competencia] voraz con montículo = voraz ingenuo"] = (x_ing == x_co, f"{x_co} vs {x_ing}")
    r["[competencia] heurística >= voraz"] = (U_h >= U_co - 1e-9, f"{U_h:.6f} >= {U_co:.6f}")
    pot_max = max(info_h["potenciales"], default=0.0)
    r["[competencia] heurística >= mayor potencial (garantía)"] = (U_h >= pot_max - 1e-9, f"{U_h:.6f} >= {pot_max:.6f}")
    x0c, _, _ = repartir_competencia_voraz(u, B, ady, 0.0, sub_caps)
    r["[competencia] con gamma = 0 se recupera el reparto base"] = (x0c == x_base, f"{x0c} vs {x_base}")
    if exacto is not None:
        r["[competencia] exacto >= heurística >= voraz"] = (
            exacto["utilidad"] >= U_h - 1e-9 and U_h >= U_co - 1e-9, f"{exacto['utilidad']:.6f}")
        n_pos = sum(1 for yj in exacto["presupuesto_efectivo"].values() if yj > 0)
        cota = min(n, B) * pot_max
        r["[competencia] cota de la heurística: OPT <= min(n, B) x mayor potencial"] = (
            exacto["utilidad"] <= cota + 1e-9, f"{exacto['utilidad']:.4f} <= {cota:.4f} ({n_pos} con y > 0)")

    res: Dict[str, Any] = {
        "version_codigo": __version__,
        "variante": "nodos unidos por un grafo",
        "nombre": caso["nombre"],
        "N": N,
        "k": k,
        "B": B,
        "gamma": gamma,
        "origen_gamma": v["origen_gamma"],
        "origen_grafo": v["origen_grafo"],
        "aristas_totales": len(v["aristas"]),
        "utilidad_individual": caso["utilidad_desc"],
        "origen_categorias": caso.get("origen_categorias", ""),
        "seleccion": nombre,
        "f_voraz": f_A,
        "f_opt": f_opt,
        "aristas_entre_elegidos": [[ids[i], ids[j], a] for i, j, a in aristas],
        "grado_maximo": grado,
        "grado_ponderado": {nombre[j]: s[j] for j in range(n)},
        "reparto_base": {"reparto": rep(x_base), "utilidad_sin_grafo": U_base},
        "aditivo": {
            "modelo": "u~_j(x_j) = u_j(x_j) + gamma * suma_{i vecino de j} a_ij x_i; "
                      "U = suma_i [u_i(x_i) - u_i(0) + gamma s_i x_i]",
            "voraz": {"reparto": rep(x_ad), "utilidad": U_ad},
            "optimo": {"utilidad": dp_ad if dp_ad is not None else fb_ad, "metodo": "programación dinámica"
                       if dp_ad is not None else "fuerza bruta"} if (dp_ad is not None or fb_ad is not None) else None,
            "utilidad_fuerza_bruta": fb_ad,
            "reparto_base_en_el_modelo": U_ad_base,
            "tiempo_s": t_ad,
        },
        "competencia": {
            "modelo": "y_j = max(0, x_j - gamma * suma_{i vecino de j} a_ij x_i); U = suma_j [u_j(y_j) - u_j(0)]",
            "voraz": {
                "reparto": rep(x_co),
                "utilidad": U_co,
                "presupuesto_efectivo": {nombre[j]: y_co[j] for j in range(n)},
                "operaciones": info_co,
                "tiempo_s": t_co,
            },
            "heuristica": {
                "reparto": rep(x_h),
                "utilidad": U_h,
                "presupuesto_efectivo": {nombre[j]: y_h[j] for j in range(n)},
                "eleccion": info_h["eleccion"],
                "conjunto_independiente": [nombre[j] for j in info_h["conjunto_independiente"]["I"]],
                "utilidad_conjunto_independiente": info_h["conjunto_independiente"]["U"],
                "potenciales": {nombre[j]: p for j, p in enumerate(info_h["potenciales"])},
                "tiempo_s": t_h,
            },
            "optimo": exacto,
            "reparto_base_en_el_modelo": U_co_base,
            "sensibilidad_gamma": sensibilidad,
        },
        "tiempo_seleccion_s": t_sel,
        "tiempo_total_s": t_sel + t_ad + t_h,
        "repeticiones": repeticiones,
    }
    control = (caso.get("control") or {}).get("vecinos")
    if control:
        obtenido = {
            "aditivo": {
                "voraz": {"reparto": rep(x_ad), "utilidad": U_ad},
                "optimo": {"utilidad": dp_ad if dp_ad is not None else fb_ad},
            },
            "competencia": {
                "voraz": {"reparto": rep(x_co), "utilidad": U_co},
                "heuristica": {"reparto": rep(x_h), "utilidad": U_h},
                "optimo": {"reparto": exacto["reparto"], "utilidad": exacto["utilidad"]} if exacto else {},
            },
        }
        r.update(comparar_control(control, obtenido))
        res["control_esperado"] = control
    res["verificacion"] = {nm: {"cumple": a, "detalle": b} for nm, (a, b) in r.items()}
    res["restricciones_ok"] = _todo_ok(r)
    trazas = {
        "seleccion": traza_sel, "A": A, "aditivo": traza_ad, "competencia": traza_co,
        "x_ad": x_ad, "x_co": x_co, "x_h": x_h, "y_co": y_co, "y_h": y_h, "aristas": aristas, "s": s,
    }
    return res, trazas
