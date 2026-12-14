"""SCORE2, SCORE2-OP y SCORE2-Diabetes con los coeficientes publicados.

Fuentes:
  SCORE2 (40-69 años): SCORE2 working group, Eur Heart J 2021;42:2439.
  SCORE2-OP (>=70 años): SCORE2-OP working group, Eur Heart J 2021;42:2455
      (coeficientes y escalas contrastados con el paquete RiskScorescvd de CRAN).
  SCORE2-Diabetes (diabetes tipo 2, 40-69 años): Eur Heart J 2023;44:2544, material suplementario.
Todas devuelven el riesgo a 10 años de evento cardiovascular mortal o no mortal, en %.
"""
from __future__ import annotations

from math import exp, log

from ..unidades import colesterol_mmol, hba1c_ifcc

# (scale1, scale2) por región y sexo
_ESCALA = {
    "baja": {"H": (-0.5699, 0.7476), "M": (-0.7380, 0.7019)},
    "moderada": {"H": (-0.1565, 0.8009), "M": (-0.3143, 0.7701)},
    "alta": {"H": (0.3207, 0.9360), "M": (0.5710, 0.9369)},
    "muy alta": {"H": (0.5836, 0.8294), "M": (0.9412, 0.8329)},
}
_ESCALA_OP = {
    "baja": {"H": (-0.34, 1.19), "M": (-0.52, 1.01)},
    "moderada": {"H": (0.01, 1.25), "M": (-0.10, 1.10)},
    "alta": {"H": (0.08, 1.15), "M": (0.38, 1.09)},
    "muy alta": {"H": (0.05, 0.70), "M": (0.38, 0.69)},
}


def _recalibrar(r0: float, escala: tuple[float, float]) -> float:
    s1, s2 = escala
    return 1 - exp(-exp(s1 + s2 * log(-log(1 - r0))))


def score2(edad, sexo, fumador, pas, ct_mg, hdl_mg, region="baja") -> float:
    """SCORE2 para personas de 40 a 69 años sin diabetes."""
    a, s = (edad - 60) / 5, 1 if fumador else 0
    sb, tc, hd = (pas - 120) / 20, colesterol_mmol(ct_mg) - 6, (colesterol_mmol(hdl_mg) - 1.3) / 0.5
    if sexo == "H":
        lp = (0.3742*a + 0.6012*s + 0.2777*sb + 0.1458*tc - 0.2698*hd
              - 0.0755*a*s - 0.0255*a*sb - 0.0281*a*tc + 0.0426*a*hd)
        r0 = 1 - 0.9605 ** exp(lp)
    else:
        lp = (0.4648*a + 0.7744*s + 0.3131*sb + 0.1002*tc - 0.2606*hd
              - 0.1088*a*s - 0.0277*a*sb - 0.0226*a*tc + 0.0613*a*hd)
        r0 = 1 - 0.9776 ** exp(lp)
    return round(100 * _recalibrar(r0, _ESCALA[region][sexo]), 1)


def score2_op(edad, sexo, fumador, pas, ct_mg, hdl_mg, diabetes=False, region="baja") -> float:
    """SCORE2-OP para personas de 70 años o más. Incluye la diabetes como predictor."""
    a, s, d = edad - 73, 1 if fumador else 0, 1 if diabetes else 0
    sb, tc, hd = pas - 150, colesterol_mmol(ct_mg) - 6, colesterol_mmol(hdl_mg) - 1.4
    if sexo == "H":
        lp = (0.0634*a + 0.4245*d + 0.3524*s + 0.0094*sb + 0.0850*tc - 0.3564*hd
              - 0.0174*a*d - 0.0247*a*s - 0.0005*a*sb + 0.0073*a*tc + 0.0091*a*hd)
        r0 = 1 - 0.7576 ** exp(lp - 0.0929)
    else:
        lp = (0.0789*a + 0.6010*d + 0.4921*s + 0.0102*sb + 0.0605*tc - 0.3040*hd
              - 0.0107*a*d - 0.0255*a*s - 0.0004*a*sb - 0.0009*a*tc + 0.0154*a*hd)
        r0 = 1 - 0.8082 ** exp(lp - 0.229)
    return round(100 * _recalibrar(r0, _ESCALA_OP[region][sexo]), 1)


def score2_diabetes(edad, sexo, fumador, pas, ct_mg, hdl_mg, edad_dx, hba1c_pct, fge,
                    region="baja") -> float:
    """SCORE2-Diabetes para diabetes tipo 2 de 40 a 69 años.

    HbA1c entra en % y se convierte a mmol/mol; el FGe es el de CKD-EPI por creatinina.
    """
    a, s = (edad - 60) / 5, 1 if fumador else 0
    sb, tc, hd = (pas - 120) / 20, colesterol_mmol(ct_mg) - 6, (colesterol_mmol(hdl_mg) - 1.3) / 0.5
    dx, hb = (edad_dx - 50) / 5, (hba1c_ifcc(hba1c_pct) - 31) / 9.34
    lg = (log(fge) - 4.5) / 0.15
    if sexo == "H":
        lp = (0.5368*a + 0.4774*s + 0.1322*sb + 0.6457 + 0.1102*tc - 0.1087*hd
              - 0.0672*a*s - 0.0268*a*sb - 0.0983*a - 0.0181*a*tc + 0.0095*a*hd
              - 0.0998*dx + 0.0955*hb - 0.0591*lg + 0.0058*lg*lg - 0.0134*hb*a + 0.0115*lg*a)
        r0 = 1 - 0.9605 ** exp(lp)
    else:
        lp = (0.6624*a + 0.6139*s + 0.1421*sb + 0.8096 + 0.1127*tc - 0.1568*hd
              - 0.1122*a*s - 0.0167*a*sb - 0.1272*a - 0.0200*a*tc + 0.0186*a*hd
              - 0.1180*dx + 0.1173*hb - 0.0640*lg + 0.0062*lg*lg - 0.0196*hb*a + 0.0169*lg*a)
        r0 = 1 - 0.9776 ** exp(lp)
    return round(100 * _recalibrar(r0, _ESCALA[region][sexo]), 1)
