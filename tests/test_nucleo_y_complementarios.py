"""La regla de oro: el núcleo se exige; los complementarios refinan y su ausencia es silencio."""
from conftest import HOY, codigos, hace, item, paciente

from cardioradar import catalogo
from cardioradar.ajustes import marcadores
from cardioradar.motor import evaluar_paciente


def test_el_catalogo_tiene_12_de_nucleo_y_11_complementarios():
    ms = marcadores()
    assert [m["n"] for m in ms] == list(range(1, 24))
    assert all(m["nivel"] == "nucleo" for m in ms if m["n"] <= 12)
    assert all(m["nivel"] == "complementario" for m in ms if m["n"] >= 13)
    assert len(catalogo.NUCLEO) == 12 and len(catalogo.COMPLEMENTARIOS) == 11
    assert all(m["fuente"] and m["uso"] and m["si_falta"] for m in ms)


def test_nucleo_completo_sin_complementarios_confirma_y_no_pide_nada():
    r = evaluar_paciente(paciente(), HOY)
    assert r.riesgo.confianza == "C" and not r.cobertura.brechas
    assert item(r, "PETICION") is None
    assert r.propuesta.prioridad == 0


def test_nucleo_ausente_se_pide_y_baja_la_confianza():
    r = evaluar_paciente(paciente(series={"ct": None, "hdl": None, "ldl": None, "tg": None}), HOY)
    assert "D1" in codigos(r)
    assert any("Perfil lipídico" in d for d in item(r, "PETICION").detalle)
    assert r.riesgo.confianza != "C"


def test_al_que_tiene_diagnostico_o_factor_de_riesgo_se_le_busca_y_al_resto_se_le_espera():
    sin_lipidos = {"ct": None, "hdl": None, "ldl": None, "tg": None}
    sin_factores = evaluar_paciente(paciente(series=sin_lipidos), HOY)
    hipertensa = evaluar_paciente(paciente(series=sin_lipidos, hta=True), HOY)
    fumadora = evaluar_paciente(paciente(series=sin_lipidos, fumador=True), HOY)
    assert sin_factores.propuesta.prioridad == 1 and sin_factores.propuesta.plazo_dias is None   # próximo contacto
    assert hipertensa.propuesta.prioridad == 2 and fumadora.propuesta.prioridad == 2            # cita en 30 días


def test_nucleo_caducado_nunca_se_da_por_normal():
    r = evaluar_paciente(paciente(series={"hba1c": [(hace(900), 5.2)]}, dm2=True, edad_dx_dm=50), HOY)
    assert "hba1c" in r.cobertura.brechas
    assert any("HbA1c" in d for d in item(r, "PETICION").detalle)


def test_el_nucleo_exigible_depende_del_perfil():
    sin_dx = evaluar_paciente(paciente(series={"uacr": None}), HOY)
    con_dm = evaluar_paciente(paciente(series={"uacr": None}, dm2=True, edad_dx_dm=50), HOY)
    assert "uacr" not in sin_dx.cobertura.brechas          # cribado, no exigencia
    assert "uacr" in con_dm.cobertura.brechas              # en diabetes es exigible cada año


def test_complementario_ausente_es_silencio():
    r = evaluar_paciente(paciente(), HOY)
    pedido = " ".join(d for i in r.propuesta.items for d in i.detalle)
    for palabra in ("ApoB", "NT-proBNP", "Troponina", "Cistatina", "GDF-15", "PCR"):
        assert palabra not in pedido
    assert set(r.cobertura.complementarios_presentes) <= {"ecg", "no_hdl"}     # el no-HDL se deriva del núcleo


def test_complementario_presente_refina_ntprobnp():
    r = evaluar_paciente(paciente(series={"ntprobnp": [(hace(20), 480)]}), HOY)
    assert "X-NT" in codigos(r) and r.propuesta.rol == "MED"
    assert "ntprobnp" in r.cobertura.complementarios_presentes


def test_lpa_muy_elevada_sube_el_grado_y_su_ausencia_no_cambia_nada():
    sin = evaluar_paciente(paciente(), HOY)
    con = evaluar_paciente(paciente(series={"lpa": [(hace(2000), 200)]}), HOY)
    assert con.riesgo.grado >= 3 > sin.riesgo.grado
    assert sin.riesgo.confianza == "C"


def test_el_complementario_opcional_solo_viaja_con_una_peticion_que_ya_existe():
    sin_peticion = evaluar_paciente(paciente(), HOY)
    con_peticion = evaluar_paciente(paciente(series={"hba1c": None}, dm2=True, edad_dx_dm=50), HOY)
    assert item(sin_peticion, "PETICION") is None
    assert any("Lp(a)" in o for o in item(con_peticion, "PETICION").opcionales)
    assert not any("Lp(a)" in d for d in item(con_peticion, "PETICION").detalle)
