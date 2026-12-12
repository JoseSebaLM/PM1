"""REQUIERE DOCKER. Ejecuta los escenarios contra compose y escribe la zona automática de docs/registro_ejecucion.md."""

import subprocess
import sys
import time
from pathlib import Path

import httpx

import escenarios

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "docs" / "registro_ejecucion.md"
INICIO, FIN = "<!-- AUTOMATICO -->", "<!-- /AUTOMATICO -->"
MANUAL = "\n## Observaciones (a mano)\n\n- Qué se vio al correrlo:\n\n## Qué cambió desde la última vez\n\n- \n\n## Pendientes\n\n- \n"


def commit():
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else "sin-git"


def main():
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        print("Docker no responde: abre Docker Desktop y repite")
        return 1
    subprocess.run(["docker", "compose", "up", "-d", "--build", "--wait"], cwd=RAIZ, capture_output=True)
    try:
        proveedor = httpx.get("http://localhost:8000/salud", timeout=5).json()["proveedor"]
        res = escenarios.ejecutar("http://localhost:8000")
    finally:
        subprocess.run(["docker", "compose", "down"], cwd=RAIZ, capture_output=True)
    filas = "\n".join(f"| {e['id']} | {e['categoria']} | {e['nombre']} | {r.estado} | {'cumplido' if ok else 'FALLA'} |" for e, ok, r in res)
    auto = (f"{INICIO}\nFecha: {time.strftime('%Y-%m-%d %H:%M')}. Commit: {commit()}. Modelo: {"SIMULADO (mock)" if proveedor == "mock" else f"REAL ({proveedor})"}, ver docs/respaldos.md.\n\n"
            f"| ID | Categoría | Escenario | Estado | Resultado |\n|---|---|---|---|---|\n{filas}\n\n{sum(ok for _, ok, _ in res)} de {len(res)} escenarios cumplidos.\n{FIN}\n")
    manual = RUTA.read_text(encoding="utf-8").split(FIN, 1)[1] if RUTA.exists() and FIN in RUTA.read_text(encoding="utf-8") else MANUAL
    RUTA.write_text("# Registro de ejecución\n\n" + auto + manual, encoding="utf-8")
    print("docs/registro_ejecucion.md escrito")
    return 0


if __name__ == "__main__":
    sys.exit(main())
