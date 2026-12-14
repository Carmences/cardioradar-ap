"""Cada disparador produce una actuación concreta, con responsable, plazo y fuente."""
import pytest
from conftest import HOY, codigos, hace, item, paciente

from cardioradar.ajustes import protocolo
from cardioradar.dominio import Entrevista, Medicacion
from cardioradar.motor import evaluar_paciente
from cardioradar.reglas import REGISTRO

DM = dict(dm2=True, edad_dx_dm=48, hta=True, meds={"srra": Medicacion(True, hace(900)), "antihta": Medicacion(True),
                                                    "estatina": Medicacion(True, hace(900))})


def test_cada_regla_del_json_tiene_su_funcion_y_al_reves():
    en_json = {r["codigo"] for r in protocolo()["reglas"]}
    assert en_json == set(REGISTRO)


def test_cada_regla_declara_accion_responsable_cierre_y_fuente():
    tipos = set(protocolo()["tipos_actuacion"])
    for r in protocolo()["reglas"]:
        assert r["acciones"] and all(a["tipo"] in tipos for a in r["acciones"]), r["codigo"]
        assert r["rol"] in ("MED", "ENF") and r["cierre"] and r["fuente"], r["codigo"]
        assert r["fuente"].startswith(("[GUÍA]", "[MODELO]", "[DISEÑO]")), r["codigo"]


def test_seguridad_sintoma_de_alarma_es_p4_medicina():
    e = Entrevista(fecha=hace(3), tabaco="nunca", sintomas=frozenset({"dolor_toracico"}))
    r = evaluar_paciente(paciente(entrevista=e), HOY)
    assert "S1" in codigos(r) and r.propuesta.prioridad == 4 and r.propuesta.rol == "MED"
    assert r.propuesta.plazo_dias == 2


def test_seguridad_pa_muy_alta_reciente_p4_y_antigua_p3():
    reciente = evaluar_paciente(paciente(series={"pas": [(hace(5), 186)], "pad": [(hace(5), 104)]}), HOY)
    antigua = evaluar_paciente(paciente(series={"pas": [(hace(200), 186)], "pad": [(hace(200), 104)]}), HOY)
    assert reciente.propuesta.prioridad == 4
    assert antigua.propuesta.prioridad == 3


def test_cambio_reciente_de_fge_pide_repetir_y_lo_ve_medicina():
    r = evaluar_paciente(paciente(series={"fge": [(hace(400), 80), (hace(200), 78), (hace(20), 58)],
                                          "uacr": [(hace(200), 10), (hace(20), 12)]}, **DM,
                                  ), HOY)
    assert "R1" in codigos(r) and r.propuesta.rol == "MED" and r.propuesta.prioridad >= 3
    assert any("Creatinina" in d for d in item(r, "PETICION").detalle)
    assert item(r, "REVISION_MED") is not None


def test_primera_determinacion_alterada_se_confirma_antes_de_etiquetar():
    r = evaluar_paciente(paciente(series={"uacr": [(hace(20), 85)]}), HOY)
    assert "C2" in codigos(r) and "Q5a" not in codigos(r)
    assert any("albúmina" in d for d in item(r, "PETICION").detalle)
    assert r.propuesta.rol == "ENF"


def test_erc_persistente_sin_codificar_propone_actualizar_la_historia():
    r = evaluar_paciente(paciente(series={"uacr": [(hace(300), 90), (hace(20), 110)]}), HOY)
    assert "Q5a" in codigos(r)
    ficha = item(r, "FICHA")
    assert ficha is not None and "enfermedad renal crónica" in ficha.detalle[0]


def test_oportunidad_terapeutica_isglt2_llega_a_medicina_con_la_ficha_hecha():
    p = paciente(series={"fge": [(hace(300), 55), (hace(20), 52)], "uacr": [(hace(300), 120), (hace(20), 130)],
                         "hba1c": [(hace(20), 6.8)], "ldl": [(hace(20), 50)]}, **DM)
    r = evaluar_paciente(p, HOY)
    assert "T1" in codigos(r) and r.propuesta.prioridad == 3
    texto = " ".join(item(r, "REVISION_MED").detalle)
    assert "iSGLT2" in texto and "FGe 52" in texto and "Valorar" in texto


def test_no_se_propone_un_farmaco_con_intolerancia_registrada_ni_si_ya_lo_toma():
    series = {"fge": [(hace(300), 55), (hace(20), 52)], "uacr": [(hace(300), 120), (hace(20), 130)]}
    intolerante = evaluar_paciente(paciente(series=series, intolerancias={"isglt2"}, **DM), HOY)
    meds = dict(DM["meds"], isglt2=Medicacion(True, hace(300)))
    tratado = evaluar_paciente(paciente(series=series, **{**DM, "meds": meds}), HOY)
    assert "T1" not in codigos(intolerante) and "T1" not in codigos(tratado)


def test_no_se_propone_tratamiento_con_datos_antiguos():
    p = paciente(edad=62, fumador=True, series={k: [(hace(500), v)] for k, v in
                                                {"pas": 150, "pad": 90, "ct": 260, "hdl": 38, "ldl": 180, "tg": 150}.items()})
    r = evaluar_paciente(p, HOY)
    assert "T4" not in codigos(r) and "T0" in codigos(r)
    assert r.propuesta.rol == "ENF" and item(r, "PETICION") is not None


def test_incoherencia_de_datos_se_pone_en_cuarentena_y_se_pide_verificar():
    r = evaluar_paciente(paciente(series={"ct": [(hace(30), 150)], "hdl": [(hace(30), 70)], "ldl": [(hace(30), 120)]}), HOY)
    assert "Q3" in codigos(r) and item(r, "VERIFICAR") is not None
    assert r.riesgo.confianza != "C"                       # el perfil imposible no entra en el cálculo


def test_valor_discordante_con_la_trayectoria_se_repite():
    serie = [(hace(900), 128), (hace(600), 131), (hace(300), 126), (hace(20), 168)]
    r = evaluar_paciente(paciente(series={"pas": serie, "pad": [(hace(20), 85)]}), HOY)
    assert "C5" in codigos(r)
    assert any("PA" in d for d in item(r, "CONSULTA_ENF").detalle)


def test_cambio_de_medicacion_sin_control_posterior():
    meds = {"srra": Medicacion(True, hace(40)), "antihta": Medicacion(True)}
    r = evaluar_paciente(paciente(hta=True, meds=meds, series={"fge": [(hace(100), 80)], "k": [(hace(100), 4.4)],
                                                               "creatinina": [(hace(100), 0.8)]}), HOY)
    assert "K2" in codigos(r)
    pedido = " ".join(item(r, "PETICION").detalle)
    assert "Creatinina" in pedido and "Potasio" in pedido


def test_no_se_repite_lo_que_ya_esta_solicitado():
    base = dict(series={"ct": None, "hdl": None, "ldl": None, "tg": None})
    antes = evaluar_paciente(paciente(**base), HOY)
    despues = evaluar_paciente(paciente(peticiones_abiertas={"perfil_lipidico"}, **base), HOY)
    assert item(antes, "PETICION") is not None
    assert item(despues, "PETICION") is None and "perfil_lipidico" in despues.propuesta.en_curso


def test_bucle_cerrado_al_llegar_el_dato_la_propuesta_desaparece():
    antes = evaluar_paciente(paciente(series={"hba1c": None}, dm2=True, edad_dx_dm=50), HOY)
    despues = evaluar_paciente(paciente(series={"hba1c": [(HOY, 6.4)]}, dm2=True, edad_dx_dm=50), HOY)
    assert "D1" in codigos(antes) and "D1" not in codigos(despues)


def test_un_descarte_silencia_la_regla_hasta_que_hay_una_medida_nueva():
    pa = lambda dias, v: {"pas": [(hace(dias), v)], "pad": [(hace(dias), 92)]}
    activa = evaluar_paciente(paciente(series=pa(20, 152)), HOY)
    descartada = evaluar_paciente(paciente(series=pa(20, 152), descartes={"C1": hace(5)}), HOY)
    con_medida_nueva = evaluar_paciente(paciente(series=pa(2, 156), descartes={"C1": hace(5)}), HOY)
    assert "C1" in codigos(activa)
    assert "C1" not in codigos(descartada) and "C1" in descartada.propuesta.silenciadas
    assert "C1" in codigos(con_medida_nueva)


def test_un_descarte_sobre_el_estado_del_paciente_calla_90_dias_y_despues_vuelve():
    series = {"uacr": [(hace(300), 90), (hace(20), 110)]}
    reciente = evaluar_paciente(paciente(series=series, descartes={"Q5a": hace(5)}), HOY)
    pasado = evaluar_paciente(paciente(series=series, descartes={"Q5a": hace(120)}), HOY)
    assert "Q5a" not in codigos(reciente) and "Q5a" in codigos(pasado)


def test_la_propuesta_agrupa_en_pocos_items_y_una_sola_cita():
    p = paciente(edad=64, fumador=True, hta=True, fecha_ecg=None, entrevista=None,
                 series={"ct": None, "hdl": None, "ldl": None, "tg": None, "pas": [(hace(700), 150)], "imc": None})
    r = evaluar_paciente(p, HOY)
    tipos = [i.tipo for i in r.propuesta.items]
    assert len(tipos) == len(set(tipos)) <= 6               # como mucho, un elemento por tipo de actuación
    assert len(r.propuesta.reglas) > len(tipos)
    for i in r.propuesta.items:
        assert i.boton and i.motivos and i.fuentes and i.detalle


@pytest.mark.parametrize("indice, grado, confianza, prioridad, rol", [
    (0, 3, "P", 2, "ENF"), (1, 3, "C", 3, "MED"), (2, None, "N", 2, "ENF")])
def test_los_tres_casos_de_referencia(indice, grado, confianza, prioridad, rol):
    from cardioradar.demo import casos
    r = evaluar_paciente(casos()[indice], HOY)
    assert (r.riesgo.grado, r.riesgo.confianza, r.propuesta.prioridad, r.propuesta.rol) == (grado, confianza, prioridad, rol)


def test_autorizar_deja_en_curso_y_descartar_por_intolerancia_calla_para_siempre():
    from cardioradar import bandeja
    from cardioradar.demo import casos
    joan = casos()[1]
    r = evaluar_paciente(joan, HOY)
    bandeja.autorizar(joan, item(r, "PETICION"), HOY, "enfermera")
    bandeja.autorizar(joan, item(r, "CONSULTA_ENF"), HOY, "enfermera")
    r = evaluar_paciente(joan, HOY)
    assert item(r, "PETICION") is None and item(r, "CONSULTA_ENF") is None
    assert {"funcion_renal", "uacr", "potasio", "cita_enfermeria"} <= set(r.propuesta.en_curso)
    evento = bandeja.descartar(joan, item(r, "REVISION_MED"), HOY, "médica", "Contraindicación o intolerancia")
    assert evento.accion == "descartado" and "isglt2" in joan.intolerancias
    r = evaluar_paciente(joan, HOY)
    assert "T1" not in codigos(r) and "T1" not in r.propuesta.silenciadas   # ya no es una oportunidad


def test_exportacion_fhir_en_borrador_con_codigos_loinc():
    from cardioradar.demo import casos
    from cardioradar.interoperabilidad import bundle
    recursos = [e["resource"] for e in bundle(evaluar_paciente(casos()[1], HOY), HOY)["entry"]]
    peticiones = [x for x in recursos if x["resourceType"] == "ServiceRequest"]
    assert recursos[0]["resourceType"] == "RiskAssessment"
    assert peticiones and all(x["status"] == "draft" and x["intent"] == "proposal" for x in peticiones)
    assert any(c["code"] == "9318-7" for x in peticiones for c in x["code"]["coding"])     # albúmina/creatinina en orina
