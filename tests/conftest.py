from datetime import date, timedelta

import pytest

from cardioradar.dominio import Entrevista, Medicacion, Paciente

HOY = date(2026, 11, 14)


def hace(dias: int) -> date:
    return HOY - timedelta(days=dias)


def paciente(**cambios) -> Paciente:
    """Mujer de 55 años, sin diagnósticos, con el núcleo completo, vigente y normal. Cada prueba cambia lo que necesita."""
    series = {"pas": [(hace(30), 122)], "pad": [(hace(30), 76)], "imc": [(hace(30), 24.0)],
              "ct": [(hace(30), 180)], "hdl": [(hace(30), 60)], "ldl": [(hace(30), 100)], "tg": [(hace(30), 100)],
              "hba1c": [(hace(30), 5.2)], "fge": [(hace(30), 92)], "uacr": [(hace(30), 8)]}
    series.update(cambios.pop("series", {}))
    for clave in [k for k, v in series.items() if v is None]:
        del series[clave]
    base = dict(id="T", edad=55, sexo="M", fumador=False, erc_dx=False, series=series, fecha_ecg=hace(100),
                entrevista=Entrevista(fecha=hace(30), actividad_min_semana=200, sueno_horas=7.5, medas14=11,
                                      tabaco="nunca", no_adherente=False))
    base.update(cambios)
    return Paciente(**base)


@pytest.fixture
def hoy():
    return HOY


def codigos(resultado) -> set[str]:
    return {r.codigo for r in resultado.propuesta.reglas}


def item(resultado, tipo):
    return next((i for i in resultado.propuesta.items if i.tipo == tipo), None)
