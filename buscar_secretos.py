"""Busca credenciales y datos reales en el repositorio y comprueba que lo sensible quede fuera de Git y de la imagen.

Uso: python buscar_secretos.py   (código 0 si no hay hallazgos). Nunca imprime el valor encontrado.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
EXCLUIR = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "indice_gate2", "indice_docker", "logs", "demre", "node_modules"}
EXTENSIONES = {".py", ".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".cfg", ".html", ".example", ""}
PATRONES = [
    ("clave de Google", re.compile(r"AIza[0-9A-Za-z_\-]{20,}")),
    ("clave tipo sk-", re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}")),
    ("llave privada", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("asignación de clave con valor", re.compile(r"(?i)\b(?:GEMINI|DEEPSEEK|OPENAI|ANTHROPIC)_API_KEY\s*[=:]\s*['\"]?(?!tu_llave|llave-invalida|\$|<|\s|['\"]|$)[A-Za-z0-9_\-]{12,}")),
]
PROPIOS = {"buscar_secretos.py", "verificar_gate3.py"}  # definen los patrones, no los usan como valores


def archivos():
    for ruta in sorted(RAIZ.rglob("*")):
        partes = set(ruta.relative_to(RAIZ).parts)
        if partes & EXCLUIR or not ruta.is_file() or ruta.name in PROPIOS:
            continue
        if ruta.name == ".env" or ruta.suffix.lower() not in EXTENSIONES:
            continue
        yield ruta


def lineas(ruta):
    try:
        return ruta.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        return []


def contiene(archivo, texto):
    ruta = RAIZ / archivo
    return ruta.exists() and any(l.strip() == texto for l in lineas(ruta))


def main():
    hallazgos = []
    for ruta in archivos():
        for n, linea in enumerate(lineas(ruta), 1):
            for nombre, patron in PATRONES:
                if patron.search(linea):
                    hallazgos.append(f"{ruta.relative_to(RAIZ)}:{n}: posible {nombre} (valor no mostrado)")
    controles = [
        (".env está en .gitignore", contiene(".gitignore", ".env")),
        ("corpus/demre/ está en .gitignore", contiene(".gitignore", "corpus/demre/")),
        (".env está en .dockerignore", contiene(".dockerignore", ".env")),
        ("corpus/demre/ está en .dockerignore", contiene(".dockerignore", "corpus/demre/")),
        (".git y .venv están en .dockerignore", contiene(".dockerignore", ".git") and contiene(".dockerignore", ".venv")),
        (".env.example no trae valores", not any(re.match(r"\s*\w+_API_KEY=\S", l) for l in lineas(RAIZ / ".env.example"))),
        ("el Dockerfile no fija claves", not any(re.match(r"\s*(ENV|ARG)\s+\w*(KEY|TOKEN|SECRET)\w*[=\s]\S", l, re.I) for l in lineas(RAIZ / "Dockerfile"))),
        ("el Dockerfile no copia corpus/demre ni .env", not any(re.match(r"\s*COPY\s.*(demre|\.env)", l) for l in lineas(RAIZ / "Dockerfile"))),
        ("compose.yaml no fija claves", not any(re.match(r"\s*\w*(API_KEY|TOKEN|SECRET)\w*\s*:\s*[\"']?[A-Za-z0-9_\-]{8,}", l) for l in lineas(RAIZ / "compose.yaml"))),
    ]
    for h in hallazgos:
        print("HALLAZGO " + h)
    for nombre, ok in controles:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    total = len(controles) + 1
    cumplidas = sum(ok for _, ok in controles) + (0 if hallazgos else 1)
    print(("cumplida " if not hallazgos else "FALLA    ") + f"sin credenciales en {sum(1 for _ in archivos())} archivos revisados")
    print(f"{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
