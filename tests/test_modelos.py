"""Los modelos publicados se reproducen tal cual."""
import pytest

from cardioradar.modelos import le8, renal, score2
from cardioradar.unidades import colesterol_mmol

CT, HDL = 5.5 * 38.67, 1.3 * 38.67      # el ejemplo del artículo está en mmol/L


@pytest.mark.parametrize("sexo, region, esperado", [("H", "baja", 5.9), ("H", "muy alta", 14.0),
                                                    ("M", "baja", 4.2), ("M", "muy alta", 13.7)])
def test_score2_reproduce_los_ejemplos_publicados(sexo, region, esperado):
    assert score2.score2(50, sexo, True, 140, CT, HDL, region) == pytest.approx(esperado, abs=0.05)


def test_score2_es_monotono_en_sus_factores():
    base = score2.score2(55, "H", False, 130, 200, 50)
    assert score2.score2(60, "H", False, 130, 200, 50) > base
    assert score2.score2(55, "H", True, 130, 200, 50) > base
    assert score2.score2(55, "H", False, 150, 200, 50) > base
    assert score2.score2(55, "H", False, 130, 200, 35) > base


def test_score2_diabetes_empeora_con_hba1c_y_con_peor_fge():
    base = score2.score2_diabetes(60, "H", False, 135, 190, 45, 50, 7.0, 80)
    assert score2.score2_diabetes(60, "H", False, 135, 190, 45, 50, 9.0, 80) > base
    assert score2.score2_diabetes(60, "H", False, 135, 190, 45, 50, 7.0, 45) > base


def test_conversion_de_colesterol():
    assert colesterol_mmol(38.67) == pytest.approx(1.0)


@pytest.mark.parametrize("fge, uacr, g, a, riesgo", [
    (95, 10, "G1", "A1", "bajo"), (65, 100, "G2", "A2", "moderado"), (50, 10, "G3a", "A1", "moderado"),
    (50, 100, "G3a", "A2", "alto"), (40, 10, "G3b", "A1", "alto"), (40, 100, "G3b", "A2", "muy alto"),
    (25, 10, "G4", "A1", "muy alto"), (95, 400, "G1", "A3", "alto"), (10, 10, "G5", "A1", "muy alto")])
def test_mapa_kdigo(fge, uacr, g, a, riesgo):
    assert (renal.categoria_g(fge), renal.categoria_a(uacr)) == (g, a)
    assert renal.riesgo_kdigo(fge, uacr).lower() == riesgo


def test_ckd_epi_valores_conocidos():
    # Mujer de 60 años con creatinina 1,0 mg/dL: en torno a 61 (2009) y 64 (2021)
    assert renal.ckd_epi_2009(1.0, 60, "M") == pytest.approx(61, abs=2)
    assert renal.ckd_epi_2021(1.0, 60, "M") == pytest.approx(64, abs=2)
    assert renal.ckd_epi_2009(2.0, 60, "M") < renal.ckd_epi_2009(1.0, 60, "M")


def test_le8_puntos_de_los_extremos():
    assert le8.actividad(150) == 100 and le8.actividad(0) == 0
    assert le8.sueno(8) == 100 and le8.sueno(3.5) == 0
    assert le8.nicotina("nunca") == 100 and le8.nicotina("actual") == 0
    assert le8.nicotina("exfumador", 6) > le8.nicotina("exfumador", 0.5)
