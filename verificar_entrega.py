"""Revisa compose.yaml y el conjunto de archivos de entrega (sin necesitar Docker)."""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ARCHIVOS = ["Dockerfile", "compose.yaml", ".dockerignore", ".env.example", "requirements.txt", "requirements-dev.txt", "servicio/main.py", "servicio/logica.py",
            "servicio/esquemas.py", "interfaz/servidor.py", "README.md", "docs/matriz_pruebas.md", "docs/matriz_riesgos.md", "ensayo_demo.py",
            "docs/demo_respaldo.md", "docs/defensa.md"]


def main():
    texto = (RAIZ / "compose.yaml").read_text(encoding="utf-8") if (RAIZ / "compose.yaml").exists() else ""
    servicios = re.findall(r"^  ([a-z_]+):\s*$", texto.split("services:", 1)[-1].split("\nvolumes:")[0], re.M) if texto else []
    reglas = [
        ("COMPOSE-1 al menos dos servicios", len(servicios) >= 2),
        ("COMPOSE-2 dependencia con condición de salud", "condition: service_healthy" in texto),
        ("COMPOSE-3 healthcheck en cada servicio", texto.count("healthcheck:") >= 2),
        ("COMPOSE-4 proveedor simulado por omisión", "LLM_PROVEEDOR: ${LLM_PROVEEDOR:-mock}" in texto),
        ("COMPOSE-5 sin claves en el archivo", not re.search(r"(?im)^\s*\w*(API_KEY|TOKEN|SECRET)\w*\s*:\s*[\"']?(?!\$\{)\S", texto)),
        ("COMPOSE-6 imagen con versión fija (sin latest)", "latest" not in texto),
        ("ENTREGA los archivos de entrega existen", all((RAIZ / a).exists() for a in ARCHIVOS)),
    ]
    for a in ARCHIVOS:
        if not (RAIZ / a).exists():
            print(f"FALTA {a}")
    for nombre, ok in reglas:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in reglas)
    print(f"{cumplidas} de {len(reglas)} comprobaciones cumplidas")
    return 0 if cumplidas == len(reglas) else 1


if __name__ == "__main__":
    sys.exit(main())
