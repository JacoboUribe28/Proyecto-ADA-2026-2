#!/usr/bin/env python3
"""Proyecto ADA 2026-2 — ejecuta la solución base y las tres variantes sobre uno o varios casos.

Uso (desde la raíz del proyecto):
    python src/ejecutar_casos.py                                   # todos los .json de casos/
    python src/ejecutar_casos.py --casos casos/ejemplos            # otra carpeta
    python src/ejecutar_casos.py --casos mi_caso.json --salida resultados_prueba
    python src/ejecutar_casos.py --utilidad raiz                   # otra forma de u_i
    python src/ejecutar_casos.py --variantes costos vecinos        # solo algunas variantes
    python src/ejecutar_casos.py --variantes ninguna               # solo la solución base
    python src/ejecutar_casos.py --sin-coeficientes                # sin el modelo de comparación
    python src/ejecutar_casos.py --casos casos/control --salida resultados/control   # casos de control

Los datos de prueba de la segunda entrega (formato de la profesora, casos/segunda_entrega/) se
ejecutan con src/segunda_entrega.py.

Por cada caso crea resultados/<caso>/ con la solución base: salida.json (resultado, tiempo y
verificación), traza.json y traza.md (selección, ganancias marginales, reparto y restricciones) y las
mismas trazas en CSV. Cada variante va en su subcarpeta: variante_costos/, variante_rondas/ y
variante_vecinos/, con los mismos tipos de archivo. En modelo_coeficientes/ queda la comparación con la
utilidad conjunta que usa solo los coeficientes (F = mejor utilidad del reparto del grupo). Un caso de
control (casos/control/) declara en "variantes" las piezas que le corresponden y en "control_esperado"
los números que debe reproducir; la verificación de cada pieza los compara. Al final,
resultados/resumen.md y resumen.csv. Un caso inválido se informa y no detiene a los demás. Código de
salida: 0 si todo cumple, 1 si no.
"""

import argparse
import csv
import glob
import json
import os
import platform
import sys

from red import AUTOR, CODIGO, PROYECTO, __version__
from red.conjunta import escribir_coeficientes, resolver_coeficientes
from red.io_casos import cargar_caso
from red.pipeline import resolver
from red.reporte import resumen_md, traza_md
from red.reporte_variantes import escribir_costos, escribir_rondas, escribir_vecinos
from red.segunda_entrega import es_formato_segunda_entrega
from red.utilidad import TIPOS_COEFICIENTE
from red.variantes import resolver_costos, resolver_rondas, resolver_vecinos

VARIANTES = {  # nombre: (resolver, escritor, carpeta)
    "costos": (resolver_costos, escribir_costos, "variante_costos"),
    "rondas": (resolver_rondas, escribir_rondas, "variante_rondas"),
    "vecinos": (resolver_vecinos, escribir_vecinos, "variante_vecinos"),
}

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # raíz del proyecto


def _json_o_nada(ruta):
    """El JSON del archivo, o None si no se puede leer (solo para dar un mejor mensaje de error)."""
    try:
        with open(ruta, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def escribir_caso(carpeta, caso, res, t_sel, t_rep):
    """Escribe salida.json, traza.json, traza.md y las dos trazas CSV del caso (nodos por su id)."""
    os.makedirs(carpeta, exist_ok=True)
    ids = caso["ids"]
    with open(os.path.join(carpeta, "salida.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(carpeta, "traza.json"), "w", encoding="utf-8") as fh:
        json.dump(traza_json(caso, res, t_sel, t_rep), fh, indent=2, ensure_ascii=False)
    with open(os.path.join(carpeta, "traza.md"), "w", encoding="utf-8") as fh:
        fh.write(traza_md(caso, res, t_sel, t_rep))
    with open(os.path.join(carpeta, "traza_seleccion.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["paso", "nodo", "ganancia_marginal", "f_acumulada", "categorias_nuevas"])
        for t in t_sel:
            nuevas = [caso["universo"][j] for j in range(t["nuevas"].bit_length()) if t["nuevas"] >> j & 1]
            w.writerow([t["paso"], ids[t["nodo"]], t["ganancia"], t["acumulado"], " ".join(nuevas)])
    with open(os.path.join(carpeta, "traza_reparto.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["unidad", "nodo", "ganancia_marginal", "unidades_del_nodo"])
        w.writerows([(p, ids[i], f"{g:.10f}", xv) for (p, i, g, xv) in t_rep])


def traza_json(caso, res, t_sel, t_rep):
    """Traza completa en formato máquina: selección (con la ganancia de todos los candidatos en cada
    paso), reparto unidad por unidad y verificación de restricciones. Nodos por su id."""
    ids = caso["ids"]

    def categorias(mask):
        return [caso["universo"][j] for j in range(mask.bit_length()) if mask >> j & 1]

    return {
        "version": res["version_codigo"], "caso": caso["nombre"],
        "seleccion": [{"paso": t["paso"], "elegido": ids[t["nodo"]], "ganancia": t["ganancia"],
                       "categorias_nuevas": categorias(t["nuevas"]), "f_acumulada": t["acumulado"],
                       "ganancias_candidatos": {str(ids[j]): g for j, g in t["candidatos"].items()}}
                      for t in t_sel],
        "reparto": [{"unidad": p, "nodo": ids[i], "ganancia": g, "unidades_del_nodo": xv}
                    for (p, i, g, xv) in t_rep],
        "verificacion": res["verificacion"],
    }


def fila_resumen(res):
    so = res.get("seleccion_optima")
    return {
        "caso": res["nombre"], "N": res["N"], "k": res["k"], "B": res["B"],
        "f_voraz": res["f_voraz"], "f_optimo": so["f_opt"] if so else "",
        "razon_vs_optimo": f"{so['razon_voraz_opt']:.4f}" if so else "",
        "utilidad_total": f"{res['utilidad_total']:.6f}",
        "t_seleccion_s": f"{res['tiempo_seleccion_s']:.6f}", "t_reparto_s": f"{res['tiempo_reparto_s']:.6f}",
        "t_total_s": f"{res['tiempo_total_s']:.6f}", "restricciones_ok": res["restricciones_ok"],
    }


def _corto(items, maximo=10):
    """Lista legible para el resumen: los primeros ``maximo`` elementos y cuántos hay en total."""
    items = list(map(str, items))
    return " ".join(items) if len(items) <= maximo else " ".join(items[:maximo]) + f" … ({len(items)} nodos)"


def _conj(nodos):
    """{N1, N3}: un subconjunto para la línea de resumen."""
    return "{" + ", ".join(str(n) for n in nodos) + "}"


def _rep(reparto):
    """(A=0, B=2): un reparto para la línea de resumen."""
    return "(" + ", ".join(f"{n}={x}" for n, x in reparto.items()) + ")"


def _rondas(pol):
    """Los elegidos de cada ronda, en orden: {R1, R3} -> {R1, R2} -> ..."""
    return " -> ".join(_conj(r["seleccion"]) for r in pol["rondas"])


def fila_variante(nombre, res):
    """Fila del resumen para una variante: lo esencial de cada una y si cumple."""
    if nombre == "costos":
        so = res.get("seleccion_optima")
        return {"caso": res["nombre"], "variante": nombre, "decision": _corto(res["seleccion"]),
                "objetivo": f"voraz por razón {_conj(res['voraz_por_razon']['seleccion'])} "
                            f"f = {res['voraz_por_razon']['f']}; mejor individual "
                            f"{_conj([res['mejor_individual']['nodo']])} f = {res['mejor_individual']['f']}; "
                            f"se devuelve {_conj(res['seleccion'])} ({res['eleccion']}) f = {res['f']}"
                            + (f" (óptimo {so['f_opt']})" if so else "")
                            + f"; costo {res['costo_seleccion']:g} de L = {res['L']:g}; regla 1: "
                            f"{res['regla1']['probados']} intercambios que caben probados, "
                            f"{len(res['regla1']['aceptados'])} aceptados"
                            + "".join(f" (sale {a['sale']}, entra {a['entra']}: f {a['f_antes']} -> {a['f_despues']})"
                                      for a in res["regla1"]["aceptados"]),
                "utilidad": f"{res['utilidad_total']:.6f}", "t_total_s": f"{res['tiempo_total_s']:.6f}",
                "restricciones_ok": res["restricciones_ok"]}
    if nombre == "rondas":
        c = res["comparacion"]["mismas_fallas"]
        return {"caso": res["nombre"], "variante": nombre,
                "decision": f"T = {res['T']}, q = {res['q']}, B = {res['B_total']}",
                "objetivo": f"semilla {res['semilla_fallas']}; uniforme "
                            f"{_rondas(res['politicas']['uniforme'])} = {c['utilidad_uniforme']:.4f} vs concentrado "
                            f"{_rondas(res['politicas']['concentrado'])} = {c['utilidad_concentrado']:.4f}"
                            f" (gana {c['gana']}); sin gastar {c['sin_gastar_uniforme']} / "
                            f"{c['sin_gastar_concentrado']}",
                "utilidad": f"{max(c['utilidad_uniforme'], c['utilidad_concentrado']):.6f}",
                "t_total_s": f"{res['tiempo_total_s']:.6f}", "restricciones_ok": res["restricciones_ok"]}
    ad, co = res["aditivo"], res["competencia"]
    ex = co.get("optimo")
    return {"caso": res["nombre"], "variante": nombre,
            "decision": "competencia: " + _corto(f"{n}={u}" for n, u in co["heuristica"]["reparto"].items()),
            "objetivo": f"gamma = {res['gamma']}; aditivo {ad['voraz']['utilidad']:.4f}"
                        + (f" (óptimo {ad['optimo']['utilidad']:.4f})" if ad["optimo"] else "")
                        + f"; competencia voraz {_rep(co['voraz']['reparto'])} = {co['voraz']['utilidad']:.4f}, "
                          f"heurística {_rep(co['heuristica']['reparto'])} = {co['heuristica']['utilidad']:.4f}"
                        + (f", óptimo {_rep(ex['reparto'])} = {ex['utilidad']:.4f}" if ex else ""),
            "utilidad": f"{co['heuristica']['utilidad']:.6f}", "t_total_s": f"{res['tiempo_total_s']:.6f}",
            "restricciones_ok": res["restricciones_ok"]}


def fila_coeficientes(res):
    """Fila del resumen para el modelo con coeficientes, frente al modelo de cobertura."""
    o, c = res.get("optimo_dp"), res["comparacion_cobertura"]
    return {"caso": res["nombre"], "seleccion": _corto(res["seleccion"]), "F_voraz": f"{res['F_voraz']:.6f}",
            "F_optimo": f"{o['F_opt']:.4f}" if o else "", "seleccion_cobertura": _corto(c["seleccion_cobertura"]),
            "utilidad_cobertura": f"{c['utilidad_cobertura']:.6f}",
            "t_seleccion_s": f"{res['tiempo_seleccion_s']:.6f}", "restricciones_ok": res["restricciones_ok"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--casos", nargs="+", default=[os.path.join(RAIZ, "casos")],
                    help="archivos .json y/o carpetas (por defecto casos/; no entra en subcarpetas)")
    ap.add_argument("--salida", default=os.path.join(RAIZ, "resultados"), help="carpeta de resultados")
    ap.add_argument("--repeticiones", type=int, default=5, help="repeticiones para la mediana de tiempo")
    ap.add_argument("--utilidad", choices=sorted(TIPOS_COEFICIENTE),
                    help="forma de u_i para casos en formato de la profesora (por defecto log)")
    ap.add_argument("--sin-optimo", action="store_true", help="no calcular los óptimos exactos de verificación")
    ap.add_argument("--variantes", nargs="+", default=list(VARIANTES), choices=list(VARIANTES) + ["ninguna"],
                    help="variantes a ejecutar además de la solución base (por defecto, las tres)")
    ap.add_argument("--sin-coeficientes", action="store_true",
                    help="no ejecutar el modelo de comparación con coeficientes (modelo_coeficientes/)")
    a = ap.parse_args()
    variantes = [] if "ninguna" in a.variantes else [v for v in VARIANTES if v in a.variantes]
    if a.repeticiones < 1:
        sys.exit("--repeticiones debe ser >= 1")
    spec = {"tipo": a.utilidad} if a.utilidad else None

    rutas = []
    for e in a.casos:
        rutas += sorted(glob.glob(os.path.join(e, "*.json"))) if os.path.isdir(e) else [e]
    if not rutas:
        sys.exit("No se encontraron casos .json")

    print(f"{PROYECTO} v{__version__} · {AUTOR} ({CODIGO})")
    filas, filas_var, filas_coef, errores = [], [], [], []
    for ruta in rutas:
        try:
            caso = cargar_caso(ruta, spec)
        except (ValueError, KeyError, TypeError, OSError) as err:  # incluye JSON inválido
            msg = str(err)
            if es_formato_segunda_entrega(_json_o_nada(ruta)):
                msg = ("tiene el formato de los datos de prueba de la segunda entrega; "
                       f"ejecútelo con: python src/segunda_entrega.py {ruta}")
            print(f"[ERROR] {os.path.basename(ruta)}: {msg}", file=sys.stderr)
            errores.append((os.path.basename(ruta), msg))
            continue
        res, t_sel, t_rep = resolver(caso, repeticiones=a.repeticiones, verificar_optimo=not a.sin_optimo)
        carpeta = os.path.join(a.salida, caso["nombre"])
        escribir_caso(carpeta, caso, res, t_sel, t_rep)
        filas.append(fila_resumen(res))
        print(f"  {caso['nombre']}: N={res['N']} k={res['k']} B={res['B']} | f(A)={res['f_voraz']} | "
              f"utilidad={res['utilidad_total']:.4f} | {res['tiempo_total_s'] * 1e3:.3f} ms | "
              f"{'cumple' if res['restricciones_ok'] else 'NO CUMPLE'}")
        piezas = caso.get("piezas")  # un caso de control declara qué piezas le corresponden
        for nombre in [v for v in variantes if piezas is None or v in piezas]:
            resolver_v, escribir_v, sub = VARIANTES[nombre]
            res_v, trazas_v = resolver_v(caso, repeticiones=a.repeticiones, verificar_optimo=not a.sin_optimo)
            escribir_v(os.path.join(carpeta, sub), caso, res_v, trazas_v)
            fila = fila_variante(nombre, res_v)
            filas_var.append(fila)
            print(f"    variante {nombre}: {fila['objetivo']} | utilidad={float(fila['utilidad']):.4f} | "
                  f"{float(fila['t_total_s']) * 1e3:.3f} ms | {'cumple' if fila['restricciones_ok'] else 'NO CUMPLE'}")
        if not a.sin_coeficientes and (piezas is None or "coeficientes" in piezas):
            res_c, traza_c = resolver_coeficientes(caso, repeticiones=a.repeticiones,
                                                   verificar_optimo=not a.sin_optimo)
            escribir_coeficientes(os.path.join(carpeta, "modelo_coeficientes"), caso, res_c, traza_c)
            fila = fila_coeficientes(res_c)
            filas_coef.append(fila)
            print(f"    modelo con coeficientes: {fila['seleccion']} | F={res_c['F_voraz']:.4f}"
                  + (f" (óptimo {fila['F_optimo']})" if fila["F_optimo"] else "")
                  + f" | {'cumple' if fila['restricciones_ok'] else 'NO CUMPLE'}")
    if not filas:  # ningún caso válido: no se toca el resumen existente
        sys.exit(f"Ningún caso pudo ejecutarse ({len(errores)} con error).")
    entorno = f"Python {platform.python_version()}, {platform.system()}"
    with open(os.path.join(a.salida, "resumen.md"), "w", encoding="utf-8") as fh:
        fh.write(resumen_md(filas, errores, entorno, filas_var, filas_coef))
    with open(os.path.join(a.salida, "resumen.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    if filas_var:
        with open(os.path.join(a.salida, "resumen_variantes.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(filas_var[0]))
            w.writeheader()
            w.writerows(filas_var)
    if filas_coef:
        with open(os.path.join(a.salida, "resumen_coeficientes.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(filas_coef[0]))
            w.writeheader()
            w.writerows(filas_coef)
    print(f"Resultados en {a.salida}")
    if errores:
        print(f"{len(errores)} caso(s) con error; ver los mensajes [ERROR] y resumen.md", file=sys.stderr)
    todo_ok = all(f["restricciones_ok"] for f in filas + filas_var + filas_coef)
    sys.exit(0 if todo_ok and not errores else 1)


if __name__ == "__main__":
    main()
