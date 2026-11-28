"""Mide recuperación (k y tamaño de fragmento), latencia y costo del flujo RAG.

Uso:  python -m docs.medir_rag
Las corridas usan el proveedor `mock`, por lo que el costo real es 0: la columna
`costo_proyectado_usd` aplica las tarifas de Gemini y DeepSeek a los tokens medidos
y es una PROYECCIÓN, no una factura.
"""

import json
import tempfile
import time

from src import indexacion
from src.cliente import ProveedorMock, TARIFAS
from src.rag import ServicioRAG
from src.recuperacion import evaluar_recuperacion

import os

CONJUNTOS = {}
with open("docs/casos_evaluacion.json", encoding="utf-8") as archivo:
    CONJUNTOS["semilla"] = json.load(archivo)
if os.path.isdir("corpus/demre") and os.path.exists("docs/casos_evaluacion_demre.json"):
    with open("docs/casos_evaluacion_demre.json", encoding="utf-8") as archivo:
        CONJUNTOS["demre"] = json.load(archivo)
CASOS = [c for conjunto in CONJUNTOS.values() for c in conjunto]

resultados = {"recuperacion": [], "flujo": {}}
for tamano in (300, 500, 800):
    with tempfile.TemporaryDirectory() as tmp:
        docs = indexacion.cargar_corpus("corpus")
        almacen = indexacion.abrir_indice(tmp)
        fragmentos = indexacion.fragmentar(docs, tamano=tamano, solape=60)
        almacen.add_documents(fragmentos, ids=[f.id for f in fragmentos])
        for k in (1, 2, 3, 4):
            for nombre, casos in CONJUNTOS.items():
                r = evaluar_recuperacion(almacen, casos, k=k)
                resultados["recuperacion"].append({"conjunto": nombre, "tamano_fragmento": tamano, "k": k, "fragmentos": len(fragmentos),
                                                   "precision": r["precision_media"], "exhaustividad": r["exhaustividad_media"]})

with tempfile.TemporaryDirectory() as tmp:
    almacen, _, _ = indexacion.indexar("corpus", tmp + "/i")
    servicio = ServicioRAG(almacen, ProveedorMock(), ruta_consumo=tmp + "/consumo.jsonl")
    tiempos, t_in, t_out = [], 0, 0
    for caso in CASOS:
        inicio = time.perf_counter()
        servicio.responder(caso["pregunta"])
        tiempos.append(time.perf_counter() - inicio)
    for linea in open(tmp + "/consumo.jsonl", encoding="utf-8"):
        registro = json.loads(linea)
        t_in += registro["tokens_entrada"]
        t_out += registro["tokens_salida"]
    n = len(CASOS)
    resultados["flujo"] = {
        "modo": "SIMULADO (proveedor mock, sin llamadas a API)",
        "consultas": n,
        "latencia_media_s": round(sum(tiempos) / n, 4),
        "latencia_max_s": round(max(tiempos), 4),
        "tokens_entrada_medios": round(t_in / n),
        "tokens_salida_medios": round(t_out / n),
        "costo_proyectado_usd_por_consulta": {
            nombre: round(t_in / n * TARIFAS[nombre][0] + t_out / n * TARIFAS[nombre][1], 8) for nombre in ("gemini", "deepseek")
        },
    }

with open("docs/medicion_rag.json", "w", encoding="utf-8") as archivo:
    json.dump(resultados, archivo, ensure_ascii=False, indent=2)
print(json.dumps(resultados, ensure_ascii=False, indent=2))
