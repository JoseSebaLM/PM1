"""REQUIERE DOCKER. Levanta compose y corre los escenarios de escenarios.py por HTTP contra el contenedor. No verificado por el agente."""

import subprocess
import sys
from pathlib import Path

import escenarios

RAIZ = Path(__file__).resolve().parent


def main():
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        print("FALLA    Docker no responde: abre Docker Desktop y repite")
        print("0 de 1 comprobaciones cumplidas")
        return 1
    subir = subprocess.run(["docker", "compose", "up", "-d", "--build", "--wait"], cwd=RAIZ, capture_output=True, text=True)
    try:
        res = escenarios.ejecutar("http://localhost:8000") if subir.returncode == 0 else []
    finally:
        subprocess.run(["docker", "compose", "down"], cwd=RAIZ, capture_output=True)
    categorias = {e["categoria"] for e, _, _ in res}
    r = [("EJEC-1 el stack levanta", subir.returncode == 0), ("EJEC-2 diez o más escenarios", len(res) >= 10),
         ("EJEC-3 cuatro o más categorías, con fuera de alcance, error esperado y control", len(categorias) >= 4 and {"fuera de alcance", "error esperado", "control"} <= categorias),
         ("EJEC-4 todos los escenarios cumplen por HTTP contra el contenedor", bool(res) and all(ok for _, ok, _ in res)),
         ("EJEC-5 docs/bitacora_ajustes.md tiene dos iteraciones", (RAIZ / "docs" / "bitacora_ajustes.md").read_text(encoding="utf-8").count("## Iteración") >= 2)]
    for n, ok in r:
        print(("cumplida " if ok else "FALLA    ") + n)
    c = sum(ok for _, ok in r)
    print(f"{c} de {len(r)} comprobaciones cumplidas")
    return 0 if c == len(r) else 1


if __name__ == "__main__":
    sys.exit(main())
