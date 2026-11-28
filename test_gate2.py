"""Autochequeo de los 4 criterios no compensables del Gate 2.

Correr:  python -m pytest test_gate2.py -v
Usa el servicio real con proveedor `mock` y un índice temporal: no necesita llave ni red.
"""

import logging
from pathlib import Path

import pytest
from langchain_core.documents import Document
from langgraph.types import Command

from src.cliente import ProveedorMock
from src.indexacion import indexar
from src.rag import ServicioRAG
from src.supervision import crear_supervision

RAIZ = Path(__file__).resolve().parent
CORREO = "ana.perez@example.com"
PREGUNTA = "¿Cómo se calcula la mediana? Mi correo es " + CORREO


@pytest.fixture
def servicio(tmp_path):
    almacen, _, _ = indexar(str(RAIZ / "corpus" / "semilla"), tmp_path / "indice")
    return ServicioRAG(almacen, ProveedorMock(), ruta_consumo=tmp_path / "consumo.jsonl")


def test_1_pipeline_sin_excepciones(servicio):
    resultado = servicio.responder(PREGUNTA)
    assert resultado["respuesta"].strip(), "el servicio devolvió una respuesta vacía"
    assert "No pude completar" not in resultado["respuesta"], "el servicio cayó en el camino de error"


def test_2_respuesta_cita_fuente(servicio):
    resultado = servicio.responder(PREGUNTA)
    assert resultado["fuentes"], "el servicio no devolvió ninguna fuente"
    assert any(f in resultado["respuesta"] for f in resultado["fuentes"]), "la respuesta no menciona su fuente"


def test_3_logs_sin_contenido_crudo(servicio, caplog):
    logger = logging.getLogger("servicio_rag")
    logger.propagate = True  # para que caplog vea lo mismo que se escribe a stdout
    with caplog.at_level(logging.DEBUG, logger="servicio_rag"):
        servicio.responder(PREGUNTA)
    texto_logs = " ".join(r.getMessage() + " " + str(r.__dict__) for r in caplog.records)
    assert caplog.records, "no se registró ningún evento"
    assert CORREO not in texto_logs, "un dato sensible aparece en los logs"
    assert PREGUNTA not in texto_logs, "la consulta completa aparece en los logs"


def test_4_supervision_pausa_y_reanuda(tmp_path):
    llamadas = []
    app, entrada = crear_supervision(
        aplicar=lambda carpeta, directorio, ids: llamadas.append(ids) or len(ids),
        nuevos_fn=lambda carpeta, directorio: [Document(page_content="material nuevo", metadata={"fuente": "x.md"}, id="id-1")],
    )
    config = {"configurable": {"thread_id": "test-gate2"}}
    pausado = app.invoke(entrada, config=config)
    assert "__interrupt__" in pausado, "el grafo no se detuvo en el punto de supervisión"
    assert llamadas == [], "se indexó antes de que una persona aprobara"
    final = app.invoke(Command(resume=True), config=config)
    assert "__interrupt__" not in final, "el grafo sigue pausado después de reanudar"
    assert final["aprobado"] is True and final["nuevos"] == 1 and llamadas == [["id-1"]], "la decisión no quedó registrada"


@pytest.mark.parametrize("decision", [False, "no", "False", 0, {"aprobado": False}])
def test_4b_cualquier_cosa_que_no_sea_true_es_rechazo(decision):
    llamadas = []
    app, entrada = crear_supervision(
        aplicar=lambda carpeta, directorio, ids: llamadas.append(ids) or len(ids),
        nuevos_fn=lambda carpeta, directorio: [Document(page_content="material nuevo", metadata={"fuente": "x.md"}, id="id-1")],
    )
    config = {"configurable": {"thread_id": f"rechazo-{decision!r}"}}
    app.invoke(entrada, config=config)
    final = app.invoke(Command(resume=decision), config=config)
    assert final["aprobado"] is False and final["nuevos"] == 0 and llamadas == [], "un rechazo terminó indexando"
