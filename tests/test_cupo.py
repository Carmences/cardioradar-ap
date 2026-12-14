"""Carga de CSV, planificación con tope de capacidad y propiedades sobre un cupo sintético."""
from datetime import date

import pytest
from conftest import HOY

from cardioradar import sintetico
from cardioradar.adaptadores import equipo
from cardioradar.motor import evaluar_cupo
from cardioradar.planificador import planificar
from cardioradar.validacion import propiedades, verificacion


@pytest.fixture(scope="module")
def cupo(tmp_path_factory):
    d = tmp_path_factory.mktemp("cupo")
    a, b = sintetico.escribir(d, 250, HOY, semilla=11)
    pacientes, informe = equipo.cargar(a, b)
    return pacientes, informe


def test_el_adaptador_reconoce_el_formato_del_equipo(cupo):
    pacientes, informe = cupo
    assert len(pacientes) == 250
    assert not informe.ignoradas, informe.ignoradas
    assert any(p.entrevista for p in pacientes) and any(p.meds for p in pacientes)


def test_el_adaptador_acepta_alias_decimales_con_coma_y_seguimiento_ancho(tmp_path):
    (tmp_path / "p.csv").write_text("ID;Edad;Sexo;Diabetes;HTA;Fumador\nA1;63;Mujer;Sí;no;No\n", encoding="utf-8")
    (tmp_path / "s.csv").write_text("id_paciente;fecha;TAS;TAD;Colesterol total;HDL;LDL;HbA1c;FG;CAC\n"
                                    "A1;02/10/2026;142;88;212;51;131;7,3;64;45\n", encoding="utf-8")
    pacientes, informe = equipo.cargar(tmp_path / "p.csv", tmp_path / "s.csv")
    p = pacientes[0]
    assert (p.edad, p.sexo, p.dm2, p.hta, p.fumador) == (63, "M", True, False, False)
    assert p.ultimo("hba1c") == (date(2026, 10, 2), 7.3)
    assert p.ultimo("pas")[1] == 142 and p.ultimo("fge")[1] == 64 and p.ultimo("uacr")[1] == 45


def test_columna_desconocida_se_declara_y_no_se_inventa(tmp_path):
    (tmp_path / "p.csv").write_text("patient_id,edad,sexo,columna_rara\nA1,50,H,7\n", encoding="utf-8")
    pacientes, informe = equipo.cargar(tmp_path / "p.csv")
    assert "columna_rara" in informe.ignoradas
    assert pacientes[0].series == {}


def test_la_lista_semanal_respeta_la_capacidad_y_la_seguridad_entra_siempre(cupo):
    pacientes, _ = cupo
    resultados = evaluar_cupo(pacientes, HOY)
    plan = planificar(resultados, pacientes, HOY, {"MED": 5, "ENF": 8})
    p4 = [r for r in resultados if r.propuesta.prioridad == 4]
    assert all(r in plan.esta_semana for r in p4)
    for rol in ("MED", "ENF"):
        no_p4 = [r for r in plan.esta_semana if r.propuesta.rol == rol and r.propuesta.prioridad < 4]
        assert len(no_p4) <= plan.capacidad[rol]
    assert len(plan.esta_semana) + len(plan.en_espera) + len(plan.oportunistas) + len(plan.sin_accion) == len(resultados)
    assert all(r.propuesta.prioridad == 1 for r in plan.oportunistas)


def test_propiedades_del_diseno_en_un_cupo_sintetico(cupo):
    pacientes, _ = cupo
    for resultado in propiedades.comprobar(pacientes, HOY):
        assert resultado["ok"], resultado


def test_verificacion_de_los_modelos():
    assert all(e["ok"] for e in verificacion.ejemplos_publicados())
    assert all(c["ok"] for c in verificacion.coherencia_modelos())
