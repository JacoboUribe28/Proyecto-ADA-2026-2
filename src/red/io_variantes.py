"""Datos de las tres variantes: se leen del caso si vienen y, si no, se generan de forma sintética y
reproducible. Cada dato declara su origen en la salida (como las categorías de la solución base).

Claves opcionales (en ``parametros`` o en la raíz del JSON; los nombres alternativos también valen):

=====================  =====================================================  ===========================
Variante               Clave                                                  Si falta
=====================  =====================================================  ===========================
Costos                 nodo: ``costo_participacion`` (o ``costo``)            entero al azar entre 1 y 5,
                                                                              semilla 36922
Costos                 ``presupuesto_participacion_L``                        L = k * costo promedio,
                                                                              redondeado
Rondas                 ``numero_rondas_T``                                    T = 5
Rondas                 ``probabilidad_falla_q`` (o ``probabilidad_falla``)    q = 0.2
Rondas                 ``presupuesto_total_rondas_B``                         B = T * (presupuesto por
                                                                              ronda del caso)
Rondas                 ``semilla_fallas``                                     36923
Rondas                 nodo: ``presupuesto_ruido_total`` o global             ceil(B / (2 k))
                       ``presupuesto_ruido_total_por_nodo``
Rondas                 ``fallas_por_ronda`` {"2": ["N03"], ...} o nodo:       cada nodo caído con
                       ``rondas_caido`` [2, 3]                                probabilidad q en cada ronda
Vecinos                ``efecto_vecinos_gamma`` (o ``gamma``)                 gamma = 0.1
Vecinos                ``aristas`` [["N01", "N02"], ["N01", "N05", 0.5]] o    cada par conectado con
                       nodo: ``vecinos`` ["N02", ...]                         probabilidad 4/(N-1) (4 vecinos
                                                                              en promedio), semilla 36924
=====================  =====================================================  ===========================
"""

from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set, Tuple

from .rondas import presupuesto_total_por_defecto
from .vecinos import construir_adyacencia

SEMILLA_COSTOS, SEMILLA_FALLAS, SEMILLA_GRAFO = 36922, 36923, 36924
COSTO_MIN, COSTO_MAX = 1, 5
T_DEFECTO, Q_DEFECTO = 5, 0.2
GAMMA_DEFECTO, GRADO_MEDIO = 0.1, 4

CLAVES: Dict[str, Tuple[str, ...]] = {
    "costo": ("costo_participacion", "costo", "cost"),
    "L": ("presupuesto_participacion_L", "presupuesto_participacion", "L"),
    "T": ("numero_rondas_T", "numero_rondas", "rondas", "T"),
    "q": ("probabilidad_falla_q", "probabilidad_falla", "p_falla", "q"),
    "B_total": ("presupuesto_total_rondas_B", "presupuesto_total_rondas", "presupuesto_total_B"),
    "semilla_fallas": ("semilla_fallas",),
    "eps_nodo": ("presupuesto_ruido_total", "presupuesto_total", "epsilon_total"),
    "eps_global": ("presupuesto_ruido_total_por_nodo",),
    "calendario": ("fallas_por_ronda", "fallas"),
    "caido_nodo": ("rondas_caido",),
    "gamma": ("efecto_vecinos_gamma", "efecto_vecinos", "gamma"),
    "aristas": ("aristas", "conexiones"),
    "vecinos_nodo": ("vecinos",),
}


def _exigir(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def _es_entero(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _es_numero(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _buscar(d: Mapping[str, Any], nombres: Sequence[str]) -> Tuple[Any, Optional[str]]:
    """Primer valor presente entre ``nombres``, buscando en ``parametros`` y luego en la raíz."""
    p = d.get("parametros")
    for lugar in ((p,) if isinstance(p, dict) else ()) + (d,):
        for nombre in nombres:
            if nombre in lugar:
                return lugar[nombre], nombre
    return None, None


def _de_nodos(nodos: Sequence[Mapping[str, Any]], nombres: Sequence[str]) -> Tuple[List[Any], List[int]]:
    """Valor de la clave en cada nodo (None si no la trae) y posiciones de los que no la traen."""
    valores, faltan = [], []
    for pos, n in enumerate(nodos):
        v = next((n[c] for c in nombres if c in n), None)
        valores.append(v)
        if v is None:
            faltan.append(pos)
    return valores, faltan


# ----------------------------------------------------------------------------- variante 1
def _costos(
    d: Mapping[str, Any], nodos: Sequence[Mapping[str, Any]], ids: Sequence[Any], k: int, ctx: str
) -> Dict[str, Any]:
    N = len(nodos)
    valores, faltan = _de_nodos(nodos, CLAVES["costo"])
    if len(faltan) == N:
        rnd = random.Random(SEMILLA_COSTOS)
        c: List[float] = [rnd.randint(COSTO_MIN, COSTO_MAX) for _ in range(N)]
        origen_c = (
            f"sintéticos: entero al azar entre {COSTO_MIN} y {COSTO_MAX} por nodo "
            f"(semilla {SEMILLA_COSTOS}); el caso no trae costos"
        )
    else:
        _exigir(not faltan, f"{ctx}: faltan costos de participación en los nodos {[ids[i] for i in faltan][:5]}")
        malos = [ids[i] for i, v in enumerate(valores) if not (_es_numero(v) and v > 0)]
        _exigir(not malos, f"{ctx}: el costo de participación debe ser un número > 0 (nodos {malos[:5]})")
        c = list(valores)
        origen_c = "dados en el archivo de entrada"
    L, clave = _buscar(d, CLAVES["L"])
    if clave is None:
        L = round(k * sum(c) / N)
        origen_L = f"L = k * costo promedio = {k} * {sum(c) / N:.2f}, redondeado (el caso no trae L)"
    else:
        _exigir(_es_numero(L) and L >= 0, f"{ctx}: {clave} debe ser un número >= 0 (L={L})")
        origen_L = f"dado en el archivo de entrada ({clave})"
    return {"c": c, "L": L, "origen_costos": origen_c, "origen_L": origen_L}


# ----------------------------------------------------------------------------- variante 2
def _rondas(
    d: Mapping[str, Any], nodos: Sequence[Mapping[str, Any]], ids: Sequence[Any], k: int, B: int, ctx: str
) -> Dict[str, Any]:
    N = len(nodos)
    pos = {str(i): j for j, i in enumerate(ids)}
    T, cT = _buscar(d, CLAVES["T"])
    if cT is None:
        T = T_DEFECTO
    _exigir(_es_entero(T) and T >= 1, f"{ctx}: el número de rondas debe ser un entero >= 1 (T={T})")
    q, cq = _buscar(d, CLAVES["q"])
    q = Q_DEFECTO if cq is None else q
    _exigir(_es_numero(q) and 0 <= q <= 1, f"{ctx}: la probabilidad de falla q debe estar en [0, 1] (q={q})")
    B_tot, cB = _buscar(d, CLAVES["B_total"])
    if cB is None:
        B_tot = T * B
        origen_B = (f"supuesto: B = T x presupuesto por ronda = {T} x {B} = {B_tot} (así el gasto uniforme "
                    f"reproduce el presupuesto por ronda del caso)")
    else:
        _exigir(_es_entero(B_tot) and B_tot >= 0, f"{ctx}: {cB} debe ser un entero >= 0 (B={B_tot})")
        origen_B = f"dado en el archivo de entrada ({cB})"
    semilla, cs = _buscar(d, CLAVES["semilla_fallas"])
    if cs is None:
        semilla = SEMILLA_FALLAS
    _exigir(_es_entero(semilla), f"{ctx}: la semilla de las fallas debe ser un entero (semilla={semilla})")
    valores, faltan = _de_nodos(nodos, CLAVES["eps_nodo"])
    eps_global, c_eg = _buscar(d, CLAVES["eps_global"])
    if len(faltan) == N:
        if c_eg is None:
            e = presupuesto_total_por_defecto(B_tot, k)
            eps = [e] * N
            origen_eps = (
                f"supuesto: ceil(B / (2 k)) = {e} unidades por nodo para todo el proyecto "
                f"(la mitad de lo que recibiría participando en todas las rondas con gasto uniforme)"
            )
        else:
            _exigir(_es_entero(eps_global) and eps_global >= 0, f"{ctx}: {c_eg} debe ser un entero >= 0")
            eps = [eps_global] * N
            origen_eps = f"dado en el archivo de entrada ({c_eg}), igual para todos los nodos"
    else:
        _exigir(not faltan, f"{ctx}: faltan presupuestos totales en los nodos {[ids[i] for i in faltan][:5]}")
        malos = [ids[i] for i, v in enumerate(valores) if not (_es_entero(v) and v >= 0)]
        _exigir(not malos, f"{ctx}: el presupuesto total de ruido debe ser un entero >= 0 (nodos {malos[:5]})")
        eps = list(valores)
        origen_eps = "dados en el archivo de entrada"

    calendario: Optional[Dict[int, Set[int]]] = None
    cal, c_cal = _buscar(d, CLAVES["calendario"])
    caidos_nodo, sin_caida = _de_nodos(nodos, CLAVES["caido_nodo"])
    if c_cal is not None:
        _exigir(len(sin_caida) == N, f"{ctx}: use {c_cal} o 'rondas_caido' en los nodos, no ambos")
        _exigir(isinstance(cal, dict), f'{ctx}: {c_cal} debe ser un objeto {{"ronda": [ids caídos]}}')
        calendario = {}
        for t_txt, lista in cal.items():
            _exigir(
                str(t_txt).isdigit() and 1 <= int(t_txt) <= T,
                f"{ctx}: la ronda '{t_txt}' de {c_cal} debe ser un entero entre 1 y {T}",
            )
            _exigir(
                isinstance(lista, list) and all(str(v) in pos for v in lista),
                f"{ctx}: {c_cal}['{t_txt}'] debe ser una lista de ids de nodos existentes",
            )
            calendario[int(t_txt)] = {pos[str(v)] for v in lista}
        origen_f = f"calendario dado en el archivo de entrada ({c_cal})"
    elif len(sin_caida) < N:
        calendario = {}
        for i, lista in enumerate(caidos_nodo):
            if lista is None:
                continue
            _exigir(
                isinstance(lista, list) and all(_es_entero(t) and 1 <= t <= T for t in lista),
                f"{ctx}: 'rondas_caido' del nodo {ids[i]} debe ser una lista de rondas entre 1 y {T}",
            )
            for t in lista:
                calendario.setdefault(t, set()).add(i)
        origen_f = "calendario dado en el archivo de entrada (rondas_caido de cada nodo)"
    else:
        origen_f = (
            f"simuladas: en cada ronda cada nodo está caído con probabilidad q = {q}, independiente de las "
            f"demás rondas (semilla {semilla}{'' if cs is not None else ', supuesta'})"
        )
    origen_T = "dado en el archivo de entrada" if cT is not None else f"supuesto: T = {T_DEFECTO}"
    if cq is None:
        origen_T += f"; q = {q} supuesta (el caso no la trae)"
    return {
        "T": T,
        "q": q,
        "B_total": B_tot,
        "eps": eps,
        "calendario": calendario,
        "semilla": semilla,
        "origen_T": origen_T,
        "origen_B_total": origen_B,
        "origen_eps": origen_eps,
        "origen_fallas": origen_f,
    }


# ----------------------------------------------------------------------------- variante 3
def _vecinos(d: Mapping[str, Any], nodos: Sequence[Mapping[str, Any]], ids: Sequence[Any], ctx: str) -> Dict[str, Any]:
    N = len(nodos)
    pos = {str(i): j for j, i in enumerate(ids)}
    gamma, cg = _buscar(d, CLAVES["gamma"])
    if cg is None:
        gamma = GAMMA_DEFECTO
        origen_g_ = f"supuesto: gamma = {GAMMA_DEFECTO} (el efecto es pequeño: las curvas «se mueven un poco»)"
    else:
        _exigir(_es_numero(gamma) and gamma >= 0, f"{ctx}: {cg} debe ser un número >= 0 (gamma={gamma})")
        origen_g_ = f"dado en el archivo de entrada ({cg})"

    pares: Dict[Tuple[int, int], float] = {}

    def agregar(a: Any, b: Any, w: Any, de_donde: str) -> None:
        _exigir(str(a) in pos and str(b) in pos, f"{ctx}: la arista ({a}, {b}) de {de_donde} usa un id inexistente")
        i, j = pos[str(a)], pos[str(b)]
        _exigir(i != j, f"{ctx}: el nodo {a} no puede ser vecino de sí mismo")
        _exigir(_es_numero(w) and w > 0, f"{ctx}: el peso de la arista ({a}, {b}) debe ser un número > 0")
        par = (min(i, j), max(i, j))
        _exigir(
            par not in pares or pares[par] == float(w),
            f"{ctx}: la arista ({a}, {b}) aparece dos veces con pesos distintos",
        )
        pares[par] = float(w)

    lista, cl = _buscar(d, CLAVES["aristas"])
    vecinos_nodo, sin_vec = _de_nodos(nodos, CLAVES["vecinos_nodo"])
    if cl is not None:
        _exigir(isinstance(lista, list), f"{ctx}: {cl} debe ser una lista de [id, id] o [id, id, peso]")
        for e in lista:
            _exigir(
                isinstance(e, list) and len(e) in (2, 3),
                f"{ctx}: cada arista de {cl} debe ser [id, id] o [id, id, peso]",
            )
            agregar(e[0], e[1], e[2] if len(e) == 3 else 1.0, cl)
        origen_g = f"dado en el archivo de entrada ({cl})"
    if len(sin_vec) < N:
        for i, vs in enumerate(vecinos_nodo):
            if vs is None:
                continue
            _exigir(isinstance(vs, list), f"{ctx}: 'vecinos' del nodo {ids[i]} debe ser una lista")
            for v in vs:
                if isinstance(v, dict):
                    agregar(ids[i], v.get("id"), v.get("peso", 1.0), f"los vecinos de {ids[i]}")
                else:
                    agregar(ids[i], v, 1.0, f"los vecinos de {ids[i]}")
        origen_g = "dado en el archivo de entrada" + (f" ({cl} y 'vecinos')" if cl is not None else " ('vecinos')")
    if cl is None and len(sin_vec) == N:
        q = min(1.0, GRADO_MEDIO / (N - 1)) if N > 1 else 0.0
        rnd = random.Random(SEMILLA_GRAFO)
        for i in range(N):
            for j in range(i + 1, N):
                if rnd.random() < q:
                    pares[(i, j)] = 1.0
        origen_g = (
            f"sintético (Erdős–Rényi): cada par de nodos conectado con probabilidad {GRADO_MEDIO}/(N - 1) = {q:.4f}, "
            f"{GRADO_MEDIO} vecinos en promedio (semilla {SEMILLA_GRAFO}), pesos 1; el caso no trae relaciones"
        )
    aristas = [(i, j, w) for (i, j), w in sorted(pares.items())]
    return {
        "gamma": gamma,
        "aristas": aristas,
        "ady": construir_adyacencia(N, aristas),
        "origen_gamma": origen_g_,
        "origen_grafo": origen_g,
    }


def leer_variantes(
    d: Mapping[str, Any], nodos: Sequence[Mapping[str, Any]], ids: Sequence[Any], k: int, B: int, ctx: str
) -> Dict[str, Any]:
    """Datos de las tres variantes del caso (leídos o sintéticos, con su origen). No modifica ``d``."""
    return {
        "costos": _costos(d, nodos, ids, k, ctx),
        "rondas": _rondas(d, nodos, ids, k, B, ctx),
        "vecinos": _vecinos(d, nodos, ids, ctx),
    }
