"""Conjuntos públicos usados para contrastar el motor (ver docs/VALIDACION.md).

Son datos sintéticos publicados en Kaggle: sirven para verificar el motor y comprobar su
comportamiento con datos ajenos, no para validarlo clínicamente.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

from ..dominio import Paciente

SIN_FARMACOS_NI_ENTREVISTA = {"meds", "entrevista", "fecha_ecg"}
# Urine_Albumin llega como categoría: se usa un valor representativo de cada tramo KDIGO
ALBUMINA_CATEGORICA = {"Normal": 10.0, "Trace": 25.0, "Moderate": 100.0, "Severe": 500.0}
BASE = date(2025, 1, 1)


def _filas(ruta) -> list[dict]:
    with open(Path(ruta), newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def ehr_longitudinal(ruta, hasta_mes: int = 18) -> tuple[list[Paciente], dict[str, dict]]:
    """Chronic Disease EHR: 1.750 pacientes renales con visitas a 0, 6, 12 y 18 meses.

    Devuelve los pacientes construidos solo con las visitas hasta ``hasta_mes`` y, aparte,
    lo que ocurre después (para evaluar si las señales del motor se anticipan).
    """
    por_paciente = defaultdict(list)
    for f in _filas(ruta):
        por_paciente[f["Patient_ID"]].append(f)
    pacientes, futuro = [], {}
    campos = {"pas": "Systolic_BP_mmHg", "pad": "Diastolic_BP_mmHg", "imc": "Body_Mass_Index",
              "ct": "Total_Cholesterol_mg_dL", "hdl": "HDL_Cholesterol_mg_dL", "ldl": "LDL_Cholesterol_mg_dL",
              "tg": "Triglycerides_mg_dL", "hba1c": "HbA1c_Percent", "fge": "Estimated_GFR",
              "creatinina": "Creatinine_mg_dL", "uacr": "Urine_Albumin_Creatinine_Ratio",
              "k": "Serum_Potassium_mmol_L", "glucosa": "Fasting_Glucose_mg_dL", "pcr_us": "C_Reactive_Protein_mg_L"}
    for pid, visitas in por_paciente.items():
        visitas.sort(key=lambda v: int(v["Months_From_Baseline"]))
        vistas = [v for v in visitas if int(v["Months_From_Baseline"]) <= hasta_mes]
        u = vistas[-1]
        p = Paciente(id=pid, edad=int(float(u["Age"])), sexo="H" if u["Sex"] == "Male" else "M",
                     dm2=u["Diabetes_Status"] == "Yes", hta=u["Hypertension_Status"] == "Yes", erc_dx=True,
                     ecva=u["Cardiovascular_History"] == "Yes", fumador=u["Smoking_Status"] == "Current",
                     no_disponible=set(SIN_FARMACOS_NI_ENTREVISTA))
        for v in vistas:
            f = BASE + timedelta(days=round(int(v["Months_From_Baseline"]) * 30.44))
            for marcador, col in campos.items():
                p.series.setdefault(marcador, []).append((f, float(v[col])))
        pacientes.append(p)
        futuro[pid] = {"fge_ultimo_visto": float(u["Estimated_GFR"]),
                       "fge_final": float(visitas[-1]["Estimated_GFR"]),
                       "etiqueta_final": visitas[-1]["target_disease_progression"],
                       "etiqueta_vista": u["target_disease_progression"]}
    return pacientes, futuro


def fecha_corte(hasta_mes: int) -> date:
    return BASE + timedelta(days=round(hasta_mes * 30.44) + 14)


def mace_transversal(ruta, hoy: date) -> tuple[list[Paciente], list[bool]]:
    """CKD-MACE: 7.000 filas transversales con una etiqueta de riesgo de evento cardiovascular mayor."""
    pacientes, etiquetas = [], []
    campos = {"pas": "Systolic_BP", "pad": "Diastolic_BP", "imc": "BMI", "ct": "Total_Cholesterol",
              "hdl": "HDL_Cholesterol", "ldl": "LDL_Cholesterol", "tg": "Triglycerides", "hba1c": "HbA1c",
              "fge": "Estimated_GFR", "k": "Potassium"}
    for i, f in enumerate(_filas(ruta)):
        p = Paciente(id=f"MACE_{i:05d}", edad=int(float(f["Age"])), sexo="H" if f["Gender"] == "Male" else "M",
                     dm2=f["Diabetes"] == "Yes", hta=f["Hypertension"] == "Yes", erc_dx=True,
                     ecva=f["Cardiovascular_Disease_History"] == "Yes", fumador=f["Smoking_Status"] == "Current",
                     no_disponible=set(SIN_FARMACOS_NI_ENTREVISTA))
        # Transversal: no hay segunda determinación. Se asume cronicidad duplicando el valor 120 días antes.
        for marcador, col in campos.items():
            p.series[marcador] = [(hoy - timedelta(days=30), float(f[col]))]
        uacr = ALBUMINA_CATEGORICA[f["Urine_Albumin"]]
        p.series["uacr"] = [(hoy - timedelta(days=150), uacr), (hoy - timedelta(days=30), uacr)]
        p.series["fge"].insert(0, (hoy - timedelta(days=150), p.series["fge"][0][1]))
        pacientes.append(p)
        etiquetas.append(f["MACE_Risk"] == "High")
    return pacientes, etiquetas


def kdigo_filas(ruta) -> list[dict]:
    """CKD KDIGO: 25.800 filas con FGe, UACR y la categoría KDIGO asignada por los autores."""
    return [{"fge": float(f["eGFR"]), "uacr": float(f["Albumin_Creatinine_Ratio"]),
             "g": f["GFR_Category"], "a": f["Albuminuria_Category"], "riesgo": f["KDIGO_Risk_Level"]}
            for f in _filas(ruta)]
