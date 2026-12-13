"""Mide recuperación (k y tamaño de fragmento), latencia y costo del flujo RAG.

Uso:  python -m docs.medir_rag
Usa el proveedor de LLM_PROVEEDOR (.env): con `mock` es una corrida SIMULADA (costo real 0);
con `deepseek` hace llamadas reales (unas 24, de centésimas de centavo cada una) y mide costo y
latencia reales. El campo `modo` del resultado lo declara. `costo_proyectado_usd` aplica las
tarifas de Gemini y DeepSeek a los tokens medidos: es una PROYECCIÓN, no una factura.
"""

import json
import tempfile
import time

from dotenv import load_dotenv

load_dotenv()  # antes de importar src.cliente: las tarifas y el proveedor leen el entorno

from src import indexacion  # noqa: E402
from src.cliente import TARIFAS, crear_proveedor  # noqa: E402
from src.rag import ServicioRAG  # noqa: E402
from src.recuperacion import evaluar_recuperacion  # noqa: E402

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
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        docs = indexacion.cargar_corpus("corpus")
        almacen = indexacion.abrir_indice(tmp)
        fragmentos = indexacion.fragmentar(docs, tamano=tamano, solape=60)
        almacen.add_documents(fragmentos, ids=[f.id for f in fragmentos])
        for k in (1, 2, 3, 4):
            for nombre, casos in CONJUNTOS.items():
                r = evaluar_recuperacion(almacen, casos, k=k)
                resultados["recuperacion"].append({"conjunto": nombre, "tamano_fragmento": tamano, "k": k, "fragmentos": len(fragmentos),
                                                   "precision": r["precision_media"], "exhaustividad": r["exhaustividad_media"]})

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    almacen, _, _ = indexacion.indexar("corpus", tmp + "/i")
    proveedor = crear_proveedor()
    servicio = ServicioRAG(almacen, proveedor, ruta_consumo=tmp + "/consumo.jsonl")
    tiempos, t_in, t_out, costo_real, errores = [], 0, 0, 0.0, 0
    for caso in CASOS:
        inicio = time.perf_counter()
        errores += bool(servicio.responder(caso["pregunta"])["error"])
        tiempos.append(time.perf_counter() - inicio)
    try:
        lineas_consumo = open(tmp + "/consumo.jsonl", encoding="utf-8").read().splitlines()
    except FileNotFoundError:
        lineas_consumo = []
    for linea in lineas_consumo:
        registro = json.loads(linea)
        t_in += registro["tokens_entrada"]
        t_out += registro["tokens_salida"]
        costo_real += registro["costo_usd"]
    n = len(CASOS)
    real = proveedor.nombre != "mock"
    resultados["flujo"] = {
        "modo": f"REAL (proveedor {proveedor.nombre}, modelo {proveedor.modelo})" if real else "SIMULADO (proveedor mock, sin llamadas a API)",
        "consultas": n,
        "consultas_con_error": errores,
        "costo_real_usd_total": round(costo_real, 8),
        "costo_real_usd_por_consulta": round(costo_real / n, 8),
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
