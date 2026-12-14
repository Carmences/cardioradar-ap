"""Nivel 1: ¿el motor calcula lo que dicen las fuentes?"""
from __future__ import annotations

from ..adaptadores import kaggle
from ..modelos import renal, score2
from .metricas import kappa

# Ejemplos publicados en el artículo original de SCORE2 (Eur Heart J 2021, recuadro de cálculo):
# persona de 50 años, fumadora, PAS 140 mmHg, colesterol total 5,5 mmol/L, HDL 1,3 mmol/L.
EJEMPLOS_SCORE2 = [("H", "baja", 5.9), ("H", "muy alta", 14.0), ("M", "baja", 4.2), ("M", "muy alta", 13.7)]


def ejemplos_publicados() -> list[dict]:
    out = []
    for sexo, region, esperado in EJEMPLOS_SCORE2:
        obtenido = score2.score2(50, sexo, True, 140, 5.5 * 38.67, 1.3 * 38.67, region)
        out.append({"caso": f"SCORE2 · {'hombre' if sexo == 'H' else 'mujer'} · región de riesgo {region}",
                    "esperado": esperado, "obtenido": obtenido, "ok": abs(obtenido - esperado) < 0.05})
    return out


def coherencia_modelos() -> list[dict]:
    """Propiedades que cualquier implementación correcta debe cumplir."""
    def creciente(f, valores):
        r = [f(v) for v in valores]
        return all(a <= b for a, b in zip(r, r[1:]))
    pruebas = {
        "SCORE2 crece con la edad": creciente(lambda e: score2.score2(e, "H", False, 130, 200, 50, "baja"), range(40, 70, 5)),
        "SCORE2 crece con la PAS": creciente(lambda x: score2.score2(55, "M", False, x, 200, 50, "baja"), range(100, 200, 10)),
        "SCORE2 crece con el colesterol total": creciente(lambda x: score2.score2(55, "H", False, 130, x, 50, "baja"), range(150, 320, 20)),
        "SCORE2 baja con el HDL": creciente(lambda x: -score2.score2(55, "H", False, 130, 200, x, "baja"), range(30, 90, 10)),
        "Fumar aumenta SCORE2 en ambos sexos": all(
            score2.score2(55, s, True, 130, 200, 50, "baja") > score2.score2(55, s, False, 130, 200, 50, "baja") for s in "HM"),
        "SCORE2-OP crece con la PAS": creciente(lambda x: score2.score2_op(75, "M", False, x, 200, 50, False, "baja"), range(110, 190, 10)),
        "La diabetes aumenta SCORE2-OP": score2.score2_op(75, "H", False, 140, 200, 50, True, "baja")
                                         > score2.score2_op(75, "H", False, 140, 200, 50, False, "baja"),
        "SCORE2-Diabetes crece con la HbA1c": creciente(
            lambda x: score2.score2_diabetes(60, "H", False, 135, 200, 50, 50, x, 80, "baja"), (6.0, 7.0, 8.0, 9.0, 10.0)),
        "SCORE2-Diabetes crece al bajar el FGe": creciente(
            lambda x: score2.score2_diabetes(60, "M", False, 135, 200, 50, 50, 7.0, x, "baja"), (90, 75, 60, 45, 30)),
        "Diagnóstico de diabetes más antiguo, más riesgo": creciente(
            lambda x: -score2.score2_diabetes(60, "H", False, 135, 200, 50, x, 7.0, 80, "baja"), (40, 45, 50, 55, 60)),
        "Las cuatro regiones ordenan el riesgo": creciente(
            lambda r: score2.score2(55, "H", True, 140, 220, 45, r), ("baja", "moderada", "alta", "muy alta")),
        "CKD-EPI baja al subir la creatinina": creciente(lambda x: -renal.ckd_epi_2009(x, 60, "H"), (0.6, 0.9, 1.2, 1.8, 3.0)),
    }
    return [{"propiedad": k, "ok": bool(v)} for k, v in pruebas.items()]


_RIESGO = {"Low": "bajo", "Moderate": "moderado", "High": "alto", "Very High": "muy alto"}


def concordancia_kdigo(ruta) -> dict:
    """Clasificación KDIGO del motor frente a la que traen 25.800 filas etiquetadas."""
    filas = kaggle.kdigo_filas(ruta)
    g = [(renal.categoria_g(f["fge"]), f["g"]) for f in filas]
    a = [(renal.categoria_a(f["uacr"]), f["a"]) for f in filas]
    r = [(renal.riesgo_kdigo(f["fge"], f["uacr"]), _RIESGO.get(f["riesgo"], f["riesgo"])) for f in filas]
    # El conjunto no distingue G3a de G3b en todas sus versiones: se compara tal cual viene
    acuerdo = lambda pares: sum(x == y for x, y in pares) / len(pares)
    discrepancias = [(f["fge"], f["uacr"], x, y) for f, (x, y) in zip(filas, r) if x != y]
    return {"n": len(filas), "acuerdo_g": acuerdo(g), "acuerdo_a": acuerdo(a), "acuerdo_riesgo": acuerdo(r),
            "kappa_riesgo": kappa([x for x, _ in r], [y for _, y in r]),
            "discrepancias": len(discrepancias), "ejemplos": discrepancias[:5],
            "categorias_g_en_datos": sorted({y for _, y in g})}
