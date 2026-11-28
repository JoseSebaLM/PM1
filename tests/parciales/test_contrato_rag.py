"""Contrato de ServicioRAG.responder: el servicio HTTP depende de estas claves."""

from pathlib import Path

from src.cliente import ProveedorMock
from src.indexacion import indexar
from src.rag import ServicioRAG

SEMILLA = str(Path(__file__).resolve().parents[2] / "corpus" / "semilla")


def crear(tmp_path):
    almacen, _, _ = indexar(SEMILLA, tmp_path / "indice")
    return ServicioRAG(almacen, ProveedorMock(), ruta_consumo=tmp_path / "consumo.jsonl")


def test_contrato_resultado_tiene_las_cinco_claves(tmp_path):
    r = crear(tmp_path).responder("¿Qué es la mediana?")
    assert set(r) == {"respuesta", "fuentes", "trace_id", "costo_usd", "error"}


def test_contrato_pregunta_invalida_no_marca_error(tmp_path):
    r = crear(tmp_path).responder("")
    assert r["fuentes"] == [] and r["error"] is False


def test_contrato_con_fuentes_la_respuesta_cita_alguna(tmp_path):
    r = crear(tmp_path).responder("¿Cómo se calcula la mediana de un conjunto de datos?")
    assert r["fuentes"] and any(f in r["respuesta"] for f in r["fuentes"])
