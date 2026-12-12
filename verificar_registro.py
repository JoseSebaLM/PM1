"""REQUIERE DOCKER para generarlo (registrar_ejecucion.py); este script solo lee el registro. Seis reglas."""

import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "docs" / "registro_ejecucion.md"


EVIDENCIA = {"docs/registro_ejecucion.md", "docs/gate3.md"}


def solo_evidencia(registrado):
    """Entre el commit registrado y el trabajo actual solo pueden cambiar los archivos de evidencia."""
    diff = subprocess.run(["git", "diff", "--name-only", registrado], cwd=RAIZ, capture_output=True, text=True)
    nuevos = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=RAIZ, capture_output=True, text=True)
    cambiados = set(diff.stdout.split()) | set(nuevos.stdout.split())
    return diff.returncode == 0 and cambiados <= EVIDENCIA


def main():
    t = RUTA.read_text(encoding="utf-8") if RUTA.exists() else ""
    resp = (RAIZ / "docs" / "respaldos.md").read_text(encoding="utf-8") if (RAIZ / "docs" / "respaldos.md").exists() else ""
    commit = re.search(r"Commit: (\w+)", t)
    actual = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    sucio = bool(subprocess.run(["git", "status", "--porcelain"], cwd=RAIZ, capture_output=True, text=True).stdout.strip())
    r = [("REG-1 existe el registro con zona automática", "<!-- AUTOMATICO -->" in t),
         ("REG-2 tres secciones manuales", all(s in t for s in ("Observaciones", "Qué cambió", "Pendientes"))),
         ("REG-3 todos los escenarios cumplidos", bool(re.search(r"(\d+) de \1 escenarios cumplidos", t))),
         ("REG-4 declara explícitamente el modelo usado (simulado o real) y respaldos.md explica el simulado", bool(re.search(r"Modelo: (SIMULADO \(mock\)|REAL \(deepseek\))", t)) and "simulado" in resp.lower()),
         ("REG-5 existe docs/respaldos.md", bool(resp)),
         ("REG-6 el código registrado es el actual (después solo cambian registro e informe)", bool(commit) and solo_evidencia(commit.group(1)))]
    for n, ok in r:
        print(("cumplida " if ok else "FALLA    ") + n)
    c = sum(ok for _, ok in r)
    print(f"{c} de {len(r)} comprobaciones cumplidas")
    return 0 if c == len(r) else 1


if __name__ == "__main__":
    sys.exit(main())
