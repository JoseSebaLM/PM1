"""Construye docs/casos_evaluacion_demre.json con preguntas sobre el material DEMRE.

Método: cada pregunta tiene una frase-clave tomada del material, guardada en corpus/demre/frases_clave.json
(carpeta que NO se sube a Git: son fragmentos de documentos con derechos reservados). Las fuentes
pertinentes son TODOS los documentos de corpus/demre que contienen esa frase (espacios normalizados).
Este script y el JSON de casos solo contienen preguntas propias y nombres de archivo.

Uso:  python -m docs.construir_casos_demre
"""

import json
import re
from pathlib import Path

PREGUNTAS = [
    "¿Cuántas preguntas tiene la prueba PAES M1?",
    "¿Cuánto dura la prueba de competencia matemática 1?",
    "¿Qué habilidades evalúa la PAES de M1?",
    "¿Qué contenidos de cuerpos geométricos entran en M1?",
    "¿Qué son los cuartiles y percentiles en el temario?",
    "¿Qué es el puntaje P?",
    "¿Entre qué valores va el puntaje PAES?",
    "¿Cuántas preguntas se usan para calcular el puntaje?",
    "¿Qué puntos especiales de la función cuadrática pide el temario?",
    "¿Cuándo se aplicó la PAES M1 de admisión 2026?",
    "¿Qué significa el intervalo ]p, q] en la prueba?",
    "¿Qué dice el temario sobre las reglas aditiva y multiplicativa de probabilidades?",
]


def normalizar(texto):
    return re.sub(r"\s+", " ", texto)


def main():
    frases = json.loads(Path("corpus/demre/frases_clave.json").read_text(encoding="utf-8"))
    docs = {p.relative_to("corpus").as_posix(): normalizar(p.read_text(encoding="utf-8")) for p in Path("corpus/demre").glob("*.md")}
    casos = []
    for pregunta in PREGUNTAS:
        frase = frases[pregunta]
        fuentes = sorted(f for f, t in docs.items() if normalizar(frase) in t)
        if not fuentes:
            print(f"SIN FUENTE para la pregunta {pregunta!r}: se omite")
            continue
        casos.append({"pregunta": pregunta, "fuentes_pertinentes": fuentes})
    Path("docs/casos_evaluacion_demre.json").write_text(json.dumps(casos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(casos)} casos escritos")


if __name__ == "__main__":
    main()
