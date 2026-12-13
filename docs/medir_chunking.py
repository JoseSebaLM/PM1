"""Compara estrategias de chunking sobre el corpus: tamaño fijo vs recursivo, y solapes 0 / 60 / 120.

Uso:  python -m docs.medir_chunking
Mide, con las mismas preguntas de docs/casos_evaluacion*.json, precisión y exhaustividad con k=2, y cuántos
fragmentos terminan cortados a mitad de oración. Escribe docs/medicion_chunking.json.
Sin corpus/demre solo mide la semilla; con DEMRE local mide ambos conjuntos.
"""

import json
import os
import re
import tempfile

from langchain_text_splitters import CharacterTextSplitter, RecursiveCharacterTextSplitter

from src import indexacion
from src.recuperacion import evaluar_recuperacion

CONJUNTOS = {"semilla": json.load(open("docs/casos_evaluacion.json", encoding="utf-8"))}
if os.path.isdir("corpus/demre") and os.path.exists("docs/casos_evaluacion_demre.json"):
    CONJUNTOS["demre"] = json.load(open("docs/casos_evaluacion_demre.json", encoding="utf-8"))

ESTRATEGIAS = {
    "fijo_500_solape_0": lambda: CharacterTextSplitter(separator="", chunk_size=500, chunk_overlap=0),
    "recursivo_500_solape_0": lambda: RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=0),
    "recursivo_500_solape_60": lambda: RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=60),
    "recursivo_500_solape_120": lambda: RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=120),
}


def cortados(fragmentos):
    """Fragmentos que no terminan en un cierre de oración (aprox. de 'corte a mitad de idea')."""
    return sum(1 for f in fragmentos if not re.search(r"[.!?:)\]]\s*$", f.page_content.strip()))


resultados = []
docs = indexacion.cargar_corpus("corpus")
for nombre, crear in ESTRATEGIAS.items():
    fragmentos = [f for f in crear().split_documents(docs) if len(indexacion._tokens(f.page_content)) >= 5]
    for f in fragmentos:
        f.id = indexacion.hashlib.sha1((f.metadata["fuente"] + f.page_content).encode()).hexdigest()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        almacen = indexacion.abrir_indice(tmp, indexacion.EmbeddingsLocales())
        almacen.add_documents(fragmentos, ids=[f.id for f in fragmentos])
        for conjunto, casos in CONJUNTOS.items():
            r = evaluar_recuperacion(almacen, casos, k=2)
            resultados.append({"estrategia": nombre, "conjunto": conjunto, "fragmentos": len(fragmentos), "cortados_a_mitad_de_idea": cortados(fragmentos),
                               "precision_k2": r["precision_media"], "exhaustividad_k2": r["exhaustividad_media"]})
            print(resultados[-1])

with open("docs/medicion_chunking.json", "w", encoding="utf-8") as archivo:
    json.dump(resultados, archivo, ensure_ascii=False, indent=2)
