"""La prueba de transferencia exige una persona real que siga el README sin ayuda. Revisa que su registro exista y esté completo."""

import re
import sys
from pathlib import Path

RUTA = Path(__file__).resolve().parent / "docs" / "transferencia.md"


def main():
    if not RUTA.exists():
        print("FALLA    falta docs/transferencia.md: aun no se hizo la prueba de transferencia con otra persona")
        print("0 de 1 comprobaciones cumplidas")
        return 1
    t = RUTA.read_text(encoding="utf-8")
    r = [("persona y minutos hasta la primera respuesta", bool(re.search(r"Persona:", t)) and bool(re.search(r"Minutos hasta la primera respuesta:\s*\d+", t))),
         ("al menos un hallazgo T-01", "T-01" in t), ("sin marcas de pendiente", not re.search(r"\[COMPLETAR\]|TODO", t))]
    for n, ok in r:
        print(("cumplida " if ok else "FALLA    ") + n)
    c = sum(ok for _, ok in r)
    print(f"{c} de {len(r)} comprobaciones cumplidas")
    return 0 if c == len(r) else 1


if __name__ == "__main__":
    sys.exit(main())
