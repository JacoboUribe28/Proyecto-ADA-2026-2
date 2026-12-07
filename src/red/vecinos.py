"""VARIANTE 3 — Nodos unidos por un grafo: el presupuesto de un nodo mueve la utilidad de sus vecinos.

Los nodos forman un grafo no dirigido con pesos a_ij > 0 (1 si no se dan) y hay una intensidad
gamma >= 0. Con un reparto x entre los nodos elegidos (x_i = 0 fuera de ellos), poner x_i unidades
en el nodo i mueve la curva de utilidad de cada vecino j (Informe, Sección 8):

* Caso ADITIVO: la curva del vecino sube. u~_j(x_j) = u_j(x_j) + gamma * suma_{i en N(j)} a_ij x_i, y

      U_ad(x) = suma_j [u_j(x_j) - u_j(0)] + gamma suma_j suma_{i en N(j)} a_ij x_i
              = suma_i [u_i(x_i) - u_i(0) + gamma s_i x_i],     s_i = suma_{j en N(i)} a_ij.

  Es separable y cada término es cóncavo y creciente: el voraz de la Parte 1 sigue siendo óptimo
  (``repartir_aditivo_voraz``, O(n + m + B log n)).

* Caso de COMPETENCIA: la curva del vecino se corre a la derecha. Con
  z_j = x_j - gamma * suma_{i en N(j)} a_ij x_i y y_j = max(0, z_j) (presupuesto efectivo),

      U_co(x) = suma_j [u_j(y_j) - u_j(0)].

  Ya no es separable ni monótona; con gamma >= 1 contiene a Conjunto Independiente Máximo, así que
  es NP-difícil. Algoritmos:
    - ``repartir_competencia_voraz``: el voraz de la Parte 1 sobre U_co (cada unidad al nodo de mayor
      U_co(x + e_i) - U_co(x); se detiene si ninguna unidad aumenta U_co). Montículo con versiones y
      actualización a distancia 2: O(n + m + B (d^3 + d^2 log(n + B d^2))).
    - ``repartir_competencia_ingenuo``: el mismo voraz recalculando todo (control), Theta(B (n + 2m)).
    - ``repartir_competencia_heuristica``: el mejor de tres repartos: el voraz, el reparto base (que
      ignora el grafo) y el reparto óptimo sobre un conjunto independiente elegido de forma voraz por
      potencial u_i(min(B, c_i)) - u_i(0).
    - ``repartir_competencia_exacto``: enumera los repartos con suma <= B, C(B + n, n) hojas.
"""

from __future__ import annotations

import heapq
import math
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from .reparto import repartir_voraz
from .utilidad import Utilidad

Adyacencia = List[List[Tuple[int, float]]]  # ady[i] = [(j, a_ij), ...]
PasoVecinos = Dict[str, Any]
INF = float("inf")
EPS = 1e-12


# ===================================================================================== grafo
def construir_adyacencia(n: int, aristas: Sequence[Tuple[int, int, float]]) -> Adyacencia:
    """Lista de adyacencia no dirigida a partir de aristas (i, j, a_ij) con índices 0..n-1. O(n + m)."""
    ady: Adyacencia = [[] for _ in range(n)]
    for i, j, a in aristas:
        if i == j:
            raise ValueError(f"arista de un nodo consigo mismo ({i}).")
        if not (a > 0):
            raise ValueError(f"el peso de la arista ({i}, {j}) debe ser > 0.")
        ady[i].append((j, float(a)))
        ady[j].append((i, float(a)))
    for lista in ady:
        lista.sort()
    return ady


def subgrafo(ady_global: Adyacencia, elegidos: Sequence[int]) -> Adyacencia:
    """Adyacencia entre los nodos elegidos, con índices locales 0..len(elegidos)-1."""
    pos = {g: loc for loc, g in enumerate(elegidos)}
    return [[(pos[j], a) for j, a in ady_global[g] if j in pos] for g in elegidos]


def _validar(
    utils: Sequence[Utilidad], B: int, ady: Adyacencia, gamma: float, caps: Optional[Sequence[int]]
) -> List[float]:
    if B < 0:
        raise ValueError("El presupuesto B debe ser >= 0.")
    if not (gamma >= 0) or math.isinf(gamma):
        raise ValueError("gamma debe ser un número >= 0 (el signo lo da el caso: aditivo o competencia).")
    if len(ady) != len(utils):
        raise ValueError("la adyacencia debe tener una lista por nodo.")
    if caps is not None and len(caps) != len(utils):
        raise ValueError("se espera un tope por nodo.")
    return [INF] * len(utils) if caps is None else [float(c) for c in caps]


# ===================================================================================== caso aditivo
class ConBonoLineal(Utilidad):
    """v(x) = u(x) + b x con b >= 0: la utilidad del nodo más lo que su presupuesto aporta a los
    vecinos en el caso aditivo (b = gamma s_i). Cóncava y creciente si u lo es."""

    def __init__(self, u: Utilidad, b: float) -> None:
        if b < 0:
            raise ValueError("el bono lineal debe ser >= 0.")
        self.u, self.b = u, b

    def valor(self, x: float) -> float:
        return self.u.valor(x) + self.b * x

    def marginal(self, x: int) -> float:
        return self.u.marginal(x) + self.b


class ConBono(Utilidad):
    """v(x) = u(x) + b (h(x) - h(0)) con b >= 0 y h cóncava y creciente: el caso aditivo cuando el
    efecto sobre cada vecino es h(x_i) en lugar de x_i (formato de los datos de prueba de la segunda
    entrega, campo ``h``). Es suma de cóncavas crecientes, así que sigue siendo cóncava y creciente."""

    def __init__(self, u: Utilidad, b: float, h: Utilidad) -> None:
        if b < 0:
            raise ValueError("el bono debe ser >= 0.")
        self.u, self.b, self.h = u, b, h

    def valor(self, x: float) -> float:
        return self.u.valor(x) + self.b * (self.h.valor(x) - self.h.valor(0))

    def marginal(self, x: int) -> float:
        return self.u.marginal(x) + self.b * self.h.marginal(x)


def _efecto(h: Optional[Utilidad], x: float) -> float:
    """Lo que x unidades de un nodo le suman a cada vecino (antes de gamma y del peso): x, o
    h(x) - h(0) si se da h."""
    return x if h is None else h.valor(x) - h.valor(0)


def grado_ponderado(ady: Adyacencia) -> List[float]:
    """s_i = suma de los pesos de las aristas de i. O(n + m)."""
    return [sum(a for _, a in lista) for lista in ady]


def utilidad_aditiva(
    utils: Sequence[Utilidad], x: Sequence[int], ady: Adyacencia, gamma: float, h: Optional[Utilidad] = None
) -> float:
    """U_ad(x) calculada con la definición del modelo (cada nodo j suma su utilidad y lo que le
    llega de sus vecinos, gamma a_ij x_i, o gamma a_ij h(x_i) si se da h), no con la forma
    reagrupada. O(n + m)."""
    total = 0.0
    for j, u in enumerate(utils):
        total += u.valor(x[j]) - u.valor(0) + gamma * sum(a * _efecto(h, x[i]) for i, a in ady[j])
    return total


def repartir_aditivo_voraz(
    utils: Sequence[Utilidad],
    B: int,
    ady: Adyacencia,
    gamma: float,
    caps: Optional[Sequence[int]] = None,
    traza: Optional[List[Tuple[int, int, float, int]]] = None,
    h: Optional[Utilidad] = None,
) -> Tuple[List[int], float, List[float]]:
    """Voraz de la Parte 1 sobre U_ad: cada unidad al nodo de mayor ganancia
    [u_i(x_i + 1) - u_i(x_i)] + gamma s_i. Es exactamente ``repartir_voraz`` con v_i = u_i + gamma s_i x.
    Con ``h`` (cóncava y creciente) el efecto sobre cada vecino es h(x_i) y la ganancia es
    [u_i(x_i + 1) - u_i(x_i)] + gamma s_i [h(x_i + 1) - h(x_i)]: sigue siendo separable y cóncava.

    Óptimo (Informe, Sección 8, teorema del caso aditivo): U_ad = suma_i v_i(x_i) con v_i cóncava y
    creciente.
    Costo: O(n + m) para los s_i y O(n + B log n) para el voraz.

    Returns:
        ``(x, U_ad(x), s)``.
    """
    _validar(utils, B, ady, gamma, caps)
    s = grado_ponderado(ady)
    v: List[Utilidad] = [
        ConBonoLineal(u, gamma * si) if h is None else ConBono(u, gamma * si, h) for u, si in zip(utils, s)
    ]
    x, total = repartir_voraz(v, B, caps, traza)
    return x, total, s


# ===================================================================================== caso de competencia
def presupuesto_efectivo_competencia(x: Sequence[int], ady: Adyacencia, gamma: float) -> List[float]:
    """y_j = max(0, x_j - gamma * suma_i a_ij x_i). O(n + m)."""
    return [max(0.0, x[j] - gamma * sum(a * x[i] for i, a in ady[j])) for j in range(len(x))]


def utilidad_competencia(
    utils: Sequence[Utilidad], x: Sequence[int], ady: Adyacencia, gamma: float
) -> Tuple[float, List[float]]:
    """U_co(x) = suma_j [u_j(y_j) - u_j(0)], calculada desde cero. Devuelve (U, y). O(n + m)."""
    y = presupuesto_efectivo_competencia(x, ady, gamma)
    return sum(u.valor(yj) - u.valor(0) for u, yj in zip(utils, y)), y


def _ganancia_co(
    i: int, utils: Sequence[Utilidad], z: Sequence[float], ady: Adyacencia, gamma: float
) -> Tuple[float, float, float]:
    """Cambio de U_co al dar una unidad más al nodo i: (total, propio, de los vecinos <= 0).

    z son los presupuestos efectivos sin recortar. O(1 + grado(i))."""
    propio = utils[i].valor(max(0.0, z[i] + 1.0)) - utils[i].valor(max(0.0, z[i]))
    vecinos = 0.0
    for j, a in ady[i]:
        vecinos += utils[j].valor(max(0.0, z[j] - gamma * a)) - utils[j].valor(max(0.0, z[j]))
    return propio + vecinos, propio, vecinos


def _aplicar_co(i: int, x: List[int], z: List[float], ady: Adyacencia, gamma: float) -> None:
    """Da una unidad al nodo i y actualiza los presupuestos efectivos afectados. O(1 + grado(i))."""
    x[i] += 1
    z[i] += 1.0
    for j, a in ady[i]:
        z[j] -= gamma * a


def _distancia_dos(i: int, ady: Adyacencia) -> List[int]:
    """Nodos a distancia <= 2 de i (incluido i): los únicos cuya ganancia cambia al dar una unidad a i."""
    vistos: Set[int] = {i}
    for j, _ in ady[i]:
        vistos.add(j)
        for m, _ in ady[j]:
            vistos.add(m)
    return sorted(vistos)


def repartir_competencia_voraz(
    utils: Sequence[Utilidad],
    B: int,
    ady: Adyacencia,
    gamma: float,
    caps: Optional[Sequence[int]] = None,
    traza: Optional[List[PasoVecinos]] = None,
) -> Tuple[List[int], float, Dict[str, int]]:
    """Voraz de la Parte 1 aplicado a U_co, con montículo y actualización a distancia 2.

    Cada unidad va al nodo cuya unidad extra más aumenta U_co: su ganancia propia más el cambio
    (<= 0) de sus vecinos. Si ninguna unidad aumenta U_co, se detiene (sobra presupuesto). Montículo
    de máximos con (-ganancia, nodo, versión): al dar una unidad a i se incrementa la versión de cada
    nodo a distancia <= 2 y se reinserta con su ganancia nueva; una entrada vieja se descarta al
    llegar a la cima. Empates: el menor índice.

    Returns:
        ``(x, U_co(x), info)``; ``info`` cuenta las ganancias recalculadas y las inserciones.
    """
    tope = _validar(utils, B, ady, gamma, caps)
    n = len(utils)
    x = [0] * n
    z = [0.0] * n
    version = [0] * n
    partes: Dict[int, Tuple[float, float]] = {}
    heap: List[Tuple[float, int, int]] = []
    recalculos = 0
    for i in range(n):
        if tope[i] > 0:
            g, p, v = _ganancia_co(i, utils, z, ady, gamma)
            recalculos += 1
            partes[i] = (p, v)
            heap.append((-g, i, 0))
    heapq.heapify(heap)  # O(n)
    inserciones = len(heap)
    total = 0.0
    paso = 0
    while paso < B:
        while heap and (heap[0][2] != version[heap[0][1]] or x[heap[0][1]] >= tope[heap[0][1]]):
            heapq.heappop(heap)  # entrada vieja o nodo en su tope
        if not heap:
            break
        g, i = -heap[0][0], heap[0][1]
        if g <= EPS:  # ninguna unidad aumenta U_co
            break
        heapq.heappop(heap)
        paso += 1
        propio, a_vecinos = partes[i]
        _aplicar_co(i, x, z, ady, gamma)
        total += g
        if traza is not None:
            traza.append(
                {
                    "unidad": paso,
                    "nodo": i,
                    "ganancia": g,
                    "propia": propio,
                    "vecinos": a_vecinos,
                    "unidades_del_nodo": x[i],
                }
            )
        for m in _distancia_dos(i, ady):  # O(d^2) nodos, O(d) cada uno
            version[m] += 1
            if x[m] < tope[m]:
                gm, pm, vm = _ganancia_co(m, utils, z, ady, gamma)
                recalculos += 1
                partes[m] = (pm, vm)
                heapq.heappush(heap, (-gm, m, version[m]))
                inserciones += 1
    return x, total, {"recalculos": recalculos, "inserciones": inserciones}


def repartir_competencia_ingenuo(
    utils: Sequence[Utilidad],
    B: int,
    ady: Adyacencia,
    gamma: float,
    caps: Optional[Sequence[int]] = None,
) -> Tuple[List[int], float, int]:
    """Mismo voraz, recalculando las n ganancias en cada paso (control). Theta(B (n + 2m)).

    Returns:
        ``(x, U_co(x), evaluaciones)``.
    """
    tope = _validar(utils, B, ady, gamma, caps)
    n = len(utils)
    x = [0] * n
    z = [0.0] * n
    total = 0.0
    evaluaciones = 0
    for _ in range(B):
        mejor, mejor_g = -1, -INF
        for i in range(n):
            if x[i] >= tope[i]:
                continue
            g = _ganancia_co(i, utils, z, ady, gamma)[0]
            evaluaciones += 1
            if g > mejor_g:  # '>' estricto: en empate se queda el menor índice
                mejor, mejor_g = i, g
        if mejor < 0 or mejor_g <= EPS:
            break
        _aplicar_co(mejor, x, z, ady, gamma)
        total += mejor_g
    return x, total, evaluaciones


def conjunto_independiente_voraz(
    utils: Sequence[Utilidad], B: int, ady: Adyacencia, caps: Optional[Sequence[int]] = None
) -> Tuple[List[int], List[float]]:
    """Conjunto independiente maximal elegido de forma voraz por potencial.

    Potencial p_i = u_i(min(B, c_i)) - u_i(0): lo que rendiría el nodo con todo el presupuesto que
    puede recibir. Se recorren los nodos de mayor a menor potencial (empate: menor índice) y se toma
    cada uno que no sea vecino de uno ya tomado. O(n log n + m).

    Returns:
        ``(I, potenciales)`` con I en el orden en que se tomaron.
    """
    n = len(utils)
    tope = [B if caps is None else min(B, caps[i]) for i in range(n)]
    pot = [utils[i].valor(tope[i]) - utils[i].valor(0) for i in range(n)]
    orden = sorted(range(n), key=lambda i: (-pot[i], i))
    bloqueado = [False] * n
    indep: List[int] = []
    for i in orden:
        if bloqueado[i] or tope[i] <= 0:
            continue
        indep.append(i)
        bloqueado[i] = True
        for j, _ in ady[i]:
            bloqueado[j] = True
    return indep, pot


def repartir_competencia_heuristica(
    utils: Sequence[Utilidad],
    B: int,
    ady: Adyacencia,
    gamma: float,
    caps: Optional[Sequence[int]] = None,
) -> Tuple[List[int], float, Dict[str, Any]]:
    """Heurística propuesta: el mejor de tres repartos, cada uno bueno en un régimen de gamma.

    1. Voraz de la Parte 1 sobre U_co (``repartir_competencia_voraz``): decide unidad por unidad
       teniendo en cuenta la competencia.
    2. Reparto base: el voraz de la Parte 1 que ignora el grafo, evaluado en U_co. Con gamma pequeño
       las curvas casi no se mueven y este reparto es casi óptimo; el voraz de (1), en cambio, puede
       dejar fuera a un nodo muy conectado por una penalización pequeña.
    3. Conjunto independiente I (``conjunto_independiente_voraz``) y reparto de B entre sus nodos con
       el voraz de la Parte 1. Fuera de I nadie recibe y dentro de I no hay aristas, así que ningún
       elegido pierde presupuesto efectivo: U_co de ese reparto es suma_{i en I} [u_i(x_i) - u_i(0)],
       y el voraz lo maximiza (Parte 1). Es el régimen de gamma grande: con gamma >= 1 dar a dos
       vecinos nunca sirve.
    Se devuelve el de mayor U_co; en un empate gana el primero de la lista (voraz, base, independiente).

    Garantía (Informe, Sección 8, garantía de la heurística): U_co(heurística) >= max_i p_i >=
    OPT / min(n, B), con p_i el potencial del nodo. Costo: el del voraz más O(n log n + m + B log n).

    Returns:
        ``(x, U_co(x), info)``; ``info`` trae los tres candidatos y cuál ganó.
    """
    _validar(utils, B, ady, gamma, caps)
    n = len(utils)
    x_v, U_v, info_v = repartir_competencia_voraz(utils, B, ady, gamma, caps)
    x_b, _ = repartir_voraz(utils, B, caps)
    U_b, _ = utilidad_competencia(utils, x_b, ady, gamma)
    indep, pot = conjunto_independiente_voraz(utils, B, ady, caps)
    sub_caps = None if caps is None else [caps[i] for i in indep]
    xs_I, _ = repartir_voraz([utils[i] for i in indep], B, sub_caps)
    x_I = [0] * n
    for i, xi in zip(indep, xs_I):
        x_I[i] = xi
    U_I, _ = utilidad_competencia(utils, x_I, ady, gamma)
    candidatos = [("voraz", x_v, U_v), ("reparto base", x_b, U_b), ("conjunto independiente", x_I, U_I)]
    eleccion, x, U = candidatos[0]
    for nombre, xc, Uc in candidatos[1:]:
        if Uc > U + 1e-9 * max(1.0, abs(U)):  # estrictamente mejor: un empate no cambia la elección
            eleccion, x, U = nombre, xc, Uc
    info: Dict[str, Any] = {
        "voraz": {"x": x_v, "U": U_v, **info_v},
        "reparto_base": {"x": x_b, "U": U_b},
        "conjunto_independiente": {"I": indep, "x": x_I, "U": U_I},
        "potenciales": pot,
        "eleccion": eleccion,
    }
    return x, U, info


def numero_repartos_hasta(B: int, n: int) -> int:
    """Repartos de a lo sumo B unidades enteras entre n nodos: C(B + n, n)."""
    return math.comb(B + n, n)


def repartir_competencia_exacto(
    utils: Sequence[Utilidad],
    B: int,
    ady: Adyacencia,
    gamma: float,
    caps: Optional[Sequence[int]] = None,
) -> Tuple[List[int], float, int]:
    """Óptimo exacto por enumeración de todos los repartos con suma <= B (y x_i <= c_i).

    Como U_co no es monótona, no basta con los repartos que usan todo el presupuesto. Sin topes hay
    C(B + n, n) hojas, cada una evaluada desde cero en O(n + m):
    T = Theta(C(B + n, n) (n + m)). Empates: el primero encontrado (orden lexicográfico decreciente).

    Returns:
        ``(x*, U_co(x*), hojas)``.
    """
    tope = _validar(utils, B, ady, gamma, caps)
    n = len(utils)
    if n == 0:
        return [], 0.0, 1
    cap = [int(min(t, B)) for t in tope]
    x = [0] * n
    mejor: Dict[str, Any] = {"U": -INF, "x": [0] * n}
    hojas = 0

    def recorrer(i: int, resto: int) -> None:
        nonlocal hojas
        if i == n:
            hojas += 1
            U, _ = utilidad_competencia(utils, x, ady, gamma)
            if U > mejor["U"] + 1e-12:
                mejor["U"], mejor["x"] = U, list(x)
            return
        for v in range(min(resto, cap[i]), -1, -1):
            x[i] = v
            recorrer(i + 1, resto - v)
        x[i] = 0

    recorrer(0, B)
    return mejor["x"], mejor["U"], hojas
