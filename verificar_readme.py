"""Ocho reglas sobre README.md: secciones, comandos nuevos, rutas existentes, declaración de IA y proveedor simulado."""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SECCIONES = ["Qué es", "Requisitos", "Instalación", "Ejecución", "Endpoints", "Decisiones", "Limitaciones", "Pruebas"]
COMANDOS = ["docker compose up -d --build --wait", "python verificar_gate3.py", "python ensayo_demo.py", "python medir_guion.py", "uvicorn servicio.main:app"]


def main():
    ruta = RAIZ / "README.md"
    t = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
    titulos = re.findall(r"^## (.+)$", t, re.M)
    rutas = set(re.findall(r"`((?:docs|servicio|tests|interfaz)/[\w./\-]+\.\w+|[\w\-]+\.(?:py|yaml|txt)|Dockerfile)`", t))
    inexistentes = sorted(r for r in rutas if "*" not in r and not (RAIZ / r).exists() and not r.startswith("corpus/demre"))
    reglas = [
        ("README-1 secciones exigidas en orden", [s for s in SECCIONES if any(s.lower() in x.lower() for x in titulos)] == SECCIONES),
        ("README-2 comandos del Gate 3 documentados", all(c in t for c in COMANDOS)),
        (f"README-3 las rutas citadas existen" + (f" (faltan: {', '.join(inexistentes)})" if inexistentes else ""), not inexistentes),
        ("README-4 declara el uso de IA", "Claude Code" in t),
        ("README-5 declara que el modelo es simulado", "simulado" in t.lower()),
        ("README-6 documenta los tres endpoints", all(e in t for e in ("/salud", "/consultas", "/fuentes/{nombre}"))),
        ("README-7 sin claves ni marcas de pendiente", not re.search(r"AIza|\bsk-[A-Za-z0-9]{10,}|\[COMPLETAR\]|\bTODO\b", t)),
        ("README-8 cita docs/gate3.md y docs/decisiones.md", "docs/gate3.md" in t and "docs/decisiones.md" in t),
    ]
    for n, ok in reglas:
        print(("cumplida " if ok else "FALLA    ") + n)
    c = sum(ok for _, ok in reglas)
    print(f"{c} de {len(reglas)} comprobaciones cumplidas")
    return 0 if c == len(reglas) else 1


if __name__ == "__main__":
    sys.exit(main())
