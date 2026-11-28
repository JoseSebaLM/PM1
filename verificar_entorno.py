"""Comprueba que el entorno está listo antes de correr o entregar el servicio RAG.

Uso:  python verificar_entorno.py      (termina con código 1 si falta algo)
"""

import os
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

PAQUETES = ["requests", "python-dotenv", "pypdf", "chromadb", "langchain-core", "langchain-chroma",
            "langchain-text-splitters", "langgraph", "pytest"]
RAIZ = Path(__file__).resolve().parent
INDICE_DIR = RAIZ / "indice_gate2"

try:
    from dotenv import load_dotenv

    load_dotenv(RAIZ / ".env")
except ImportError:
    pass

problemas = []
print("Python:", sys.version.split()[0])
if sys.version_info < (3, 11):
    problemas.append("usar Python 3.11 o superior")

for paquete in PAQUETES:
    try:
        print(f"{paquete}: {version(paquete)}")
    except PackageNotFoundError:
        print(f"{paquete}: NO instalado")
        problemas.append(f"instalar {paquete} (pip install -r requirements.txt)")

proveedor = os.getenv("LLM_PROVEEDOR", "mock")
print("LLM_PROVEEDOR:", proveedor)
llaves = {"gemini": "GEMINI_API_KEY", "deepseek": "DEEPSEEK_API_KEY"}
if proveedor in llaves:
    estado = "definida" if os.getenv(llaves[proveedor]) else "FALTA"
    print(f"{llaves[proveedor]}: {estado}")  # nunca se imprime el valor de la llave
    if estado == "FALTA":
        problemas.append(f"definir {llaves[proveedor]} en el archivo .env")

if INDICE_DIR.is_dir() and any(INDICE_DIR.iterdir()):
    print(f"indice en {INDICE_DIR.name}/: ok")
else:
    print(f"indice en {INDICE_DIR.name}/: aún no existe (se crea en la primera corrida de servicio_rag.py, unos segundos)")

print()
if problemas:
    print("Pendiente: " + "; ".join(problemas))
    sys.exit(1)
print("Entorno listo")
