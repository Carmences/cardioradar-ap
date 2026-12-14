"""Exportación de la propuesta como recursos FHIR R4 en estado de borrador.

Cada elemento autorizable se traduce al recurso que una historia clínica esperaría:
petición de analítica → ServiceRequest (con códigos LOINC); consulta, revisión, ficha y
verificación → Task; interconsulta → ServiceRequest; el grado → RiskAssessment.
Nada sale como orden activa: status «draft», intent «proposal».

Es una estructura de referencia; no se ha validado contra un servidor FHIR.
"""
from __future__ import annotations

from datetime import date, timedelta

from .ajustes import auxiliares, marcadores, perfiles_peticion
from .dominio import Resultado

LOINC = "http://loinc.org"


def _codigos(perfil: str) -> list[dict]:
    """Códigos LOINC de los marcadores que cubre un perfil de petición."""
    out = []
    for m in marcadores() + auxiliares():
        if m.get("perfil_peticion") == perfil and m.get("loinc"):
            out.append({"system": LOINC, "code": m["loinc"].split()[0], "display": m["nombre"]})
    return out


def _nota(item) -> list[dict]:
    return [{"text": f"Motivo: {m}"} for m in item.motivos] + [{"text": f"Fuente: {f}"} for f in item.fuentes]


def bundle(r: Resultado, hoy: date) -> dict:
    sujeto, textos = {"reference": f"Patient/{r.id}"}, perfiles_peticion()
    recursos: list[dict] = [{
        "resourceType": "RiskAssessment", "status": "preliminary" if r.riesgo.confianza != "C" else "final",
        "subject": sujeto, "occurrenceDateTime": hoy.isoformat(),
        "method": {"text": r.riesgo.modelo or "Criterio clínico ESC"},
        "prediction": [{"outcome": {"text": "Evento cardiovascular a 10 años"},
                        **({"probabilityDecimal": round(r.riesgo.riesgo_pct / 100, 3)} if r.riesgo.riesgo_pct is not None else {}),
                        "qualitativeRisk": {"text": r.riesgo.texto}, "rationale": "; ".join(r.riesgo.motivos)}]}]
    for item in r.propuesta.items:
        limite = (hoy + timedelta(days=item.plazo_dias)).isoformat() if item.plazo_dias else None
        if item.tipo == "PETICION":
            for perfil in item.pruebas:
                recursos.append({
                    "resourceType": "ServiceRequest", "status": "draft", "intent": "proposal", "subject": sujeto,
                    "category": [{"text": "Laboratorio"}],
                    "code": {"coding": _codigos(perfil), "text": textos[perfil]["texto"]},
                    **({"occurrencePeriod": {**({"start": item.no_antes_de.isoformat()} if item.no_antes_de else {}),
                                             **({"end": limite} if limite else {})}} if limite or item.no_antes_de else {}),
                    "note": _nota(item)})
        elif item.tipo == "INTERCONSULTA":
            recursos.append({"resourceType": "ServiceRequest", "status": "draft", "intent": "proposal", "subject": sujeto,
                             "category": [{"text": "Interconsulta"}], "code": {"text": " ".join(item.detalle)},
                             "note": _nota(item)})
        else:
            recursos.append({
                "resourceType": "Task", "status": "draft", "intent": "proposal", "for": sujeto,
                "code": {"text": item.titulo}, "description": " ".join(item.detalle),
                "performerType": [{"text": "Medicina" if item.autoriza == "MED" else "Enfermería"}],
                **({"restriction": {"period": {"end": limite}}} if limite else {}), "note": _nota(item)})
    return {"resourceType": "Bundle", "type": "collection",
            "entry": [{"resource": recurso} for recurso in recursos]}
