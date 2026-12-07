"""Salidas de las variantes: traza.md (para leer), traza.json (para máquinas) y CSV, una carpeta por
variante dentro de ``resultados/<caso>/``."""

from __future__ import annotations

import csv
import json
import os
from typing import Any, Dict, List, Sequence

from . import AUTOR, CODIGO, PROYECTO, __version__
from .costos import GARANTIA_ENUMERACION, GARANTIA_VORAZ_MODIFICADO
from .rondas import POLITICAS

FILAS_MAX_REPARTO = 120


def _celda(texto: Any) -> str:
    return str(texto).replace("|", "\\|")


def _cats(caso: Dict[str, Any], mask: int) -> str:
    nombres = [caso["universo"][j] for j in range(mask.bit_length()) if mask >> j & 1]
    return ", ".join(nombres) if nombres else "ninguna"


def _ms(s: float) -> str:
    return f"{s * 1e3:.3f} ms"


def _encabezado(titulo: str, caso: Dict[str, Any]) -> List[str]:
    return [
        f"# Traza de la variante «{titulo}» · caso «{caso['nombre']}»",
        "",
        f"*{PROYECTO} · {AUTOR} ({CODIGO}) · versión {__version__}*",
        "",
    ]


def _tabla_verificacion(res: Dict[str, Any], titulo: str = "Comprobación") -> List[str]:
    """Tabla de chequeos. Los del caso de control van en su propia sección (``_control_md``)."""
    L = ["| # | " + titulo + " | ¿Cumple? | Detalle |", "|---|---|---|---|"]
    filas = [(nombre, v) for nombre, v in res["verificacion"].items() if not nombre.startswith("control: ")]
    for n, (nombre, v) in enumerate(filas, start=1):
        L.append(f"| {n} | {_celda(nombre)} | {'Sí' if v['cumple'] else '**NO**'} | {_celda(v['detalle'])} |")
    return L


def _tabla_reparto(caso: Dict[str, Any], traza_rep: Sequence[tuple], topes: Dict[int, int] | None = None) -> List[str]:
    ids = caso["ids"]
    cab = "| Unidad | Para | g (ganancia) | Unidades del nodo |" + (" Tope |" if topes else "")
    L = [cab, "|---|---|---|---|" + ("---|" if topes else "")]
    filas: List[Any] = list(traza_rep)
    if len(filas) > FILAS_MAX_REPARTO:
        mitad = FILAS_MAX_REPARTO // 2
        filas = filas[:mitad] + [None] + filas[-mitad:]
    for f in filas:
        if f is None:
            L.append(
                f"| … | … {len(traza_rep) - FILAS_MAX_REPARTO} unidades más en el CSV … | | |" + (" |" if topes else "")
            )
            continue
        p, i, g, xv = f
        L.append(f"| {p} | {ids[i]} | {g:.4f} | {xv} |" + (f" {topes[i]} |" if topes else ""))
    return L


def _seleccion_md(caso: Dict[str, Any], traza_sel: Sequence[Dict[str, Any]]) -> List[str]:
    ids = caso["ids"]
    L = ["| Paso | Elegido | Δ | Categorías nuevas | f(A) acumulada | Segundo mejor (Δ) |", "|---|---|---|---|---|---|"]
    for t in traza_sel:
        otros = sorted(((d, j) for j, d in t["candidatos"].items() if j != t["nodo"]), key=lambda p: (-p[0], p[1]))
        segundo = f"{ids[otros[0][1]]} ({otros[0][0]})" if otros else "—"
        L.append(
            f"| {t['paso']} | {ids[t['nodo']]} | {t['ganancia']} | {_cats(caso, t['nuevas'])} | "
            f"{t['acumulado']} | {segundo} |"
        )
    return L


def _control_md(res: Dict[str, Any]) -> List[str]:
    """Sección con los números del caso de control (si el caso los trae) frente a los obtenidos."""
    filas = [(n, v) for n, v in res["verificacion"].items() if n.startswith("control: ")]
    if not filas:
        return []
    L = [
        "## Caso de control: números esperados frente a obtenidos",
        "",
        "| Dato | ¿Coincide? | Detalle |",
        "|---|---|---|",
    ]
    for n, v in filas:
        L.append(f"| {_celda(n[len('control: '):])} | {'Sí' if v['cumple'] else '**NO**'} | {_celda(v['detalle'])} |")
    return L + [""]


# ===================================================================================== costos
def traza_md_costos(caso: Dict[str, Any], res: Dict[str, Any], tr: Dict[str, Any]) -> str:
    ids = caso["ids"]
    c = caso["variantes"]["costos"]["c"]
    so, en = res.get("seleccion_optima"), res.get("enumeracion_parcial_referencia")
    vr, mi = res["voraz_por_razon"], res["mejor_individual"]
    L = _encabezado("costos de participación", caso)
    if caso.get("descripcion"):
        L += [f"*{caso['descripcion']}*", ""]
    L += [
        "| Dato | Valor |",
        "|---|---|",
        f"| Nodos (N), presupuesto de participación (L), presupuesto de ruido (B) | "
        f"{res['N']}, {res['L']:g}, {res['B']} |",
        f"| Costos de participación | {_celda(res['origen_costos'])} |",
        f"| Presupuesto L | {_celda(res['origen_L'])} |",
        f"| Restricción | suma de los costos de los elegidos <= L (reemplaza al cupo k = {res['k_de_referencia']}) |",
        f"| Método entregado | {_celda(res['metodo_entregado'])} |",
        f"| Nodos elegidos | {', '.join(map(str, res['seleccion']))} ({res['eleccion']}) |",
        f"| Costo del grupo | {res['costo_seleccion']:g} de L = {res['L']:g} |",
        f"| Categorías cubiertas f(A) | {res['f']} de {res['categorias_universo']} |",
    ]
    if so:
        L.append(
            f"| Óptimo exacto f* (referencia) | {so['f_opt']} ({so['hojas_grupos_factibles']} grupos factibles); "
            f"razón f/f* = {so['razon_voraz_modificado']:.4f} ≥ (1/2)(1 − 1/e) ≈ {GARANTIA_VORAZ_MODIFICADO:.4f} |"
        )
    L += [
        f"| Utilidad total del reparto | {res['utilidad_total']:.4f} |",
        f"| Tiempo (voraz modificado + reparto) | {_ms(res['tiempo_total_s'])}, mediana de {res['repeticiones']} |",
        f"| ¿Cumple todo? | {'Sí' if res['restricciones_ok'] else '**NO**'} |",
        "",
        "## A. Costo y aporte de cada nodo",
        "",
        "| Nodo | Costo c_j | Categorías | Δ inicial | Razón inicial Δ/c |",
        "|---|---|---|---|---|",
    ]
    for i in sorted(range(caso["N"]), key=lambda j: (-caso["masks"][j].bit_count() / c[j], j)):
        L.append(
            f"| {ids[i]} | {c[i]:g} | {_cats(caso, caso['masks'][i])} | {caso['masks'][i].bit_count()} | "
            f"{caso['masks'][i].bit_count() / c[i]:.3f} |"
        )
    L += [
        "",
        "## B. Voraz por razón (primera mitad del voraz modificado)",
        "",
        "En cada iteración se toma, entre los candidatos que quedan, el de mayor razón Δ/c (categorías nuevas "
        "por unidad de costo). Si cabe en lo que queda de L se agrega; si no, se descarta. Empates: mayor "
        "peso/costo (peso = ganancia de la primera unidad de presupuesto) y luego menor posición. Un nodo con "
        "Δ = 0 se agrega si cabe: no baja f y le da al reparto un participante más.",
        "",
        "| Iteración | Candidato | Δ | Costo | Razón Δ/c | Decisión | Costo acumulado | f acumulada |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for t in tr["seleccion"]:
        L.append(
            f"| {t['iteracion']} | {ids[t['nodo']]} | {t['ganancia']} | {t['costo']:g} | {t['razon']:.3f} | "
            f"{t['decision']} | {t['costo_acumulado']:g} | {t['f_acumulada']} |"
        )
    L += [
        "",
        "## C. Voraz modificado: el mejor de los dos (lo que se entrega)",
        "",
        "| Candidato | Nodos | Costo | f |",
        "|---|---|---|---|",
        f"| Voraz por razón | {', '.join(map(str, vr['seleccion']))} | {vr['costo']:g} | {vr['f']} |",
        f"| Mejor nodo individual (que cabe solo) | {mi['nodo']} | {mi['costo']:g} | {mi['f']} |",
        "",
        f"Se entrega **{res['eleccion']}** (f = {res['f']}; en un empate se queda el voraz por razón, que hace "
        f"participar a más nodos). Garantía (Khuller, Moss y Naor, 1999): f ≥ (1/2)(1 − 1/e) f* ≈ "
        f"{GARANTIA_VORAZ_MODIFICADO:.4f} f*, con {res['evaluaciones']} evaluaciones de la ganancia "
        f"(N'(N'+1)/2 + N', N' = {res['candidatos_que_caben_solos']}).",
        "",
    ]
    if so or en:
        L += [
            "**Referencias (no se entregan; sirven para comprobar la garantía):**",
            "",
            "| Método | Nodos | Costo | f(A) | Trabajo | Tiempo | Garantía |",
            "|---|---|---|---|---|---|---|",
        ]
        if en:
            L.append(
                f"| Enumeración parcial (semillas de 3) | {', '.join(map(str, en['seleccion']))} | {en['costo']:g} | "
                f"{en['f']} | {en['evaluaciones']} evaluaciones | {_ms(en['tiempo_s'])} | "
                f"≥ {GARANTIA_ENUMERACION:.4f} f* |"
            )
        if so:
            L.append(
                f"| Exacto (árbol con poda por costo) | {', '.join(map(str, so['A_opt']))} | {so['costo']:g} | "
                f"{so['f_opt']} | {so['hojas_grupos_factibles']} hojas | {_ms(so['tiempo_s'])} | óptimo |"
            )
        L.append("")
    A = tr["A"]
    L += ["## D. Reparto de B entre los elegidos (voraz con montículo)", ""] + _tabla_reparto(caso, tr["reparto"])
    L += ["", "| Nodo | Unidades recibidas | Utilidad u_i(x_i) |", "|---|---|---|"]
    for i in A:
        L.append(f"| {ids[i]} | {tr['x'][i]} | {caso['utils'][i].valor(tr['x'][i]):.4f} |")
    L += [""] + _control_md(res)
    L += ["## E. ¿Se cumplen las restricciones?", ""] + _tabla_verificacion(res)
    return "\n".join(L) + "\n"


# ===================================================================================== rondas
def traza_md_rondas(caso: Dict[str, Any], res: Dict[str, Any], tr: Dict[str, Any]) -> str:
    ids = caso["ids"]
    pols = res["politicas"]
    L = _encabezado("T rondas con fallas de probabilidad q", caso)
    if caso.get("descripcion"):
        L += [f"*{caso['descripcion']}*", ""]
    cmp_ = res["comparacion"]["mismas_fallas"]
    L += [
        "| Dato | Valor |",
        "|---|---|",
        f"| Nodos (N), cupo por ronda (k), rondas (T) | {res['N']}, {res['k']}, {res['T']} |",
        f"| Presupuesto total B para las T rondas | {res['B_total']} — {_celda(res['origen_B_total'])} |",
        f"| Rondas y probabilidad de falla | T = {res['T']}, q = {res['q']} — {_celda(res['origen_T_y_q'])} |",
        f"| Fallas | {_celda(res['origen_fallas'])} |",
        f"| Presupuesto total de ruido por nodo | {_celda(res['origen_presupuesto_total'])} |",
        "| Gasto uniforme | b_t = ⌊B/T⌋ para t < T |",
        "| Gasto concentrado al inicio | b_t = ⌊B (T − t + 1) / S⌋, S = T(T + 1)/2, para t < T |",
        "| Última ronda y arrastre | b_T = B − (b_1 + … + b_(T−1)); se dispone de a_t = b_t + lo no gastado antes "
        "(c_(t−1)); lo no gastado c_t = a_t − s_t pasa a la ronda siguiente |",
        "| Cada ronda | elegibles = vivos con presupuesto restante; k_t = min(k, elegibles); selección voraz y "
        "reparto voraz de a_t con tope = presupuesto restante |",
        f"| Utilidad total (mismas fallas) | uniforme {cmp_['utilidad_uniforme']:.4f}; concentrado "
        f"{cmp_['utilidad_concentrado']:.4f}; gana **{cmp_['gana']}** |",
        f"| Sin gastar al final | uniforme {cmp_['sin_gastar_uniforme']}; "
        f"concentrado {cmp_['sin_gastar_concentrado']} |",
        f"| Tiempo de las T rondas | uniforme {_ms(pols['uniforme']['tiempo_s'])}; concentrado "
        f"{_ms(pols['concentrado']['tiempo_s'])} (mediana de {res['repeticiones']}) |",
        f"| ¿Cumple todo? | {'Sí' if res['restricciones_ok'] else '**NO**'} |",
        "",
        "## A. Fallas y plan de gasto",
        "",
        "| Ronda t | Caídos | b_t uniforme | b_t concentrado |",
        "|---|---|---|---|",
    ]
    for t in range(1, res["T"] + 1):
        caidos = res["caidos_por_ronda"][str(t)]
        L.append(
            f"| {t} | {', '.join(map(str, caidos)) or '—'} | {pols['uniforme']['plan'][t - 1]} | "
            f"{pols['concentrado']['plan'][t - 1]} |"
        )
    for letra, pol in zip("BC", POLITICAS):
        p = pols[pol]
        tot = p["totales"]
        L += [
            "",
            f"## {letra}. Política «{pol}»: resumen por ronda",
            "",
            "| t | Vivos sin presupuesto | Elegibles | k_t | Elegidos | f (óptimo) | b_t | Entra | a_t | Reparto | "
            "s_t | Sale | Utilidad |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for e in p["rondas"]:
            fo = f"{e['f']} ({e['f_opt']})" if e["f_opt"] is not None else f"{e['f']}"
            rep = ", ".join(f"{n}={u}" for n, u in e["reparto"].items()) or "—"
            L.append(
                f"| {e['ronda']} | {', '.join(map(str, e['vivos_sin_presupuesto'])) or '—'} | {e['elegibles']} | "
                f"{e['k_t']} | {', '.join(map(str, e['seleccion'])) or '—'} | {fo} | {e['plan_b_t']} | "
                f"{e['arrastre_entra']} | {e['disponible_a_t']} | {rep} | {e['gastado_s_t']} | {e['arrastre_sale']} | "
                f"{e['utilidad']:.4f} |"
            )
        L += [
            "",
            f"Totales: utilidad {tot['utilidad']:.4f}; cobertura sumada {tot['f_suma']}"
            + (f" (óptimos por ronda: {tot['f_suma_optima']})" if tot["f_suma_optima"] is not None else "")
            + f"; gastado {tot['gastado']} de {res['B_total']}; sin gastar al final {tot['sin_gastar_al_final']}.",
        ]
    mc = res["comparacion"]["montecarlo"]
    L += ["", "## D. Comparación con muchas trayectorias de fallas (Monte Carlo)", ""]
    if mc:
        L += [
            f"Para cada q se sortean {mc[0]['repeticiones']} trayectorias de fallas (semillas "
            f"{res['comparacion']['montecarlo_semillas']}); en cada una las dos políticas ven las mismas fallas.",
            "",
            "| q | Utilidad media uniforme | Utilidad media concentrado | Gana uniforme | Gana concentrado | Empates | "
            "Sin gastar medio (unif. / conc.) |",
            "|---|---|---|---|---|---|---|",
        ]
        for f in mc:
            L.append(
                f"| {f['q']} | {f['uniforme']['utilidad_media']:.4f} | {f['concentrado']['utilidad_media']:.4f} | "
                f"{f['gana_uniforme']} | {f['gana_concentrado']} | {f['empates']} | "
                f"{f['uniforme']['sin_gastar_medio']:.2f} / {f['concentrado']['sin_gastar_medio']:.2f} |"
            )
    else:
        L.append(str(res["comparacion"]["montecarlo_nota"]))
    L += ["", "## E. Detalle de cada ronda", ""]
    for pol in POLITICAS:
        for rd in tr["salidas"][pol]["rondas"]:
            t = rd["ronda"]
            L += [
                f"### {pol.capitalize()} · ronda {t}",
                "",
                f"Elegibles ({len(rd['elegibles'])}): {', '.join(str(ids[i]) for i in rd['elegibles']) or 'ninguno'}. "
                f"Cupo k_t = {rd['k_t']}. Disponible a_t = {rd['plan']} + {rd['arrastre_entra']} = {rd['disponible']}.",
                "",
            ]
            if rd["traza_seleccion"]:
                L += ["**Selección voraz entre los elegibles**", ""] + _seleccion_md(caso, rd["traza_seleccion"])
                L += ["", "**Reparto (tope = presupuesto restante al empezar la ronda)**", ""]
                L += _tabla_reparto(caso, rd["traza_reparto"], rd["tope_ronda"])
            else:
                L.append("Nadie puede participar: todo lo disponible pasa a la ronda siguiente.")
            L.append("")
    L += _control_md(res)
    L += ["## F. ¿Se cumplen las restricciones?", ""] + _tabla_verificacion(res)
    return "\n".join(L) + "\n"


# ===================================================================================== vecinos
def traza_md_vecinos(caso: Dict[str, Any], res: Dict[str, Any], tr: Dict[str, Any]) -> str:
    ids = caso["ids"]
    A = tr["A"]
    ad, co = res["aditivo"], res["competencia"]
    L = _encabezado("nodos unidos por un grafo", caso)
    if caso.get("descripcion"):
        L += [f"*{caso['descripcion']}*", ""]
    L += [
        "| Dato | Valor |",
        "|---|---|",
        f"| Nodos (N), cupo (k), presupuesto (B) | {res['N']}, {res['k']}, {res['B']} |",
        f"| Intensidad γ | {res['gamma']} — {_celda(res['origen_gamma'])} |",
        f"| Relaciones | {_celda(res['origen_grafo'])}; {res['aristas_totales']} "
        f"{'arista' if res['aristas_totales'] == 1 else 'aristas'} en total |",
        f"| Nodos elegidos (selección base) | {', '.join(map(str, res['seleccion']))} |",
        "| Aristas entre los elegidos | "
        + (", ".join(f"{a}–{b}" + (f" ({w:g})" if w != 1 else "") for a, b, w in res["aristas_entre_elegidos"])
           or "ninguna")
        + f" (grado máximo {res['grado_maximo']}) |",
        f"| Caso aditivo | {_celda(ad['modelo'])} |",
        f"| Caso de competencia | {_celda(co['modelo'])} |",
        f"| Aditivo: voraz de la Parte 1 | {_rep(ad['voraz']['reparto'])}; U = {ad['voraz']['utilidad']:.4f}"
        + (f"; óptimo {ad['optimo']['utilidad']:.4f} ({ad['optimo']['metodo']})" if ad["optimo"] else "")
        + f" · {_ms(ad['tiempo_s'])} |",
        f"| Competencia: voraz de la Parte 1 | {_rep(co['voraz']['reparto'])}; U = {co['voraz']['utilidad']:.4f} · "
        f"{_ms(co['voraz']['tiempo_s'])} |",
        f"| Competencia: heurística propuesta | {_rep(co['heuristica']['reparto'])}; U = "
        f"{co['heuristica']['utilidad']:.4f} (gana: {co['heuristica']['eleccion']}) · "
        f"{_ms(co['heuristica']['tiempo_s'])} |",
    ]
    if co["optimo"]:
        L.append(
            f"| Competencia: óptimo exacto (referencia) | {_rep(co['optimo']['reparto'])}; U = "
            f"{co['optimo']['utilidad']:.4f} ({co['optimo']['repartos_enumerados']} repartos, "
            f"{_ms(co['optimo']['tiempo_s'])}) |"
        )
    L += [
        f"| ¿Cumple todo? | {'Sí' if res['restricciones_ok'] else '**NO**'} |",
        "",
        "## A. Selección (igual que la solución base)",
        "",
    ] + _seleccion_md(caso, tr["seleccion"])
    s = tr["s"]
    L += [
        "",
        "## B. Caso aditivo: el voraz de la Parte 1 sigue siendo óptimo",
        "",
        "Poner x_i unidades en i sube la curva de cada vecino j en γ a_ij x_i. Reagrupando, U = Σ_i [u_i(x_i) − "
        "u_i(0) + γ s_i x_i], con s_i la suma de los pesos de las aristas de i: es separable y cada término es "
        "cóncavo, así que la ganancia de la unidad siguiente de i es u_i(x_i + 1) − u_i(x_i) + γ s_i y el voraz de "
        "la Parte 1 (con esas ganancias) es óptimo.",
        "",
        "| Nodo | s_i | Bono por unidad γ s_i | Unidades | u_i(x_i) |",
        "|---|---|---|---|---|",
    ]
    for j, i in enumerate(A):
        L.append(
            f"| {ids[i]} | {s[j]:g} | {res['gamma'] * s[j]:.4f} | {tr['x_ad'][j]} | "
            f"{caso['utils'][i].valor(tr['x_ad'][j]):.4f} |"
        )
    L += ["", "| Unidad | Para | Ganancia (propia + bono) | Unidades del nodo |", "|---|---|---|---|"]
    filas = tr["aditivo"][:FILAS_MAX_REPARTO]
    for p, loc, g, xv in filas:
        L.append(f"| {p} | {ids[A[loc]]} | {g:.4f} | {xv} |")
    if len(tr["aditivo"]) > FILAS_MAX_REPARTO:
        L.append(f"| … | {len(tr['aditivo']) - FILAS_MAX_REPARTO} unidades más en traza_aditivo.csv | | |")
    base = res["reparto_base"]
    L += [
        "",
        f"Reparto base (ignora el grafo): {_rep(base['reparto'])}; en el modelo aditivo vale "
        f"{ad['reparto_base_en_el_modelo']:.4f}, frente a {ad['voraz']['utilidad']:.4f} del voraz.",
        "",
        "## C. Caso de competencia",
        "",
        "Poner x_i unidades en i corre la curva de cada vecino j: su presupuesto efectivo es y_j = max(0, x_j − γ Σ "
        "a_ij x_i). El voraz de la Parte 1 da cada unidad al nodo cuya unidad extra más aumenta U (su ganancia "
        "propia más lo que pierden sus vecinos, ≤ 0) y se detiene si ninguna unidad aumenta U.",
        "",
        "| Unidad | Para | Ganancia total | Propia | De los vecinos | Unidades del nodo |",
        "|---|---|---|---|---|---|",
    ]
    for t in tr["competencia"][:FILAS_MAX_REPARTO]:
        L.append(
            f"| {t['unidad']} | {ids[A[t['nodo']]]} | {t['ganancia']:.4f} | {t['propia']:.4f} | {t['vecinos']:.4f} | "
            f"{t['unidades_del_nodo']} |"
        )
    if len(tr["competencia"]) > FILAS_MAX_REPARTO:
        L.append(f"| … | {len(tr['competencia']) - FILAS_MAX_REPARTO} unidades más en traza_competencia.csv | | | | |")
    h = co["heuristica"]
    L += [
        "",
        "**Heurística propuesta: el mejor de tres repartos**",
        "",
        "| Candidato | Reparto | U (competencia) |",
        "|---|---|---|",
        f"| Voraz de la Parte 1 sobre U | {_rep(co['voraz']['reparto'])} | {co['voraz']['utilidad']:.4f} |",
        f"| Reparto base (ignora el grafo) | {_rep(base['reparto'])} | {co['reparto_base_en_el_modelo']:.4f} |",
        f"| Conjunto independiente {{{', '.join(h['conjunto_independiente'])}}} con el voraz de la Parte 1 | — | "
        f"{h['utilidad_conjunto_independiente']:.4f} |",
        "",
        f"Se entrega **{h['eleccion']}**: {_rep(h['reparto'])}, U = {h['utilidad']:.4f}. El conjunto independiente "
        "se arma tomando los nodos de mayor potencial p_i = u_i(min(B, c_i)) − u_i(0) y descartando a sus vecinos "
        f"(potenciales: {', '.join(f'{n} {p:.4f}' for n, p in h['potenciales'].items())}).",
        "",
        "| Nodo | Unidades (heurística) | Presupuesto efectivo y_i | u_i(y_i) |",
        "|---|---|---|---|",
    ]
    for j, i in enumerate(A):
        L.append(
            f"| {ids[i]} | {tr['x_h'][j]} | {tr['y_h'][j]:.3f} | {caso['utils'][i].valor(tr['y_h'][j]):.4f} |"
        )
    if co["sensibilidad_gamma"]:
        L += [
            "",
            "**Sensibilidad a γ** (mismos nodos y aristas; repartos en el orden de los nodos elegidos):",
            "",
            "| γ | Voraz | U voraz | Heurística | U heurística | Óptimo | U óptima | Razón voraz | Razón heurística |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for sg in co["sensibilidad_gamma"]:
            L.append(
                f"| {sg['gamma']} | {sg['voraz']['reparto']} | {sg['voraz']['utilidad']:.4f} | "
                f"{sg['heuristica']['reparto']} | {sg['heuristica']['utilidad']:.4f} | {sg['exacto']['reparto']} | "
                f"{sg['exacto']['utilidad']:.4f} | {sg['razon_voraz']:.4f} | {sg['razon_heuristica']:.4f} |"
            )
    L += [""] + _control_md(res)
    L += ["## D. ¿Se cumplen las restricciones?", ""] + _tabla_verificacion(res)
    return "\n".join(L) + "\n"


def _rep(r: Dict[str, int]) -> str:
    return ", ".join(f"{n}={u}" for n, u in r.items()) or "—"


# ===================================================================================== escritura
def _json(ruta: str, obj: Any) -> None:
    with open(ruta, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, ensure_ascii=False)


def _csv(ruta: str, cabecera: Sequence[str], filas: Sequence[Sequence[Any]]) -> None:
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cabecera)
        w.writerows(filas)


def escribir_costos(carpeta: str, caso: Dict[str, Any], res: Dict[str, Any], tr: Dict[str, Any]) -> None:
    os.makedirs(carpeta, exist_ok=True)
    ids = caso["ids"]
    _json(os.path.join(carpeta, "salida.json"), res)
    filas_sel = [
        (t["iteracion"], ids[t["nodo"]], t["ganancia"], t["costo"], f"{t['razon']:.10f}", t["decision"],
         t["costo_acumulado"], t["f_acumulada"])
        for t in tr["seleccion"]
    ]
    filas_rep = [(p, ids[i], f"{g:.10f}", xv) for (p, i, g, xv) in tr["reparto"]]
    _json(
        os.path.join(carpeta, "traza.json"),
        {
            "version": __version__,
            "caso": caso["nombre"],
            "variante": "costos",
            "voraz_por_razon": [
                {
                    "iteracion": t["iteracion"],
                    "candidato": ids[t["nodo"]],
                    "ganancia": t["ganancia"],
                    "costo": t["costo"],
                    "razon": t["razon"],
                    "decision": t["decision"],
                    "costo_acumulado": t["costo_acumulado"],
                    "f_acumulada": t["f_acumulada"],
                    "categorias_nuevas": [
                        caso["universo"][j] for j in range(t["nuevas"].bit_length()) if t["nuevas"] >> j & 1
                    ],
                    "candidatos": {str(ids[j]): {"ganancia": g, "razon": r} for j, (g, r) in t["candidatos"].items()},
                }
                for t in tr["seleccion"]
            ],
            "mejor_individual": res["mejor_individual"],
            "entregado": {"seleccion": res["seleccion"], "f": res["f"], "eleccion": res["eleccion"]},
            "reparto": [
                {"unidad": p, "nodo": ids[i], "ganancia": g, "unidades_del_nodo": xv} for (p, i, g, xv) in tr["reparto"]
            ],
            "verificacion": res["verificacion"],
        },
    )
    with open(os.path.join(carpeta, "traza.md"), "w", encoding="utf-8") as fh:
        fh.write(traza_md_costos(caso, res, tr))
    _csv(
        os.path.join(carpeta, "traza_seleccion.csv"),
        ["iteracion", "candidato", "ganancia_marginal", "costo", "razon", "decision", "costo_acumulado", "f_acumulada"],
        filas_sel,
    )
    _csv(os.path.join(carpeta, "traza_reparto.csv"), ["unidad", "nodo", "ganancia_marginal", "unidades_del_nodo"],
         filas_rep)


def escribir_rondas(carpeta: str, caso: Dict[str, Any], res: Dict[str, Any], tr: Dict[str, Any]) -> None:
    os.makedirs(carpeta, exist_ok=True)
    ids = caso["ids"]
    _json(os.path.join(carpeta, "salida.json"), res)
    rondas_json: Dict[str, List[Dict[str, Any]]] = {}
    filas_rondas, filas_rep = [], []
    for pol in POLITICAS:
        rondas_json[pol] = []
        for rd, e in zip(tr["salidas"][pol]["rondas"], res["politicas"][pol]["rondas"]):
            rondas_json[pol].append(
                {
                    "ronda": rd["ronda"],
                    "caidos": [ids[i] for i in rd["caidos"]],
                    "elegibles": [ids[i] for i in rd["elegibles"]],
                    "plan_b_t": rd["plan"],
                    "arrastre_entra": rd["arrastre_entra"],
                    "disponible_a_t": rd["disponible"],
                    "seleccion": [
                        {
                            "paso": t["paso"],
                            "elegido": ids[t["nodo"]],
                            "ganancia": t["ganancia"],
                            "f_acumulada": t["acumulado"],
                            "ganancias_candidatos": {str(ids[j]): g for j, g in t["candidatos"].items()},
                        }
                        for t in rd["traza_seleccion"]
                    ],
                    "reparto": [
                        {"unidad": p, "nodo": ids[i], "ganancia": g, "unidades_del_nodo": xv,
                         "tope": rd["tope_ronda"][i]}
                        for (p, i, g, xv) in rd["traza_reparto"]
                    ],
                    "gastado_s_t": rd["gastado"],
                    "arrastre_sale": rd["arrastre_sale"],
                    "utilidad": rd["utilidad"],
                }
            )
            filas_rondas.append(
                (pol, e["ronda"], " ".join(map(str, e["caidos"])), e["elegibles"], e["k_t"],
                 " ".join(map(str, e["seleccion"])), e["f"], "" if e["f_opt"] is None else e["f_opt"],
                 e["plan_b_t"], e["arrastre_entra"], e["disponible_a_t"], e["gastado_s_t"], e["arrastre_sale"],
                 f"{e['utilidad']:.6f}")
            )
            filas_rep += [
                (pol, rd["ronda"], p, ids[i], f"{g:.10f}", xv, rd["tope_ronda"][i])
                for (p, i, g, xv) in rd["traza_reparto"]
            ]
    _json(
        os.path.join(carpeta, "traza.json"),
        {"version": __version__, "caso": caso["nombre"], "variante": "rondas",
         "caidos_por_ronda": res["caidos_por_ronda"], "politicas": rondas_json, "verificacion": res["verificacion"]},
    )
    with open(os.path.join(carpeta, "traza.md"), "w", encoding="utf-8") as fh:
        fh.write(traza_md_rondas(caso, res, tr))
    _csv(
        os.path.join(carpeta, "rondas.csv"),
        ["politica", "ronda", "caidos", "elegibles", "k_t", "seleccion", "f", "f_optimo", "plan_b_t", "arrastre_entra",
         "disponible_a_t", "gastado_s_t", "arrastre_sale", "utilidad"],
        filas_rondas,
    )
    _csv(os.path.join(carpeta, "traza_reparto.csv"),
         ["politica", "ronda", "unidad", "nodo", "ganancia_marginal", "unidades_del_nodo", "tope"], filas_rep)
    mc = res["comparacion"]["montecarlo"]
    if mc:
        _csv(
            os.path.join(carpeta, "montecarlo.csv"),
            ["q", "repeticiones", "utilidad_media_uniforme", "utilidad_media_concentrado", "gana_uniforme",
             "gana_concentrado", "empates", "sin_gastar_medio_uniforme", "sin_gastar_medio_concentrado"],
            [(f["q"], f["repeticiones"], f"{f['uniforme']['utilidad_media']:.6f}",
              f"{f['concentrado']['utilidad_media']:.6f}", f["gana_uniforme"], f["gana_concentrado"], f["empates"],
              f"{f['uniforme']['sin_gastar_medio']:.4f}", f"{f['concentrado']['sin_gastar_medio']:.4f}") for f in mc],
        )


def escribir_vecinos(carpeta: str, caso: Dict[str, Any], res: Dict[str, Any], tr: Dict[str, Any]) -> None:
    os.makedirs(carpeta, exist_ok=True)
    ids = caso["ids"]
    A = tr["A"]
    _json(os.path.join(carpeta, "salida.json"), res)
    _json(
        os.path.join(carpeta, "traza.json"),
        {
            "version": __version__,
            "caso": caso["nombre"],
            "variante": "vecinos",
            "seleccion": [
                {"paso": t["paso"], "elegido": ids[t["nodo"]], "ganancia": t["ganancia"], "f_acumulada": t["acumulado"],
                 "ganancias_candidatos": {str(ids[j]): g for j, g in t["candidatos"].items()}}
                for t in tr["seleccion"]
            ],
            "aditivo": [
                {"unidad": p, "nodo": ids[A[loc]], "ganancia": g, "unidades_del_nodo": xv}
                for (p, loc, g, xv) in tr["aditivo"]
            ],
            "competencia_voraz": [
                {"unidad": t["unidad"], "nodo": ids[A[t["nodo"]]], "ganancia": t["ganancia"], "propia": t["propia"],
                 "de_los_vecinos": t["vecinos"], "unidades_del_nodo": t["unidades_del_nodo"]}
                for t in tr["competencia"]
            ],
            "competencia_heuristica": res["competencia"]["heuristica"],
            "verificacion": res["verificacion"],
        },
    )
    with open(os.path.join(carpeta, "traza.md"), "w", encoding="utf-8") as fh:
        fh.write(traza_md_vecinos(caso, res, tr))
    _csv(os.path.join(carpeta, "traza_aditivo.csv"), ["unidad", "nodo", "ganancia_con_bono", "unidades_del_nodo"],
         [(p, ids[A[loc]], f"{g:.10f}", xv) for (p, loc, g, xv) in tr["aditivo"]])
    _csv(
        os.path.join(carpeta, "traza_competencia.csv"),
        ["unidad", "nodo", "ganancia_total", "ganancia_propia", "ganancia_vecinos", "unidades_del_nodo"],
        [(t["unidad"], ids[A[t["nodo"]]], f"{t['ganancia']:.10f}", f"{t['propia']:.10f}", f"{t['vecinos']:.10f}",
          t["unidades_del_nodo"]) for t in tr["competencia"]],
    )
    _csv(os.path.join(carpeta, "aristas.csv"), ["nodo_a", "nodo_b", "peso"],
         [(ids[i], ids[j], a) for i, j, a in caso["variantes"]["vecinos"]["aristas"]])
    sens = res["competencia"]["sensibilidad_gamma"]
    if sens:
        _csv(
            os.path.join(carpeta, "sensibilidad_gamma.csv"),
            ["gamma", "U_voraz", "U_heuristica", "U_optima", "razon_voraz", "razon_heuristica", "reparto_voraz",
             "reparto_heuristica", "reparto_optimo"],
            [(sg["gamma"], f"{sg['voraz']['utilidad']:.6f}", f"{sg['heuristica']['utilidad']:.6f}",
              f"{sg['exacto']['utilidad']:.6f}", f"{sg['razon_voraz']:.6f}", f"{sg['razon_heuristica']:.6f}",
              " ".join(map(str, sg["voraz"]["reparto"])), " ".join(map(str, sg["heuristica"]["reparto"])),
              " ".join(map(str, sg["exacto"]["reparto"]))) for sg in sens],
        )
