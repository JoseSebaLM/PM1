"""Contrato de la API: lo que otro sistema puede esperar de las respuestas."""

import pytest
from pydantic import ValidationError

from servicio.esquemas import ConsultaEntrada, ConsultaSalida, ErrorSalida


def test_contrato_entrada_acepta_pregunta_normal():
    assert ConsultaEntrada(pregunta="¿Qué es la moda?").pregunta == "¿Qué es la moda?"


@pytest.mark.parametrize("pregunta", ["", "   ", "a" * 2001])
def test_contrato_entrada_rechaza_invalidas(pregunta):
    with pytest.raises(ValidationError):
        ConsultaEntrada(pregunta=pregunta)


def test_contrato_entrada_rechaza_campos_extra():
    with pytest.raises(ValidationError):
        ConsultaEntrada(pregunta="hola", otro=1)


def test_contrato_salida_tiene_los_cuatro_campos():
    assert set(ConsultaSalida.model_fields) == {"respuesta", "fuentes", "trace_id", "proveedor"}


def test_contrato_de_error_tiene_codigo_y_mensaje():
    assert set(ErrorSalida.model_json_schema()["$defs"]["ErrorDetalle"]["properties"]) == {"codigo", "mensaje"}
