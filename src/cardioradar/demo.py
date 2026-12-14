"""Tres casos de referencia que recorren el motor de punta a punta. Datos inventados."""
from __future__ import annotations

from datetime import date, timedelta

from .dominio import Entrevista, Medicacion, Paciente

HOY = date(2026, 11, 14)


def casos(hoy: date = HOY) -> list[Paciente]:
    d = lambda dias: hoy - timedelta(days=dias)
    maria = Paciente(
        id="María", edad=52, sexo="M", fumador=True, erc_dx=False,
        series={"pas": [(d(480), 138)], "pad": [(d(480), 84)], "imc": [(d(480), 27.4)],
                "ct": [(d(480), 232)], "hdl": [(d(480), 44)], "ldl": [(d(480), 150)], "tg": [(d(480), 160)],
                "fge": [(d(480), 88)], "uacr": [(d(480), 38)]},
        entrevista=Entrevista(fecha=d(480), actividad_min_semana=60, sueno_horas=7, medas14=8, tabaco="actual"))
    joan = Paciente(
        id="Joan", edad=61, sexo="H", dm2=True, hta=True, erc_dx=False, edad_dx_dm=52, fumador=False,
        series={"pas": [(d(30), 136)], "pad": [(d(30), 82)], "imc": [(d(30), 30.1)],
                "ct": [(d(30), 190)], "hdl": [(d(30), 42)], "ldl": [(d(30), 105)], "tg": [(d(30), 180)],
                "hba1c": [(d(200), 7.1), (d(30), 7.4)],
                "fge": [(d(560), 74), (d(200), 68), (d(30), 52)], "creatinina": [(d(30), 1.48)],
                "uacr": [(d(200), 110), (d(30), 120)], "k": [(d(30), 4.6)]},
        meds={"srra": Medicacion(True, d(730)), "antihta": Medicacion(True), "estatina": Medicacion(True, d(900))},
        fecha_ecg=d(400),
        entrevista=Entrevista(fecha=d(30), actividad_min_semana=90, sueno_horas=6.5, medas14=7, tabaco="exfumador",
                              anios_sin_fumar=8, no_adherente=False))
    pilar = Paciente(
        id="Pilar", edad=47, sexo="M", fumador=True, erc_dx=False,
        series={"ct": [(d(1460), 210)], "hdl": [(d(1460), 55)], "pas": [(d(1460), 128)], "pad": [(d(1460), 78)]},
        entrevista=Entrevista(fecha=d(20), actividad_min_semana=20, sueno_horas=5.5, medas14=5, tabaco="actual"))
    return [maria, joan, pilar]
