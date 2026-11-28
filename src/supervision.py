"""Punto de supervisión humana sobre la acción de mayor riesgo (Bloque 32).

Acción de mayor riesgo del sistema: incorporar material nuevo al índice. Un documento
envenenado o con matemática errónea llegaría a todos los estudiantes. Por eso el grafo
se detiene con `interrupt()` y solo indexa si una persona aprueba (`Command(resume=True)`).

Qué se aprueba es exactamente lo que se mostró: `preparar` calcula los fragmentos nuevos y sus
ids, y `aplicar` indexa solo esos ids. Un archivo agregado después de la pausa queda fuera.
La pausa vive en memoria (`InMemorySaver`): sirve mientras el proceso siga corriendo.
"""

from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt  # noqa: F401  (Command lo usa quien invoca)

from src.indexacion import CARPETA_CORPUS, CARPETA_INDICE, abrir_indice, fragmentos_nuevos, indexar
from src.seguridad import detectar_inyeccion


class Estado(TypedDict):
    carpeta: str
    directorio: str
    resumen: dict
    ids_a_aprobar: list
    aprobado: bool
    nuevos: int


def decision_es_aprobacion(decision):
    """Solo `True` (o `{"aprobado": True}`) aprueba. Cualquier otro valor se trata como rechazo."""
    if isinstance(decision, dict):
        decision = decision.get("aprobado")
    return decision is True


def crear_supervision(aplicar=None, nuevos_fn=None):
    """Compila el grafo.

    `aplicar(carpeta, directorio, ids)` hace la indexación real y `nuevos_fn(carpeta, directorio)` lista los
    fragmentos por aprobar; ambos son inyectables en pruebas.
    """
    aplicar = aplicar or (lambda carpeta, directorio, ids: indexar(carpeta, directorio, ids_aprobados=set(ids))[1])
    nuevos_fn = nuevos_fn or (lambda carpeta, directorio: fragmentos_nuevos(carpeta, abrir_indice(directorio)))

    def preparar(estado: Estado):
        nuevos = nuevos_fn(estado["carpeta"], estado["directorio"])
        por_fuente = {}
        for f in nuevos:
            por_fuente[f.metadata["fuente"]] = por_fuente.get(f.metadata["fuente"], 0) + 1
        sospechosos = sorted({f.metadata["fuente"] for f in nuevos if detectar_inyeccion(f.page_content)})
        return {
            "ids_a_aprobar": [f.id for f in nuevos],
            "resumen": {"fragmentos_nuevos": len(nuevos), "por_archivo": por_fuente, "sospechosos": sospechosos},
        }

    def supervisar(estado: Estado):
        # Aquí el grafo se detiene hasta que una persona decida
        decision = interrupt({"motivo": "aprobar indexación de material nuevo", "resumen": estado["resumen"]})
        return {"aprobado": decision_es_aprobacion(decision)}

    def aplicar_si_aprobado(estado: Estado):
        if not estado["aprobado"] or not estado["ids_a_aprobar"]:
            return {"nuevos": 0}
        return {"nuevos": aplicar(estado["carpeta"], estado["directorio"], estado["ids_a_aprobar"])}

    grafo = StateGraph(Estado)
    grafo.add_node("preparar", preparar)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar_si_aprobado)
    grafo.add_edge(START, "preparar")
    grafo.add_edge("preparar", "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    app = grafo.compile(checkpointer=InMemorySaver())
    entrada = {"carpeta": CARPETA_CORPUS, "directorio": CARPETA_INDICE, "resumen": {}, "ids_a_aprobar": [], "aprobado": False, "nuevos": 0}
    return app, entrada
