"""Servicio RAG de PM1 (Gate 2): indexar, recuperar y responder con cita de fuente.

Uso:
  python servicio_rag.py                        responde una pregunta de ejemplo
  python servicio_rag.py "¿Qué es la mediana?"  responde tu pregunta
  python servicio_rag.py --indexar              indexa material nuevo de corpus/ CON aprobación humana
  python servicio_rag.py --evaluar              mide precisión y exhaustividad de la recuperación

Proveedor del modelo: variable LLM_PROVEEDOR = mock (por defecto, sin costo) | deepseek | gemini.
Primera corrida: si el índice está vacío se indexa solo corpus/semilla (material revisado y versionado).
Cualquier otro material nuevo (por ejemplo corpus/demre) exige la aprobación de una persona.
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent
load_dotenv(RAIZ / ".env")

from langgraph.types import Command  # noqa: E402

from src.indexacion import CARPETA_CORPUS, CARPETA_CORPUS_VERSIONADO, CARPETA_INDICE, abrir_indice, contar, indexar  # noqa: E402
from servicio.cadena import comprobar_fundamentacion  # noqa: E402
from src.rag import ServicioRAG  # noqa: E402
from src.recuperacion import evaluar_recuperacion, guardar_evaluacion  # noqa: E402
from src.supervision import crear_supervision  # noqa: E402

PREGUNTA_DE_EJEMPLO = "¿Cómo se calcula la mediana de un conjunto de datos?"
FLAGS = {"--indexar", "--evaluar"}


def asegurar_indice():
    """Abre el índice; si está vacío, lo arma con el corpus versionado (primera corrida)."""
    almacen = abrir_indice(CARPETA_INDICE)
    if contar(almacen) == 0:
        _, nuevos, total = indexar(CARPETA_CORPUS_VERSIONADO, CARPETA_INDICE, raiz=CARPETA_CORPUS)
        print(f"Primera corrida: {nuevos} fragmentos del corpus versionado indexados ({total} en total).")
    else:
        print(f"Índice listo: {contar(almacen)} fragmentos.")
    return abrir_indice(CARPETA_INDICE)


def indexar_con_aprobacion():
    """Indexa material nuevo solo si una persona aprueba (punto de supervisión humana)."""
    app, entrada = crear_supervision()
    config = {"configurable": {"thread_id": "indexacion-cli"}}
    pausado = app.invoke(entrada, config=config)
    if "__interrupt__" not in pausado:
        print("No hay nada que aprobar.")
        return 0
    resumen = pausado["__interrupt__"][0].value["resumen"]
    print(f"Material nuevo por indexar: {resumen['fragmentos_nuevos']} fragmentos.")
    for fuente, cantidad in resumen["por_archivo"].items():
        print(f"  - {fuente}: {cantidad}")
    if resumen["sospechosos"]:
        print("  ATENCIÓN, con patrones sospechosos de inyección:", ", ".join(resumen["sospechosos"]))
    if resumen["fragmentos_nuevos"] == 0:
        print("Índice al día.")
        return 0
    try:
        respuesta = input("¿Aprobar la indexación? [s/N] ").strip().lower() == "s"
    except EOFError:
        respuesta = False  # sin persona al teclado no se aprueba nada
    final = app.invoke(Command(resume=respuesta), config=config)
    print(f"Indexación {'aprobada' if respuesta else 'rechazada'}: {final['nuevos']} fragmentos agregados.")
    return 0


def evaluar(almacen):
    conjuntos = [(RAIZ / "docs/casos_evaluacion.json", "semilla")]
    demre = RAIZ / "docs/casos_evaluacion_demre.json"
    if (RAIZ / "corpus/demre").is_dir() and demre.exists():
        conjuntos.append((demre, "demre"))
    for ruta, nombre in conjuntos:
        resultado = evaluar_recuperacion(almacen, json.loads(ruta.read_text(encoding="utf-8")))
        resultado["conjunto"] = nombre
        guardar_evaluacion(resultado, RAIZ / "docs/resultados_evaluacion.json")
        print(f"[{nombre}] Precisión@{resultado['k']}: {resultado['precision_media']} | Exhaustividad@{resultado['k']}: {resultado['exhaustividad_media']}")
    return 0


def main(argumentos):
    desconocidos = [a for a in argumentos if a.startswith("--") and a not in FLAGS]
    if desconocidos:
        print(f"Opción desconocida: {desconocidos[0]}. Opciones: {', '.join(sorted(FLAGS))}")
        return 2
    if "--indexar" in argumentos:
        return indexar_con_aprobacion()
    almacen = asegurar_indice()
    if "--evaluar" in argumentos:
        return evaluar(almacen)
    pregunta = " ".join(argumentos) or PREGUNTA_DE_EJEMPLO
    resultado = ServicioRAG(almacen, verificador=comprobar_fundamentacion).responder(pregunta)
    print("---")
    print("respuesta final:", resultado["respuesta"])
    print("fuentes:", ", ".join(resultado["fuentes"]) or "(ninguna)")
    print(f"costo estimado: {resultado['costo_usd']:.6f} USD")
    if resultado["error"]:
        print("La consulta terminó con un error controlado (revisa los logs).")
        return 2
    print("Proceso terminado sin errores.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as error:  # criterio no compensable 1: nada de Traceback hacia la persona
        print(f"No se pudo completar la operación: {type(error).__name__}: {str(error)[:200]}")
        sys.exit(1)
