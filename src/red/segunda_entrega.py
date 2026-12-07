"""Lectura y solución de los datos de prueba de la segunda entrega (formato de la profesora, grupo 2).

Cada archivo trae una variante sobre 10 nodos:

- ``variante_1``: costos de participación. Cada nodo tiene ``costo_participacion`` y ``cubre``; el
  presupuesto es ``parametros.presupuesto_participacion_W``. No hay presupuesto de ruido.
- ``variante_2``: rondas con fallas fijadas (``fallas.por_ronda``, no se sortean). Cada nodo trae su
  tabla ``utilidad`` (la posición x es u(x)), su ``presupuesto_total_nodo`` y ``cubre``; el
  presupuesto de ruido ``presupuesto_ruido_B`` es el total de las rondas.
- ``variante_3``: grafo. Dos entradas sobre los mismos nodos: ``aditivo`` (con la tabla ``h``) y
  ``competencia``. Las aristas no son dirigidas y pesan 1.

f(A) es la cantidad de elementos distintos en la unión de ``cubre``. Los algoritmos son los mismos
del resto del proyecto (``costos``, ``rondas``, ``vecinos``); aquí solo se traduce la entrada, se
calculan los exactos de referencia y se arma la traza.
"""

from __future__ import annotations

from typing import Any, Dict, List, Mapping, Sequence, Tuple

from .costos import (
    candidatos_factibles,
    cota_grupos_factibles,
    evaluaciones_enumeracion,
    seleccion_costos_enumeracion,
    seleccion_costos_exacta,
    seleccion_costos_voraz,
    voraz_ignorando_costos,
)
from .reparto import repartir_dp, repartir_voraz
from .rondas import POLITICAS, ejecutar_politica, plan_gasto
from .utilidad import Tabla, Utilidad
from .vecinos import (
    ConBono,
    ConBonoLineal,
    conjunto_independiente_voraz,
    construir_adyacencia,
    numero_repartos_hasta,
    repartir_aditivo_voraz,
    repartir_competencia_exacto,
    repartir_competencia_heuristica,
    repartir_competencia_voraz,
    utilidad_aditiva,
    utilidad_competencia,
)

TOL = 1e-9
# Límites de las referencias exactas (las mismas cotas de red/variantes.py). Con 50 nodos el exacto
# de costos o la enumeración de repartos de la competencia tardarían horas; por encima del límite la
# referencia se omite y se dice en la salida. Los algoritmos entregados se ejecutan siempre.
LIM_EXACTO_COSTOS = 2_000_000  # cota de grupos factibles
LIM_ENUMERACION = 3_000_000  # evaluaciones de la enumeración parcial
LIM_EXACTO_VECINOS = 400_000  # repartos con suma <= B


# ===================================================================================== lectura
def es_formato_segunda_entrega(d: Any) -> bool:
    """True si el JSON tiene la forma de los datos de prueba de la segunda entrega."""
    if not isinstance(d, Mapping):
        return False
    if "aditivo" in d or "competencia" in d:
        return True
    par = d.get("parametros")
    return isinstance(par, Mapping) and "variante" in par and "nodos" in d


def tabla_desde_valores(valores: Sequence[float], ctx: str) -> Tabla:
    """Utilidad desde la tabla de valores u(0), u(1), ... (la posición x es u(x)).

    Se guarda como ganancias u(x+1) - u(x); ``Tabla`` exige que sean >= 0 y no crecientes, es decir,
    que u sea creciente y cóncava, que es la hipótesis de la Parte 1.
    """
    if len(valores) < 1:
        raise ValueError(f"{ctx}: la tabla de utilidad está vacía.")
    g = [float(valores[x + 1]) - float(valores[x]) for x in range(len(valores) - 1)]
    try:
        return Tabla(g)
    except ValueError as e:
        raise ValueError(f"{ctx}: {e}") from None


def _cobertura(nodos: Sequence[Mapping[str, Any]]) -> Tuple[List[int], List[str]]:
    """Bitmask de ``cubre`` por nodo; los elementos se numeran en orden de aparición."""
    elementos: List[str] = []
    pos: Dict[str, int] = {}
    masks = []
    for nd in nodos:
        m = 0
        for e in nd.get("cubre", []):
            e = str(e)
            if e not in pos:
                pos[e] = len(elementos)
                elementos.append(e)
            m |= 1 << pos[e]
        masks.append(m)
    return masks, elementos


def _nombres(A: Sequence[int], ids: Sequence[str]) -> List[str]:
    return [ids[i] for i in A]


def _reparto(x: Sequence[int], ids: Sequence[str]) -> Dict[str, int]:
    return {ids[i]: int(v) for i, v in enumerate(x) if v}


def _aristas(lista: Sequence[Mapping[str, Any]], pos: Mapping[str, int], ctx: str) -> List[Tuple[int, int, float]]:
    vistas = set()
    out = []
    for e in lista:
        u, v = str(e["u"]), str(e["v"])
        if u not in pos or v not in pos:
            raise ValueError(f"{ctx}: la arista {u}-{v} nombra un nodo que no existe.")
        if u == v:
            raise ValueError(f"{ctx}: la arista {u}-{v} es un lazo.")
        par = (min(pos[u], pos[v]), max(pos[u], pos[v]))
        if par in vistas:
            continue
        vistas.add(par)
        out.append((pos[u], pos[v], float(e.get("peso", 1.0))))
    return out


# ===================================================================================== variante 1
def resolver_costos(d: Mapping[str, Any]) -> Dict[str, Any]:
    """Costos de participación: voraz modificado (el que se entrega) más referencias exactas."""
    nodos = d["nodos"]
    ids = [str(n["id"]) for n in nodos]
    masks, elementos = _cobertura(nodos)
    costos = [float(n["costo_participacion"]) for n in nodos]
    W = float(d["parametros"]["presupuesto_participacion_W"])
    traza: List[Dict[str, Any]] = []
    A, f, info = seleccion_costos_voraz(masks, costos, W, traza=traza)
    A_ic, f_ic = voraz_ignorando_costos(masks, costos, W)
    mi = info["mejor_individual"]
    referencias: Dict[str, Any] = {"voraz_ignorando_costos": {"A": _nombres(A_ic, ids), "f": f_ic}}
    if cota_grupos_factibles(costos, W) <= LIM_EXACTO_COSTOS:
        A_ex, f_ex, hojas = seleccion_costos_exacta(masks, costos, W)
        referencias["exacto"] = {"A": _nombres(A_ex, ids), "f": f_ex, "costo": sum(costos[i] for i in A_ex),
                                 "hojas": hojas}
    if evaluaciones_enumeracion(len(candidatos_factibles(costos, W))) <= LIM_ENUMERACION:
        A_en, f_en, ev_en = seleccion_costos_enumeracion(masks, costos, W)
        referencias["enumeracion_parcial"] = {"A": _nombres(A_en, ids), "f": f_en, "evaluaciones": ev_en}
    return {
        "variante": "costos_participacion",
        "W": W,
        "elementos": len(elementos),
        "candidatos": len(candidatos_factibles(costos, W)),
        "entregado": {"A": _nombres(A, ids), "f": f, "costo": sum(costos[i] for i in A)},
        "voraz_por_razon": {
            "A": _nombres(info["voraz_razon"]["A"], ids),
            "f": info["voraz_razon"]["f"],
            "costo": info["voraz_razon"]["costo"],
        },
        "mejor_individual": {"nodo": ids[mi["nodo"]] if mi["nodo"] >= 0 else None, "f": mi["f"], "costo": mi["costo"]},
        "eleccion": info["eleccion"],
        "evaluaciones": info["evaluaciones"],
        "regla1": {
            "probados": info["regla1"].get("probados", 0),
            "aceptados": [
                {"sale": ids[a["sale"]], "entra": ids[a["entra"]], "f_antes": a["f_antes"], "f_despues": a["f_despues"]}
                for a in info["regla1"].get("aceptados", [])
            ],
        },
        "referencias": referencias,
        "razon_contra_optimo": (f / referencias["exacto"]["f"] if referencias["exacto"]["f"] else 1.0)
        if "exacto" in referencias else None,
        "traza": [
            {
                "iteracion": p["iteracion"],
                "nodo": ids[p["nodo"]],
                "ganancia": p["ganancia"],
                "costo": p["costo"],
                "razon": p["razon"],
                "decision": p["decision"] + (f" (sale {ids[p['sale']]})" if "sale" in p else ""),
                "costo_acumulado": p["costo_acumulado"],
                "f_acumulada": p["f_acumulada"],
                "candidatos": {ids[j]: {"ganancia": g, "razon": r} for j, (g, r) in p["candidatos"].items()},
            }
            for p in traza
        ],
    }


# ===================================================================================== variante 2
def resolver_rondas(d: Mapping[str, Any]) -> Dict[str, Any]:
    """Rondas con fallas fijadas: las dos políticas sobre las mismas fallas, con su traza."""
    par = d["parametros"]
    nodos = d["nodos"]
    ids = [str(n["id"]) for n in nodos]
    pos = {v: i for i, v in enumerate(ids)}
    masks, elementos = _cobertura(nodos)
    utils = [tabla_desde_valores(n["utilidad"], f"nodo {n['id']}") for n in nodos]
    eps = [int(n["presupuesto_total_nodo"]) for n in nodos]
    k = int(par["cupo_participantes_por_ronda_k"])
    B = int(par["presupuesto_ruido_B"])
    por_ronda = d["fallas"]["por_ronda"]
    T = int(par.get("numero_rondas", len(por_ronda)))
    if len(por_ronda) != T:
        raise ValueError(f"fallas.por_ronda tiene {len(por_ronda)} rondas y numero_rondas dice {T}.")
    caidos = [{pos[str(v)] for v in lista} for lista in por_ronda]
    pesos = [u.marginal(0) for u in utils]  # desempate de la selección: ganancia de la primera unidad
    salida: Dict[str, Any] = {
        "variante": "rondas_con_fallas",
        "T": T,
        "k": k,
        "B_total": B,
        "elementos": len(elementos),
        "caidos_por_ronda": [sorted(_nombres(sorted(c), ids)) for c in caidos],
        "politicas": {},
    }
    for pol in POLITICAS:
        r = ejecutar_politica(masks, utils, pesos, k, B, eps, caidos, pol, con_traza=True)
        rondas = []
        for ro in r["rondas"]:
            A = ro["seleccion"]
            # Comprobación: el reparto de la ronda es el óptimo con sus topes (DP de la Parte 1).
            _, u_dp = repartir_dp([utils[i] for i in A], ro["disponible"], [ro["tope_ronda"][i] for i in A])
            rondas.append(
                {
                    "ronda": ro["ronda"],
                    "caidos": _nombres(ro["caidos"], ids),
                    "sin_presupuesto": _nombres(ro["agotados"], ids),
                    "elegibles": _nombres(ro["elegibles"], ids),
                    "k_t": ro["k_t"],
                    "seleccion": _nombres(A, ids),
                    "f": ro["f"],
                    "traza_seleccion": [
                        {"paso": p["paso"], "nodo": ids[p["nodo"]], "ganancia": p["ganancia"],
                         "candidatos": {ids[j]: g for j, g in p["candidatos"].items()}}
                        for p in ro["traza_seleccion"]
                    ],
                    "tope": {ids[i]: t for i, t in ro["tope_ronda"].items()},
                    "plan": ro["plan"],
                    "arrastre_entra": ro["arrastre_entra"],
                    "disponible": ro["disponible"],
                    "reparto": {ids[i]: x for i, x in ro["reparto"].items() if x},
                    "traza_reparto": [{"unidad": u, "nodo": ids[i], "ganancia": g, "x": xv}
                                      for (u, i, g, xv) in ro["traza_reparto"]],
                    "gastado": ro["gastado"],
                    "arrastre_sale": ro["arrastre_sale"],
                    "utilidad": ro["utilidad"],
                    "utilidad_dp": u_dp,
                }
            )
        salida["politicas"][pol] = {
            "plan": plan_gasto(B, T, pol),
            "rondas": rondas,
            "utilidad_total": r["utilidad_total"],
            "f_total": r["f_total"],
            "gastado_total": r["gastado_total"],
            "sin_gastar_final": r["sin_gastar_final"],
            "restante": {ids[i]: v for i, v in enumerate(r["restante"])},
        }
    U = {p: salida["politicas"][p]["utilidad_total"] for p in POLITICAS}
    salida["gana"] = "empate" if abs(U["uniforme"] - U["concentrado"]) <= TOL else max(U, key=lambda p: U[p])
    return salida


# ===================================================================================== variante 3
def _datos_grafo(sub: Mapping[str, Any], ctx: str) -> Tuple[List[str], List[Utilidad], List[int], Any, float, int]:
    par = sub["parametros"]
    nodos = sub["nodos"]
    ids = [str(n["id"]) for n in nodos]
    pos = {v: i for i, v in enumerate(ids)}
    utils: List[Utilidad] = [tabla_desde_valores(n["utilidad"], f"{ctx}, nodo {n['id']}") for n in nodos]
    caps = [int(n.get("presupuesto_total_nodo", len(n["utilidad"]) - 1)) for n in nodos]
    ady = construir_adyacencia(len(ids), _aristas(sub["grafo"], pos, ctx))
    return ids, utils, caps, ady, float(par.get("gamma", 1.0)), int(par["presupuesto_ruido_B"])


def resolver_aditivo(sub: Mapping[str, Any]) -> Dict[str, Any]:
    """Caso aditivo: v_i(x) = u_i(x) - u_i(0) + gamma s_i (h(x) - h(0)); voraz de la Parte 1 y DP."""
    ids, utils, caps, ady, gamma, B = _datos_grafo(sub, "aditivo")
    h = tabla_desde_valores(sub["h"], "aditivo, h") if "h" in sub else None
    traza: List[Tuple[int, int, float, int]] = []
    x, U, s = repartir_aditivo_voraz(utils, B, ady, gamma, caps, traza, h=h)
    vs: List[Utilidad] = [
        ConBono(u, gamma * si, h) if h is not None else ConBonoLineal(u, gamma * si) for u, si in zip(utils, s)
    ]
    x_dp, U_dp = repartir_dp(vs, B, caps)
    x_b, _ = repartir_voraz(utils, B, caps)  # reparto que ignora el grafo
    return {
        "caso": "aditivo",
        "gamma": gamma,
        "B": B,
        "h": list(sub.get("h", [])),
        "grado": {ids[i]: si for i, si in enumerate(s)},
        "ganancias_v": {ids[i]: [vs[i].marginal(t) for t in range(caps[i])] for i in range(len(ids))},
        "voraz": {"reparto": _reparto(x, ids), "utilidad": U,
                  "utilidad_por_definicion": utilidad_aditiva(utils, x, ady, gamma, h)},
        "optimo_dp": {"reparto": _reparto(x_dp, ids), "utilidad": U_dp},
        "reparto_ignorando_grafo": {"reparto": _reparto(x_b, ids),
                                    "utilidad": utilidad_aditiva(utils, x_b, ady, gamma, h)},
        "traza": [{"unidad": u, "nodo": ids[i], "ganancia": g, "x": xv} for (u, i, g, xv) in traza],
    }


def resolver_competencia(sub: Mapping[str, Any]) -> Dict[str, Any]:
    """Caso de competencia: voraz, heurística (mejor de tres) y exacto por enumeración."""
    ids, utils, caps, ady, gamma, B = _datos_grafo(sub, "competencia")
    traza: List[Dict[str, Any]] = []
    x_v, U_v, info_v = repartir_competencia_voraz(utils, B, ady, gamma, caps, traza)
    x_h, U_h, info_h = repartir_competencia_heuristica(utils, B, ady, gamma, caps)
    n_repartos = numero_repartos_hasta(B, len(ids))
    optimo: Dict[str, Any] = {"repartos_posibles": n_repartos}
    if n_repartos <= LIM_EXACTO_VECINOS:
        x_e, U_e, hojas = repartir_competencia_exacto(utils, B, ady, gamma, caps)
        optimo.update({"reparto": _reparto(x_e, ids), "utilidad": U_e, "repartos_revisados": hojas})
    indep, pot = conjunto_independiente_voraz(utils, B, ady, caps)
    _, y = utilidad_competencia(utils, x_h, ady, gamma)
    return {
        "caso": "competencia",
        "gamma": gamma,
        "B": B,
        "voraz": {"reparto": _reparto(x_v, ids), "utilidad": U_v, **info_v},
        "heuristica": {
            "reparto": _reparto(x_h, ids),
            "utilidad": U_h,
            "eleccion": info_h["eleccion"],
            "candidatos": {
                "voraz": U_v,
                "reparto base": info_h["reparto_base"]["U"],
                "conjunto independiente": info_h["conjunto_independiente"]["U"],
            },
            "reparto_base": _reparto(info_h["reparto_base"]["x"], ids),
            "conjunto_independiente": _nombres(indep, ids),
            "reparto_independiente": _reparto(info_h["conjunto_independiente"]["x"], ids),
            "potenciales": {ids[i]: p for i, p in enumerate(pot)},
            "presupuesto_efectivo": {ids[i]: yi for i, yi in enumerate(y) if yi},
        },
        "optimo": optimo,
        "traza_voraz": [
            {"unidad": p["unidad"], "nodo": ids[p["nodo"]], "ganancia": p["ganancia"],
             "propia": p["propia"], "vecinos": p["vecinos"]}
            for p in traza
        ],
    }


def resolver(d: Mapping[str, Any]) -> Dict[str, Any]:
    """Resuelve un archivo de la segunda entrega según su variante."""
    if "aditivo" in d or "competencia" in d:
        out: Dict[str, Any] = {"variante": "grafo"}
        if "aditivo" in d:
            out["aditivo"] = resolver_aditivo(d["aditivo"])
        if "competencia" in d:
            out["competencia"] = resolver_competencia(d["competencia"])
        return out
    var = str(d["parametros"]["variante"])
    if var == "costos_participacion":
        return resolver_costos(d)
    if var == "rondas_con_fallas":
        return resolver_rondas(d)
    raise ValueError(f"variante desconocida: '{var}'.")


# ===================================================================================== informe en texto
def _n(v: float) -> str:
    return f"{v:g}" if abs(v - round(v)) > 1e-9 else str(int(round(v)))


def a_markdown(nombre: str, res: Mapping[str, Any]) -> str:
    """Traza legible del resultado (para leerla en la sustentación)."""
    L: List[str] = [f"# {nombre}", ""]
    var = res["variante"]
    if var == "costos_participacion":
        e, vr, mi = res["entregado"], res["voraz_por_razon"], res["mejor_individual"]
        L += [f"Costos de participación, W = {_n(res['W'])}, {res['elementos']} elementos.", "",
              "## Voraz por razón (ganancia / costo)", "",
              "| Iteración | Elegido | Ganancia | Costo | Razón | Decisión | Costo acumulado | f |",
              "|---|---|---|---|---|---|---|---|"]
        for p in res["traza"]:
            L.append(f"| {p['iteracion']} | {p['nodo']} | {p['ganancia']} | {_n(p['costo'])} | {p['razon']:.3f} | "
                     f"{p['decision']} | {_n(p['costo_acumulado'])} | {p['f_acumulada']} |")
        L += ["", f"- Voraz por razón: {', '.join(vr['A'])} con f = {vr['f']} y costo {_n(vr['costo'])}.",
              f"- Mejor nodo individual: {mi['nodo']} con f = {mi['f']} (costo {_n(mi['costo'])}).",
              f"- Se entrega ({res['eleccion']}): **{', '.join(e['A'])}**, f = {e['f']}, costo {_n(e['costo'])}.",
              f"- Evaluaciones: {res['evaluaciones']} = N'(N'+1)/2 + N' con N' = {res['candidatos']}.",
              f"- Regla 1 (sacar un nodo y meter otro que quepa): {_regla1(res['regla1'])}.", ""]
        r = res["referencias"]
        L += ["## Referencias", ""]
        if "exacto" in r:
            x = r["exacto"]
            L.append(f"- Exacto: {', '.join(x['A'])}, f = {x['f']}, costo {_n(x['costo'])}"
                     f" ({x['hojas']} grupos factibles).")
        else:
            L.append("- Exacto: se omite (demasiados grupos factibles para este tamaño).")
        if "enumeracion_parcial" in r:
            L.append(f"- Enumeración parcial (1 - 1/e): f = {r['enumeracion_parcial']['f']}.")
        else:
            L.append("- Enumeración parcial: se omite por tamaño.")
        L.append(f"- Voraz que ignora los costos: {', '.join(r['voraz_ignorando_costos']['A'])}, "
                 f"f = {r['voraz_ignorando_costos']['f']}.")
        if res["razon_contra_optimo"] is not None:
            L.append(f"- Razón entregado / óptimo: {res['razon_contra_optimo']:.3f} (garantía: >= 0.316).")
    elif var == "rondas_con_fallas":
        L += [f"T = {res['T']} rondas, k = {res['k']}, B = {res['B_total']} para todas las rondas.", ""]
        for t, c in enumerate(res["caidos_por_ronda"], 1):
            L.append(f"- Ronda {t}: caen {', '.join(c) if c else 'ninguno'}.")
        for pol, p in res["politicas"].items():
            L += ["", f"## Política {pol}: plan {p['plan']}", "",
                  "| t | Selección (f) | Disponible = plan + arrastre | Reparto | Gastado | Pasa | Utilidad |",
                  "|---|---|---|---|---|---|---|"]
            for ro in p["rondas"]:
                rep = ", ".join(f"{k}={v}" for k, v in ro["reparto"].items()) or "nadie"
                L.append(f"| {ro['ronda']} | {', '.join(ro['seleccion'])} ({ro['f']}) | {ro['disponible']} = "
                         f"{ro['plan']} + {ro['arrastre_entra']} | {rep} | {ro['gastado']} | {ro['arrastre_sale']} | "
                         f"{_n(ro['utilidad'])} |")
            L += ["", f"Total: utilidad {_n(p['utilidad_total'])}, gastado {p['gastado_total']}, "
                  f"sin gastar al final {p['sin_gastar_final']}."]
        L += ["", f"**Gana: {res['gana']}.**"]
    else:
        if "aditivo" in res:
            a = res["aditivo"]
            L += ["## Caso aditivo", "", f"gamma = {_n(a['gamma'])}, B = {a['B']}, h = {a['h']}.", "",
                  "Ganancias de v_i = u_i + gamma s_i h (s_i = grado):", ""]
            for i, g in a["ganancias_v"].items():
                L.append(f"- {i} (s = {_n(a['grado'][i])}): {[_n(v) for v in g]}")
            L += ["", "Unidades del voraz: " + ", ".join(f"{p['nodo']} (+{_n(p['ganancia'])})" for p in a["traza"]), "",
                  f"- Voraz: {a['voraz']['reparto']} con U_ad = {_n(a['voraz']['utilidad'])}.",
                  f"- Óptimo por DP: {a['optimo_dp']['reparto']} con {_n(a['optimo_dp']['utilidad'])}.",
                  f"- Reparto que ignora el grafo: {a['reparto_ignorando_grafo']['reparto']} con "
                  f"{_n(a['reparto_ignorando_grafo']['utilidad'])}.", ""]
        if "competencia" in res:
            c = res["competencia"]
            hh = c["heuristica"]
            L += ["## Caso de competencia", "", f"gamma = {_n(c['gamma'])}, B = {c['B']}.", "",
                  "Unidades del voraz: " + ", ".join(
                      f"{p['nodo']} (+{_n(p['ganancia'])}: propia {_n(p['propia'])}, vecinos {_n(p['vecinos'])})"
                      for p in c["traza_voraz"]), "",
                  f"- Voraz: {c['voraz']['reparto']} con U_co = {_n(c['voraz']['utilidad'])}.",
                  f"- Potenciales: {', '.join(f'{k}={_n(v)}' for k, v in hh['potenciales'].items())}.",
                  f"- Conjunto independiente por potencial: {', '.join(hh['conjunto_independiente'])}; "
                  f"reparto {hh['reparto_independiente']}.",
                  "- Candidatos: " + ", ".join(f"{k} {_n(v)}" for k, v in hh["candidatos"].items()) + ".",
                  f"- Heurística ({hh['eleccion']}): {hh['reparto']} con {_n(hh['utilidad'])}.",
                  (f"- Óptimo (enumeración de {c['optimo']['repartos_revisados']} repartos): {c['optimo']['reparto']} "
                   f"con {_n(c['optimo']['utilidad'])}." if "utilidad" in c["optimo"] else
                   f"- Óptimo: se omite ({c['optimo']['repartos_posibles']} repartos posibles son demasiados).")]
    return "\n".join(L) + "\n"


def _regla1(r: Mapping[str, Any]) -> str:
    txt = f"{r['probados']} intercambios que caben probados, {len(r['aceptados'])} aceptados"
    return txt + "".join(f" (sale {a['sale']}, entra {a['entra']}: f {a['f_antes']} -> {a['f_despues']})"
                         for a in r["aceptados"])


def _rep(x: Mapping[str, int]) -> str:
    return "{" + ", ".join(f"{k}: {v}" for k, v in x.items()) + "}"


def resumen_linea(nombre: str, res: Mapping[str, Any]) -> str:
    """Una línea por archivo para la consola."""
    var = res["variante"]
    if var == "costos_participacion":
        e = res["entregado"]
        vr, mi = res["voraz_por_razon"], res["mejor_individual"]
        ex = res["referencias"].get("exacto")
        return (f"{nombre}: costos -> voraz por razón {{{', '.join(vr['A'])}}} f = {vr['f']} "
                f"(costo {_n(vr['costo'])}); "
                f"mejor individual {{{mi['nodo']}}} f = {mi['f']}; se devuelve {res['eleccion']}: "
                f"{{{', '.join(e['A'])}}} f = {e['f']}, costo {_n(e['costo'])}"
                + (f"; óptimo f = {ex['f']}" if ex else "") + f"; regla 1: {_regla1(res['regla1'])}")
    if var == "rondas_con_fallas":
        p = res["politicas"]
        return (f"{nombre}: rondas -> uniforme {_n(p['uniforme']['utilidad_total'])} (plan {p['uniforme']['plan']}), "
                f"concentrado {_n(p['concentrado']['utilidad_total'])} (plan {p['concentrado']['plan']}); "
                f"mismas fallas; gana {res['gana']}")
    partes = []
    if "aditivo" in res:
        a = res["aditivo"]
        partes.append(f"aditivo voraz {_n(a['voraz']['utilidad'])} (DP {_n(a['optimo_dp']['utilidad'])})")
    if "competencia" in res:
        c = res["competencia"]
        opt = f", óptimo {_n(c['optimo']['utilidad'])}" if "utilidad" in c["optimo"] else ""
        partes.append(f"competencia voraz {_rep(c['voraz']['reparto'])} = {_n(c['voraz']['utilidad'])}, "
                      f"heurística {_rep(c['heuristica']['reparto'])} = {_n(c['heuristica']['utilidad'])}{opt}")
    return f"{nombre}: grafo -> " + "; ".join(partes)


def verificar(res: Mapping[str, Any]) -> List[Tuple[str, bool]]:
    """Chequeos de consistencia del resultado (todos deben dar True)."""
    ch: List[Tuple[str, bool]] = []
    var = res["variante"]
    if var == "costos_participacion":
        e, ex = res["entregado"], res["referencias"].get("exacto")
        ch.append(("el grupo entregado cabe en W", e["costo"] <= res["W"] + TOL))
        ch.append(("se devuelve el mejor entre el voraz por razón y el mejor individual",
                   e["f"] == max(res["voraz_por_razon"]["f"], res["mejor_individual"]["f"])))
        if ex is not None:
            ch.append(("f entregado <= f óptimo", e["f"] <= ex["f"]))
            ch.append(("garantía 1/2 (1 - 1/e)", e["f"] >= 0.5 * (1 - 1 / 2.718281828459045) * ex["f"] - TOL))
        ch.append(("evaluaciones = N'(N'+1)/2 + N'",
                   res["evaluaciones"] == res["candidatos"] * (res["candidatos"] + 1) // 2 + res["candidatos"]))
    elif var == "rondas_con_fallas":
        for pol, p in res["politicas"].items():
            ch.append((f"{pol}: gastado + sin gastar = B",
                       p["gastado_total"] + p["sin_gastar_final"] == res["B_total"]))
            ch.append((f"{pol}: cada ronda reparte el óptimo con sus topes",
                       all(abs(r["utilidad"] - r["utilidad_dp"]) <= TOL for r in p["rondas"])))
            ch.append((f"{pol}: nadie supera su presupuesto total", all(v >= 0 for v in p["restante"].values())))
            ch.append((f"{pol}: ningún caído participa",
                       all(not set(r["seleccion"]) & set(r["caidos"]) for r in p["rondas"])))
    else:
        if "aditivo" in res:
            a = res["aditivo"]
            ch.append(("aditivo: voraz = DP", abs(a["voraz"]["utilidad"] - a["optimo_dp"]["utilidad"]) <= TOL))
            ch.append(("aditivo: U por la forma reagrupada = U por la definición",
                       abs(a["voraz"]["utilidad"] - a["voraz"]["utilidad_por_definicion"]) <= TOL))
        if "competencia" in res:
            c = res["competencia"]
            uh = c["heuristica"]["utilidad"]
            ch.append(("competencia: heurística >= voraz", uh >= c["voraz"]["utilidad"] - TOL))
            if "utilidad" in c["optimo"]:
                ch.append(("competencia: heurística <= óptimo", uh <= c["optimo"]["utilidad"] + TOL))
    return ch
