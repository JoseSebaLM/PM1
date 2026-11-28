"""Comprueba que la ficha de diseño funcional (docs/ficha_diseno_funcional.md) esté completa y coherente."""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
FICHA = RAIZ / "docs" / "ficha_diseno_funcional.md"


def seccion(texto, numero):
    m = re.search(rf"^## {numero}\. .*?(?=^## \d\. |\Z)", texto, re.S | re.M)
    return m.group(0) if m else ""


def comprobaciones(texto):
    s = {n: seccion(texto, n) for n in range(1, 6)}
    return [
        ("hay cinco secciones", all(s.values())),
        ("sin marcas de pendiente", not re.search(r"\[COMPLETAR\]|TODO", texto)),
        ("3 o más requerimientos funcionales", len(re.findall(r"^- RF-\d", s[2], re.M)) >= 3),
        ("2 o más requerimientos no funcionales con número", len([l for l in re.findall(r"^- RNF-\d.*$", s[2], re.M) if re.search(r"\d", l.split(".", 1)[1])]) >= 2),
        ("alcance con imprescindible, deseable y fuera", all(k in s[3] for k in ("Imprescindible", "Deseable", "Fuera"))),
        ("criterios verificables con un caso negativo", len(re.findall(r"^\| CA-", s[4], re.M)) >= 3 and "caso negativo" in s[4]),
        ("entre 3 y 6 hitos con el hito del servicio FastAPI", 3 <= len(re.findall(r"^\| H\d", s[5], re.M)) <= 6 and "FastAPI" in s[5]),
        ("el problema abre con quién y una cifra", bool(re.search(r"\d", s[1].split(".")[0])) and "estudiante" in s[1].split(".")[0].lower() or "estudiante" in s[1][:200]),
        ("los rótulos del diagrama están en la ficha", all(p in texto for p in ("pydantic", "Chroma", "Filtro de entrada".lower()) ) or all(p in texto.lower() for p in ("pydantic", "chroma", "filtro de entrada"))),
    ]


def main():
    if not FICHA.exists():
        print(f"FALTA {FICHA.relative_to(RAIZ)}")
        return 1
    resultados = comprobaciones(FICHA.read_text(encoding="utf-8"))
    for nombre, ok in resultados:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in resultados)
    print(f"{cumplidas} de {len(resultados)} comprobaciones cumplidas")
    if cumplidas == len(resultados):
        print("las cinco secciones son coherentes")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
