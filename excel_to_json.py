#!/usr/bin/env python3
"""
Genera data.json para el dashboard a partir de labs_rotondi.xlsx
Uso: python excel_to_json.py labs_rotondi.xlsx data.json
"""
import sys, json, math
from datetime import datetime
import pandas as pd

def clean(v):
    if v is None: return None
    if isinstance(v, float) and math.isnan(v): return None
    return v

def main(xlsx_path, out_path):
    datos = pd.read_excel(xlsx_path, sheet_name="Datos")
    catalogo = pd.read_excel(xlsx_path, sheet_name="Catálogo")
    labs = pd.read_excel(xlsx_path, sheet_name="Labs")

    # Metadata de labs por fecha
    lab_meta = {}
    for _, r in labs.iterrows():
        fecha = pd.to_datetime(r["Fecha"]).strftime("%Y-%m-%d")
        lab_meta[fecha] = {"laboratorio": clean(r["Laboratorio"]),
                           "medico": clean(r["Médico"])}

    # Catálogo ordenado
    cat = {}
    cat_order = []
    for _, r in catalogo.sort_values("Orden").iterrows():
        aid = r["analito_id"]
        cat[aid] = {
            "id": aid,
            "nombre": clean(r["Analito"]),
            "unidad": clean(r["Unidad"]),
            "categoria": clean(r["Categoría"]),
            "ref_min": clean(r["Ref_Min"]),
            "ref_max": clean(r["Ref_Max"]),
            "orden": int(r["Orden"]),
        }
        cat_order.append(aid)

    # Series por analito
    series = {}
    for _, r in datos.iterrows():
        aid = r["analito_id"]
        val = clean(r["Valor"])
        if val is None: continue
        fecha = pd.to_datetime(r["Fecha"]).strftime("%Y-%m-%d")
        series.setdefault(aid, []).append({
            "fecha": fecha,
            "valor": round(float(val), 2),
            "estado": clean(r["Fuera_Rango"]) or "OK",
            "lab": lab_meta.get(fecha, {}).get("laboratorio", ""),
        })
    for aid in series:
        series[aid].sort(key=lambda x: x["fecha"])

    # Armar estructura final: analitos con su serie, agrupados por categoría
    analitos = []
    for aid in cat_order:
        if aid not in series:  # sin mediciones
            continue
        info = cat[aid].copy()
        pts = series[aid]
        ultimo = pts[-1]
        info["serie"] = pts
        info["ultimo_valor"] = ultimo["valor"]
        info["ultimo_estado"] = ultimo["estado"]
        info["ultima_fecha"] = ultimo["fecha"]
        info["n_mediciones"] = len(pts)
        # tendencia simple: comparar último vs anterior
        if len(pts) >= 2:
            delta = pts[-1]["valor"] - pts[-2]["valor"]
            info["delta"] = round(delta, 2)
        else:
            info["delta"] = None
        analitos.append(info)

    # Orden de categorías
    cat_seen = []
    for a in analitos:
        if a["categoria"] not in cat_seen:
            cat_seen.append(a["categoria"])

    out = {
        "paciente": "Damián Rotondi",
        "generado": datetime.now().strftime("%Y-%m-%d"),
        "n_estudios": len(lab_meta),
        "n_analitos": len(analitos),
        "rango_fechas": [min(lab_meta), max(lab_meta)],
        "categorias": cat_seen,
        "labs": lab_meta,
        "analitos": analitos,
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    print(f"OK -> {out_path}")
    print(f"  {len(analitos)} analitos con datos")
    print(f"  {len(cat_seen)} categorías: {', '.join(cat_seen)}")
    print(f"  {len(lab_meta)} estudios, {out['rango_fechas'][0]} a {out['rango_fechas'][1]}")

if __name__ == "__main__":
    xlsx = sys.argv[1] if len(sys.argv) > 1 else "labs_rotondi.xlsx"
    out = sys.argv[2] if len(sys.argv) > 2 else "data.json"
    main(xlsx, out)
