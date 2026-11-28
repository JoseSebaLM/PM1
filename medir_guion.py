"""Mide docs/defensa.md con nueve reglas (GUION-1 a GUION-9). Código 0 solo si se cumplen todas.

El medidor no juzga que se entienda ni que suene natural: eso se comprueba leyendo en voz alta con reloj.
"""

import re
import subprocess
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
GUION = RAIZ / "docs" / "defensa.md"
PALABRAS_POR_MINUTO = 130
ORDEN = ["problema", "arquitectura", "riesgos", "demo", "cierre"]
TECNOLOGIAS = ["FastAPI", "Docker", "Gemini", "Chroma", "LangGraph", "Redis", "PostgreSQL", "Kubernetes", "uvicorn", "pydantic"]


def plano(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def secciones(texto):
    encontradas = re.findall(r"^## (\d)\. (.+?) \((\d+) min\)\s*\n(.*?)(?=^## |\Z)", texto, re.S | re.M)
    return [(plano(t).split()[0], int(m), cuerpo) for _, t, m, cuerpo in encontradas]


def hablado(cuerpo):
    fuera, en_codigo = [], False
    for linea in cuerpo.splitlines():
        if linea.strip().startswith("```"):
            en_codigo = not en_codigo
            continue
        if en_codigo or re.match(r"\s*(\||[-*]\s|\d+\.\s|#)", linea):
            continue
        fuera.append(linea)
    return " ".join(fuera).split()


def ids_existentes():
    ids = set()
    sys.path.insert(0, str(RAIZ))
    import riesgos

    ids |= {r["id"] for r in riesgos.RIESGOS}
    for archivo, patron in (("docs/decisiones.md", r"^## (D-\d\d)\."), ("docs/limitaciones.md", r"^## (LIM-\d\d)\.")):
        ruta = RAIZ / archivo
        if ruta.exists():
            ids |= set(re.findall(patron, ruta.read_text(encoding="utf-8"), re.M))
    for archivo in ("transferencia.py", "ataques.py"):
        ruta = RAIZ / archivo
        if ruta.exists():
            ids |= set(re.findall(r"\b(?:T|A)-\d\d\b", ruta.read_text(encoding="utf-8")))
    return ids


def cifras_reales():
    import riesgos

    salida = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=RAIZ, capture_output=True, text=True).stdout
    m = re.search(r"(\d+) tests? collected", salida)
    contar = lambda archivo, patron: len(re.findall(patron, (RAIZ / archivo).read_text(encoding="utf-8"), re.M)) if (RAIZ / archivo).exists() else 0
    return {"pruebas": int(m.group(1)) if m else -1, "riesgos": len(riesgos.RIESGOS), "decisiones": contar("docs/decisiones.md", r"^## D-\d\d\."),
            "limitaciones": contar("docs/limitaciones.md", r"^## LIM-\d\d\."), "ejemplos": contar("docs/api.md", r"^### Ejemplo")}


def tecnologias_en_codigo():
    texto = ""
    for ruta in RAIZ.rglob("*"):
        partes = set(ruta.relative_to(RAIZ).parts)
        if not ruta.is_file() or partes & {".git", ".venv", "tests", "__pycache__", "docs", "corpus", "indice_gate2"} or ruta.suffix == ".md":
            continue
        if ruta.suffix in {".py", ".txt", ".yaml", ".yml", ""} and ruta.name != "medir_guion.py":
            try:
                texto += ruta.name.lower() + " " + ruta.read_text(encoding="utf-8").lower() + " "
            except (UnicodeDecodeError, OSError):
                pass
    return texto


def main():
    if not GUION.exists():
        print("FALTA docs/defensa.md")
        return 1
    texto = GUION.read_text(encoding="utf-8")
    secs = secciones(texto)
    por_nombre = {n: (m, c) for n, m, c in secs}
    r = []
    r.append(("GUION-1 secciones y tiempo", [n for n, _, _ in secs] == ORDEN and sum(m for _, m, _ in secs) == 8))
    excesos = [f"{n} {len(hablado(c))}>{m * PALABRAS_POR_MINUTO}" for n, m, c in secs if n != "demo" and len(hablado(c)) > m * PALABRAS_POR_MINUTO]
    r.append(("GUION-2 palabras" + (f" ({', '.join(excesos)})" if excesos else ""), bool(secs) and not excesos))
    existentes = ids_existentes()
    citados = set(re.findall(r"\b(?:R|D|LIM|T|A)-\d\d\b", texto))
    inexistentes = sorted(citados - existentes)
    arq, rie = por_nombre.get("arquitectura", (0, ""))[1], por_nombre.get("riesgos", (0, ""))[1]
    prefijos = bool(re.search(r"\bD-\d\d", arq)) and bool(re.search(r"\bR-\d\d", rie)) and bool(re.search(r"\bLIM-\d\d", rie))
    r.append(("GUION-3 identificadores" + (f" (inexistentes: {', '.join(inexistentes)})" if inexistentes else ""), not inexistentes and prefijos))
    import riesgos

    tope = riesgos.maximo_residual()
    mayores = [x["id"] for x in riesgos.RIESGOS if riesgos.severidad(x["residual"]) == tope]
    faltan = [i for i in mayores if i not in rie]
    r.append(("GUION-4 riesgos mayores" + (f" (falta {', '.join(faltan)})" if faltan else ""), not faltan))
    reales = cifras_reales()
    citadas = re.findall(r"\b(\d+)\s+(pruebas|riesgos|decisiones|limitaciones|ejemplos)\b", texto)
    malas = [f"{n} {k} (real {reales[k]})" for n, k in citadas if int(n) != reales[k]]
    r.append(("GUION-5 cifras" + (f" ({'; '.join(malas)})" if malas else ""), bool(citadas) and not malas))
    codigo = tecnologias_en_codigo()
    nombradas = [t for t in TECNOLOGIAS if re.search(rf"\b{t}\b", texto, re.I)]
    ausentes = [t for t in nombradas if t.lower() not in codigo]
    r.append(("GUION-6 tecnologías" + (f" (ausentes: {', '.join(ausentes)})" if ausentes else ""), bool(nombradas) and not ausentes))
    tabla = re.search(r"^## Diapositivas\s*\n(.*)", texto, re.S | re.M)
    filas = re.findall(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|", tabla.group(1), re.M) if tabla else []
    cubiertas = {plano(s).split()[0] for _, s in filas}
    r.append(("GUION-7 diapositivas", 1 <= len(filas) <= 8 and set(ORDEN) <= cubiertas | {"riesgos"} and all(any(c.startswith(n) for c in cubiertas) for n in ORDEN)))
    import ensayo_demo

    en_guion = re.findall(r"^- (PASO-\d+) (.+)$", por_nombre.get("demo", (0, ""))[1], re.M)
    en_demo = [(p["id"], p["titulo"]) for p in ensayo_demo.PASOS]
    r.append(("GUION-8 demo", bool(en_guion) and [(i, plano(t).strip()) for i, t in en_guion] == [(i, plano(t).strip()) for i, t in en_demo]))
    secreto = re.search(r"AIza|\bsk-[A-Za-z0-9]{10,}|API_KEY\s*=\s*\S", texto)
    r.append(("GUION-9 pendientes y secretos", not re.search(r"\[COMPLETAR\]|\bTODO\b", texto) and not secreto))
    for nombre, ok in r:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in r)
    print(f"{cumplidas} de {len(r)} comprobaciones cumplidas")
    return 0 if cumplidas == len(r) else 1


if __name__ == "__main__":
    sys.exit(main())
