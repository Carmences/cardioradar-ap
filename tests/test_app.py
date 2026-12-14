"""La pantalla arranca, muestra la bandeja y autorizar cierra el bucle."""
from pathlib import Path

import pytest

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest
APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


def test_la_app_arranca_con_el_cupo_de_ejemplo():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    assert any(m.label.startswith("Medicina · revisados") and m.value.startswith("0/") for m in at.metric)


def test_el_contador_sube_al_revisar_y_el_total_no_cambia():
    at = AppTest.from_file(APP, default_timeout=120).run()
    antes = next(m.value for m in at.metric if m.label.startswith("Medicina · revisados"))
    at.radio(key="vista").set_value("🧾 Ficha del paciente").run()
    next(b for b in at.button if b.label == "Revisado: decidir" and not b.disabled).click().run()
    at.radio(key="vista").set_value("📥 Bandeja de la semana").run()
    despues = next(m.value for m in at.metric if m.label.startswith("Medicina · revisados"))
    assert despues.split("/")[0] == "1" and despues.split("/")[1] == antes.split("/")[1]


def test_autorizar_la_peticion_de_joan_la_deja_en_curso():
    at = AppTest.from_file(APP, default_timeout=60).run()
    next(r for r in at.sidebar.radio if r.label == "Datos").set_value("Tres casos de referencia").run()
    at.radio(key="vista").set_value("🧾 Ficha del paciente").run()
    at.selectbox(key="paciente").set_value("Joan").run()
    boton = next(b for b in at.button if b.label == "Autorizar petición")
    boton.click().run()
    assert not at.exception
    assert any("Ya solicitado (no se duplica)" in s.value for s in at.success)
    assert not any(b.label == "Autorizar petición" for b in at.button)


def test_accesibilidad_y_filtro_por_quien_decide():
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.selectbox(key="acc_vision").set_value("Sin color (solo símbolos y texto)")
    at.toggle(key="acc_contraste").set_value(True)
    at.toggle(key="acc_lector").set_value(True)
    next(r for r in at.radio if r.label == "Soy").set_value("Enfermería").run()
    assert not at.exception
    filas = at.table[0].value
    assert all("nfermería" in d for d in filas["Decide"])   # el filtro sigue la columna «Decide»
    assert not any("🔴" in x or "🟠" in x for x in filas["Prioridad"])   # sin color: solo símbolos y texto


def test_cada_perfil_solo_autoriza_lo_suyo():
    at = AppTest.from_file(APP, default_timeout=120).run()
    next(r for r in at.sidebar.radio if r.label == "Datos").set_value("Tres casos de referencia").run()
    next(r for r in at.sidebar.radio if r.label == "Soy").set_value("Enfermería").run()
    at.radio(key="vista").set_value("🧾 Ficha del paciente").run()
    at.selectbox(key="paciente").set_value("Joan").run()
    peticion = next(b for b in at.button if b.label == "Autorizar petición")
    assert peticion.disabled                               # la petición la firma medicina
    assert not any(b.label.startswith("Firmar en bloque") for b in at.button)


def test_temas_de_color():
    for tema in ("Sepia", "Oscuro (negro)", "Alto contraste (negro y amarillo)"):
        at = AppTest.from_file(APP, default_timeout=120).run()
        at.selectbox(key="acc_tema").set_value(tema).run()
        assert not at.exception


def test_la_ficha_se_mantiene_tras_revisar_todas_sus_actuaciones():
    at = AppTest.from_file(APP, default_timeout=120).run()
    at.radio(key="vista").set_value("🧾 Ficha del paciente").run()
    elegido = at.selectbox(key="paciente").options[3]
    at.selectbox(key="paciente").select_index(3).run()
    pid = at.selectbox(key="paciente").value
    for _ in range(8):                                   # revisa todo lo que corresponde a medicina
        botones = [b for b in at.button if b.key and b.key.startswith(f"ok-{pid}-") and not b.disabled]
        if not botones:
            break
        botones[0].click().run()
        assert at.selectbox(key="paciente").value == pid   # sigue en el mismo paciente
    assert not at.exception
