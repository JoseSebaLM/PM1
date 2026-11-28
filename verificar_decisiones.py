"""Comprueba docs/decisiones.md (D-xx) y docs/limitaciones.md (LIM-xx): formato, alternativa y costo."""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def bloques(ruta, prefijo):
    texto = ruta.read_text(encoding="utf-8")
    return re.findall(rf"^## ({prefijo}-\d\d)\. (.+?)\n(.*?)(?=^## |\Z)", texto, re.S | re.M)


def main():
    pendientes = []
    comprobaciones = []
    try:
        decisiones = bloques(RAIZ / "docs" / "decisiones.md", "D")
        limitaciones = bloques(RAIZ / "docs" / "limitaciones.md", "LIM")
    except FileNotFoundError as error:
        print(f"FALTA {Path(error.filename).name}")
        return 1
    comprobaciones.append(("3 o más decisiones", len(decisiones) >= 3))
    comprobaciones.append(("2 o más limitaciones", len(limitaciones) >= 2))
    comprobaciones.append(("cada decisión tiene alternativa y costo", all("Alternativa" in c and "Costo" in c for _, _, c in decisiones)))
    comprobaciones.append(("cada limitación tiene origen, riesgo y decisión", all(all(k in c for k in ("Origen", "Riesgo", "Decisión")) for _, _, c in limitaciones)))
    comprobaciones.append(("identificadores consecutivos", [i for i, _, _ in decisiones] == [f"D-{n:02d}" for n in range(1, len(decisiones) + 1)]))
    texto = (RAIZ / "docs" / "decisiones.md").read_text(encoding="utf-8") + (RAIZ / "docs" / "limitaciones.md").read_text(encoding="utf-8")
    comprobaciones.append(("sin marcas de pendiente", not re.search(r"\[COMPLETAR\]|TODO", texto)))
    for nombre, ok in comprobaciones:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in comprobaciones)
    print(f"{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
