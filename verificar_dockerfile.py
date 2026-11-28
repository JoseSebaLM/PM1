"""Revisa el Dockerfile y el .dockerignore contra 7 reglas (sin necesitar Docker)."""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def main():
    ruta = RAIZ / "Dockerfile"
    if not ruta.exists():
        print("FALTA Dockerfile")
        return 1
    d = ruta.read_text(encoding="utf-8")
    ignore = (RAIZ / ".dockerignore").read_text(encoding="utf-8").splitlines() if (RAIZ / ".dockerignore").exists() else []
    base = re.search(r"^FROM\s+(\S+)", d, re.M)
    reglas = [
        ("DOCKER-1 base con versión fija (sin latest)", bool(base) and ":" in base.group(1) and not base.group(1).endswith(":latest") and bool(re.search(r":\d+\.\d+", base.group(1)))),
        ("DOCKER-2 usuario sin privilegios", bool(re.search(r"^USER\s+(?!root\b)\S+", d, re.M))),
        ("DOCKER-3 HEALTHCHECK", "HEALTHCHECK" in d),
        ("DOCKER-4 escucha hacia afuera (0.0.0.0)", "0.0.0.0" in d),
        ("DOCKER-5 dependencias con requirements.txt copiadas antes del código", bool(re.search(r"COPY requirements\.txt", d)) and d.index("COPY requirements.txt") < d.index("COPY src/")),
        ("DOCKER-6 .dockerignore excluye .env, .git, .venv y corpus/demre/", all(x in ignore for x in (".env", ".git", ".venv", "corpus/demre/"))),
        ("DOCKER-7 sin claves ni corpus/demre en la imagen", not re.search(r"(?i)^\s*(ENV|ARG)\s+\w*(KEY|TOKEN|SECRET)", d, re.M) and "demre" not in d.replace("corpus/demre", "")),
    ]
    for nombre, ok in reglas:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in reglas)
    print(f"{cumplidas} de {len(reglas)} comprobaciones cumplidas")
    return 0 if cumplidas == len(reglas) else 1


if __name__ == "__main__":
    sys.exit(main())
