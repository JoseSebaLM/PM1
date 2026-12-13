"""REQUIERE DOCKER. Levanta compose, comprueba api e interfaz sanas y las apaga. No verificado en el entorno de desarrollo del agente."""

import os
import subprocess
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent


def compose(*args):
    return subprocess.run(["docker", "compose", *args], cwd=RAIZ, capture_output=True, text=True)


def main():
    load_dotenv(RAIZ / ".env")  # compose lee .env: el verificador debe esperar el mismo proveedor (el entorno manda si ya esta definido)
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        print("FALLA    Docker no responde: abre Docker Desktop y repite")
        print("0 de 1 comprobaciones cumplidas")
        return 1
    r = []
    try:
        r.append(("STACK-1 docker compose up -d --build --wait", compose("up", "-d", "--build", "--wait").returncode == 0))
        salud = httpx.get("http://localhost:8000/salud", timeout=5)
        esperado = os.getenv("LLM_PROVEEDOR", "mock")  # el que se configuró; mock por omisión
        r.append((f"STACK-2 la API responde en el puerto 8000 con el proveedor configurado ({esperado})", salud.status_code == 200 and salud.json()["proveedor"] == esperado))
        r.append(("STACK-3 la interfaz responde en el puerto 8001", httpx.get("http://localhost:8001/", timeout=5).status_code == 200))
        r.append(("STACK-4 la interfaz llega a la API", httpx.get("http://localhost:8001/api/salud", timeout=5).json().get("estado") == "ok"))
        r.append(("STACK-5 dos servicios sanos", compose("ps", "--format", "json").stdout.count("healthy") >= 2))
    except Exception as error:  # httpx o docker: se informa el tipo, no la traza
        r.append((f"STACK error {type(error).__name__}", False))
    finally:
        compose("down")
    for n, ok in r:
        print(("cumplida " if ok else "FALLA    ") + n)
    c = sum(ok for _, ok in r)
    print(f"{c} de {len(r)} comprobaciones cumplidas")
    return 0 if c == len(r) else 1


if __name__ == "__main__":
    sys.exit(main())
