"""Genera un cupo sintético en el formato del equipo (pacientes.csv + seguimiento.csv).

Sirve para la demo y para probar el motor de punta a punta. Las distribuciones NO están
calibradas con datos reales: de aquí no sale ninguna cifra de carga de trabajo defendible.
"""
from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

COLUMNAS = ["patient_id", "edad", "sexo", "diabetes", "hipertension", "erc", "ecv", "tabaquismo",
            "pas", "pad", "imc", "ct", "hdl", "ldl", "tg", "hba1c", "creatinina", "egfr", "uacr", "potasio",
            "lpa", "ntprobnp", "glucosa",
            "fecha_ultima_visita", "fecha_ultima_analitica", "fecha_ultima_pa",
            "actividad_min_semana", "sueno_horas", "medas14", "anios_sin_fumar", "convive_fumador", "vapeo",
            "fecha_entrevista", "sintoma_dolor_toracico", "sintoma_disnea", "sintoma_sincope",
            "sintoma_palpitaciones", "sintoma_edemas", "hipoglucemias", "morisky_no_adherente",
            "ieca_ara2", "fecha_inicio_ieca_ara2", "isglt2", "fecha_inicio_isglt2", "estatina",
            "fecha_inicio_estatina", "antihta", "insulina_su", "arm",
            "intolerancia_estatina", "intolerancia_isglt2", "intolerancia_ieca_ara2",
            "microangiopatia_territorios", "edad_dx_dm", "fecha_ecg", "peticiones_abiertas", "en_cola_desde"]


def _ckd_epi_inversa(fge: float, edad: int, sexo: str) -> float:
    """Creatinina coherente con el FGe (CKD-EPI 2009), por bisección."""
    from .modelos.renal import ckd_epi_2009
    lo, hi = 0.2, 15.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ckd_epi_2009(mid, edad, sexo) > fge else (lo, mid)
    return round((lo + hi) / 2, 2)


def generar(n: int, hoy: date, semilla: int = 7) -> tuple[list[dict], list[dict]]:
    rnd = random.Random(semilla)
    pacientes, seguimiento = [], []
    si = lambda b: "1" if b else "0"
    for i in range(n):
        edad = rnd.randint(40, 84)
        sexo = rnd.choice("HM")
        dm2 = rnd.random() < 0.10 + 0.004 * (edad - 40)
        hta = rnd.random() < 0.20 + 0.010 * (edad - 40)
        ecv = rnd.random() < 0.02 + 0.003 * (edad - 40)
        tabaco = rnd.choices(["nunca", "exfumador", "activo"], [0.55, 0.25, 0.20])[0]
        f = {c: "" for c in COLUMNAS}
        f.update(patient_id=f"P{i:04d}", edad=edad, sexo=sexo, diabetes=si(dm2), hipertension=si(hta),
                 ecv=si(ecv), tabaquismo=tabaco if rnd.random() < 0.93 else "",
                 en_cola_desde=(hoy - timedelta(days=rnd.choice([0, 0, 7, 14, 21]))).isoformat())
        # Quien tiene un diagnóstico crónico se controla más; una parte del cupo no viene nunca
        perfil = rnd.random()
        ausente = perfil < (0.08 if (dm2 or hta) else 0.22)
        reciente = perfil > (0.30 if (dm2 or hta) else 0.50)
        dias = rnd.choice([20, 60, 120, 200, 300]) if reciente else rnd.choice([380, 450, 600, 800, 1300])
        f_analitica = hoy - timedelta(days=dias)
        f_pa = hoy - timedelta(days=max(5, dias - rnd.choice([0, 0, 30, 90])))
        fge0 = max(12.0, rnd.gauss(92 - 0.75 * (edad - 40) - 8 * dm2 - 4 * hta, 13))
        pendiente = rnd.gauss(-1.0, 1.2) - (rnd.random() < 0.06) * rnd.uniform(4, 9)
        uacr0 = rnd.lognormvariate(2.2 + 0.9 * dm2 + 0.4 * hta, 1.0)
        if not ausente:
            ct = rnd.gauss(205, 34)
            hdl = max(25.0, rnd.gauss(50 if sexo == "H" else 58, 11))
            tg = max(40.0, rnd.lognormvariate(4.85, 0.42))
            ldl = max(35.0, ct - hdl - tg / 5)
            pas = rnd.gauss(128 + 10 * hta + 0.25 * (edad - 55), 14)
            f.update(ct=round(ct), hdl=round(hdl), tg=round(tg), ldl=round(ldl),
                     pas=round(pas), pad=round(min(pas - 25, rnd.gauss(79, 8))),
                     imc=round(rnd.gauss(27.5 + 1.5 * dm2, 4.2), 1),
                     fecha_ultima_analitica=f_analitica.isoformat(), fecha_ultima_pa=f_pa.isoformat(),
                     fecha_ultima_visita=max(f_analitica, f_pa).isoformat())
            if dm2 or rnd.random() < 0.75:
                f["hba1c"] = round(rnd.gauss(7.3, 0.9) if dm2 else rnd.gauss(5.5, 0.35), 1)
            if dm2 or hta or rnd.random() < 0.35:
                n_previas = rnd.choice([0, 1, 2, 3])
                for j in range(n_previas, -1, -1):
                    fecha = f_analitica - timedelta(days=round(365 * j * rnd.uniform(0.8, 1.1)))
                    fge = round(max(6.0, fge0 + pendiente * (n_previas - j) + rnd.gauss(0, 3)))
                    uacr = round(uacr0 * rnd.lognormvariate(0, 0.25), 1)
                    if j == 0:
                        f.update(egfr=fge, uacr=uacr if rnd.random() < 0.8 else "",
                                 creatinina=_ckd_epi_inversa(fge, edad, sexo), potasio=round(rnd.gauss(4.5, 0.4), 1))
                    else:
                        seguimiento.append({"patient_id": f["patient_id"], "fecha": fecha.isoformat(),
                                            "marcador": "egfr", "valor": fge})
                        seguimiento.append({"patient_id": f["patient_id"], "fecha": fecha.isoformat(),
                                            "marcador": "uacr", "valor": uacr})
            if rnd.random() < 0.05:
                f["lpa"] = round(rnd.lognormvariate(3.0, 1.0))
        # Tratamiento
        srra = (hta or dm2) and rnd.random() < 0.55
        f.update(ieca_ara2=si(srra), antihta=si(hta and (srra or rnd.random() < 0.6)),
                 estatina=si(rnd.random() < (0.75 if (ecv or dm2) else 0.25)),
                 isglt2=si(dm2 and rnd.random() < 0.3), insulina_su=si(dm2 and rnd.random() < 0.25),
                 arm=si(rnd.random() < 0.02), intolerancia_estatina=si(rnd.random() < 0.03),
                 intolerancia_isglt2=si(rnd.random() < 0.01), intolerancia_ieca_ara2=si(rnd.random() < 0.02),
                 microangiopatia_territorios=rnd.choice([0, 0, 0, 1, 2, 3]) if dm2 else 0,
                 edad_dx_dm=(max(30, edad - rnd.randint(1, 18)) if rnd.random() < 0.85 else "") if dm2 else "",
                 fecha_ecg=(hoy - timedelta(days=rnd.randint(100, 1500))).isoformat() if hta and rnd.random() < 0.7 else "",
                 erc=si(not ausente and f["egfr"] != "" and f["egfr"] < 55 and rnd.random() < 0.5))
        if srra and rnd.random() < 0.06:
            f["fecha_inicio_ieca_ara2"] = (hoy - timedelta(days=rnd.randint(35, 120))).isoformat()
        if f["estatina"] == "1" and rnd.random() < 0.05:
            f["fecha_inicio_estatina"] = (hoy - timedelta(days=rnd.randint(90, 200))).isoformat()
        if rnd.random() < 0.03 and f["fecha_ultima_analitica"]:
            f["peticiones_abiertas"] = "perfil_lipidico|hba1c"
        # Entrevista de enfermería
        if rnd.random() < 0.45:
            f.update(fecha_entrevista=(hoy - timedelta(days=rnd.randint(5, 400))).isoformat(),
                     actividad_min_semana=rnd.choice([0, 30, 60, 90, 150, 210, 300]),
                     sueno_horas=rnd.choice([5, 5.5, 6, 6.5, 7, 7.5, 8, 9]), medas14=rnd.randint(3, 13),
                     anios_sin_fumar=rnd.randint(0, 20) if tabaco == "exfumador" else "",
                     convive_fumador=si(rnd.random() < 0.15), vapeo=si(rnd.random() < 0.04),
                     sintoma_dolor_toracico=si(rnd.random() < 0.006), sintoma_disnea=si(rnd.random() < 0.008),
                     sintoma_sincope=si(rnd.random() < 0.002), sintoma_palpitaciones=si(rnd.random() < 0.006),
                     sintoma_edemas=si(rnd.random() < 0.006), hipoglucemias=si(dm2 and rnd.random() < 0.05),
                     morisky_no_adherente=si(rnd.random() < 0.2))
        # Errores de registro deliberados, para que el control de calidad tenga algo que encontrar
        if f["pas"] != "" and rnd.random() < 0.004:
            f["pad"] = f["pas"] + 10
        if f["hdl"] != "" and rnd.random() < 0.003:
            f["hdl"] = f["ct"] + 5
        pacientes.append(f)
    return pacientes, seguimiento


def escribir(directorio, n: int, hoy: date, semilla: int = 7) -> tuple[Path, Path]:
    directorio = Path(directorio)
    directorio.mkdir(parents=True, exist_ok=True)
    pacientes, seguimiento = generar(n, hoy, semilla)
    ruta_p, ruta_s = directorio / "pacientes.csv", directorio / "seguimiento.csv"
    with open(ruta_p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLUMNAS)
        w.writeheader()
        w.writerows(pacientes)
    with open(ruta_s, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["patient_id", "fecha", "marcador", "valor"])
        w.writeheader()
        w.writerows(seguimiento)
    return ruta_p, ruta_s
