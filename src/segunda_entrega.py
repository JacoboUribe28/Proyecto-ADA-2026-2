#!/usr/bin/env python3
"""Proyecto ADA 2026-2 — resuelve los datos de prueba de la segunda entrega (formato de la profesora).

Uso (desde la raíz del proyecto):
    python src/segunda_entrega.py                                   # casos/segunda_entrega/
    python src/segunda_entrega.py casos/segunda_entrega/g2/variante_2.json
    python src/segunda_entrega.py otra_carpeta/ --salida resultados_prueba

Acepta archivos o carpetas (se buscan los .json dentro, también en subcarpetas). Por cada archivo
imprime una línea con el resultado y escribe en <salida>/<archivo>/ salida.json (resultado, tiempo,
chequeos y traza completa) y traza.md (la traza en tablas). Variantes: costos de participación
(variante_1), rondas con fallas fijadas (variante_2) y grafo aditivo y de competencia (variante_3).
Código de salida: 0 si todos los chequeos pasan, 1 si no.
"""

import argparse
import glob
import json
import os
import sys
import time

from red import __version__
from red.segunda_entrega import a_markdown, es_formato_segunda_entrega, resolver, resumen_linea, verificar

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def archivos(rutas):
    out = []
    for r in rutas:
        if os.path.isdir(r):
            out += sorted(glob.glob(os.path.join(r, "**", "*.json"), recursive=True))
        else:
            out.append(r)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rutas", nargs="*", default=[os.path.join(RAIZ, "casos", "segunda_entrega")])
    ap.add_argument("--salida", default=os.path.join(RAIZ, "resultados", "segunda_entrega"))
    a = ap.parse_args()
    todo_ok = True
    lista = archivos(a.rutas)
    if not lista:
        print("No se encontraron archivos .json.")
        return 1
    for ruta in lista:
        nombre = os.path.splitext(os.path.basename(ruta))[0]
        padre = os.path.basename(os.path.dirname(os.path.abspath(ruta)))
        etiqueta = f"{padre}_{nombre}" if padre.lower().startswith("g") and len(padre) <= 3 else nombre
        try:
            with open(ruta, encoding="utf-8") as fh:
                d = json.load(fh)
            if not es_formato_segunda_entrega(d):
                print(f"{etiqueta}: no tiene el formato de la segunda entrega (se omite).")
                continue
            t0 = time.perf_counter()
            res = resolver(d)
            ms = (time.perf_counter() - t0) * 1000
        except (ValueError, KeyError, TypeError) as e:
            print(f"{etiqueta}: ENTRADA INVÁLIDA: {e}")
            todo_ok = False
            continue
        chequeos = verificar(res)
        ok = all(v for _, v in chequeos)
        todo_ok &= ok
        carpeta = os.path.join(a.salida, etiqueta)
        os.makedirs(carpeta, exist_ok=True)
        with open(os.path.join(carpeta, "salida.json"), "w", encoding="utf-8") as fh:
            json.dump({"version": __version__, "archivo": os.path.relpath(ruta, RAIZ), "tiempo_ms": ms,
                       "chequeos": [{"chequeo": c, "cumple": v} for c, v in chequeos], "resultado": res},
                      fh, indent=2, ensure_ascii=False)
        md = a_markdown(etiqueta, res)
        md += "\n## Chequeos\n\n" + "\n".join(f"- {'cumple' if v else 'NO CUMPLE'}: {c}" for c, v in chequeos)
        md += f"\n\nTiempo: {ms:.3f} ms. Versión {__version__}.\n"
        with open(os.path.join(carpeta, "traza.md"), "w", encoding="utf-8") as fh:
            fh.write(md)
        print(f"{resumen_linea(etiqueta, res)}  [{sum(v for _, v in chequeos)}/{len(chequeos)} chequeos]")
    return 0 if todo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
