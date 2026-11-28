import pytest

from src.cliente import (ErrorAutenticacion, ErrorLimiteDeUso, ErrorProveedor, ProveedorMock, calcular_costo,
                         clasificar_http, con_reintento, crear_proveedor)


def fallar_n_veces(n, error):
    estado = {"llamadas": 0}

    def funcion():
        estado["llamadas"] += 1
        if estado["llamadas"] <= n:
            raise error
        return "ok"

    return funcion, estado


def test_reintenta_limite_de_uso_con_espera_creciente():
    funcion, estado = fallar_n_veces(3, ErrorLimiteDeUso("429"))
    esperas = []
    assert con_reintento(funcion, intentos=4, espera_base=2, dormir=esperas.append) == "ok"
    assert esperas == [2, 4, 8] and estado["llamadas"] == 4


def test_reintenta_error_del_proveedor():
    funcion, _ = fallar_n_veces(1, ErrorProveedor("503"))
    assert con_reintento(funcion, dormir=lambda s: None) == "ok"


def test_no_reintenta_autenticacion():
    funcion, estado = fallar_n_veces(5, ErrorAutenticacion("401"))
    with pytest.raises(ErrorAutenticacion):
        con_reintento(funcion, dormir=lambda s: None)
    assert estado["llamadas"] == 1


def test_no_reintenta_value_error():
    funcion, estado = fallar_n_veces(5, ValueError("mala petición"))
    with pytest.raises(ValueError):
        con_reintento(funcion, dormir=lambda s: None)
    assert estado["llamadas"] == 1


def test_agota_intentos_y_propaga():
    funcion, estado = fallar_n_veces(10, ErrorLimiteDeUso("429"))
    with pytest.raises(ErrorLimiteDeUso):
        con_reintento(funcion, intentos=3, dormir=lambda s: None)
    assert estado["llamadas"] == 3


@pytest.mark.parametrize("codigo,esperado", [(401, ErrorAutenticacion), (403, ErrorAutenticacion), (429, ErrorLimiteDeUso),
                                              (503, ErrorProveedor), (400, ValueError)])
def test_clasifica_codigos_http(codigo, esperado):
    assert isinstance(clasificar_http(codigo), esperado)
    assert clasificar_http(200) is None


def test_costo_mock_es_cero_y_proveedor_desconocido_falla():
    assert calcular_costo(ProveedorMock(), 1000, 1000) == 0.0
    with pytest.raises(ValueError):
        crear_proveedor("inexistente")
