"""Seis reglas sobre la matriz de riesgos ejecutable (riesgos.py y docs/matriz_riesgos.md). Corre la evidencia de verdad."""

import subprocess
import sys
from pathlib import Path

import riesgos

RAIZ = Path(__file__).resolve().parent


def main():
    R = riesgos.RIESGOS
    campos = {"id", "descripcion", "inherente", "residual", "estado", "mitigacion", "supervision", "evidencia"}
    pytest_ids = sorted({e for r in R for e in r["evidencia"] if "::" in e})
    scripts = sorted({e.split(":", 1)[1] for r in R for e in r["evidencia"] if e.startswith("verificar:")})
    salida = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", *pytest_ids], cwd=RAIZ, capture_output=True, text=True)
    fallos_scripts = [s for s in scripts if subprocess.run([sys.executable, s], cwd=RAIZ, capture_output=True).returncode != 0]
    aciertos, total, fallos = riesgos.bateria_ataques()
    reglas = [
        ("RIESGOS-1 seis o más riesgos con todos sus campos", len(R) >= 6 and all(campos <= set(r) for r in R)),
        ("RIESGOS-2 el residual nunca supera al inherente y el estado es válido", all(riesgos.severidad(r["residual"]) <= riesgos.severidad(r["inherente"]) and r["estado"] in riesgos.ESTADOS for r in R)),
        ("RIESGOS-3 los riesgos con residual alto o crítico tienen punto de supervisión y estado parcial o aceptada", all(r["supervision"] and r["estado"] != "verificada" for r in R if riesgos.severidad(r["residual"]) >= 6)),
        ("RIESGOS-4 la evidencia ejecutable existe y pasa (pytest y verificadores)", salida.returncode == 0 and not fallos_scripts),
        (f"RIESGOS-5 la batería de ataques se comporta como se declaró ({aciertos} de {total})", not fallos),
        ("RIESGOS-6 docs/matriz_riesgos.md está al día con riesgos.py", riesgos.RUTA_MATRIZ.exists() and riesgos.RUTA_MATRIZ.read_text(encoding="utf-8") == riesgos.documento()),
    ]
    if salida.returncode != 0:
        print(salida.stdout[-600:])
    for nombre, ok in reglas:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in reglas)
    print(f"{cumplidas} de {len(reglas)} comprobaciones cumplidas")
    return 0 if cumplidas == len(reglas) else 1


if __name__ == "__main__":
    sys.exit(main())
