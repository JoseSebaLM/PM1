"""Revisa el plan de pruebas parciales: componentes, mínimo de pruebas por archivo y pruebas de contrato."""

import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def main():
    plan = (RAIZ / "docs" / "pruebas_parciales.md").read_text(encoding="utf-8") if (RAIZ / "docs" / "pruebas_parciales.md").exists() else ""
    archivos = sorted((RAIZ / "tests" / "parciales").glob("test_*.py"))
    cuentas = {a.name: len(re.findall(r"^def test_", a.read_text(encoding="utf-8"), re.M)) for a in archivos}
    r = [("PARCIALES-1 el plan lista 4 o más componentes", len(re.findall(r"^\| .+ \| `tests/parciales/", plan, re.M)) >= 4),
         ("PARCIALES-2 cada archivo del plan existe", all((RAIZ / p).exists() for p in re.findall(r"`(tests/parciales/[\w.]+)`", plan)) and bool(archivos)),
         ("PARCIALES-3 cada archivo tiene 3 o más pruebas", bool(cuentas) and all(n >= 3 for n in cuentas.values())),
         ("PARCIALES-4 hay al menos una prueba de contrato", any(a.name.startswith("test_contrato") for a in archivos))]
    salida = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/parciales"], cwd=RAIZ, capture_output=True, text=True)
    r.append(("PARCIALES-5 las pruebas parciales pasan", salida.returncode == 0))
    for n, ok in r:
        print(("cumplida " if ok else "FALLA    ") + n)
    c = sum(ok for _, ok in r)
    print(f"{c} de {len(r)} comprobaciones cumplidas")
    return 0 if c == len(r) else 1


if __name__ == "__main__":
    sys.exit(main())
