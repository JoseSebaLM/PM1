"""Genera docs/api.md ejecutando ejemplos reales contra la API (modelo simulado, índice temporal).

Uso: python generar_api_md.py              reescribe docs/api.md
     python generar_api_md.py --comprobar  falla si docs/api.md está desactualizado respecto de la API
"""

import json
import re
import sys
from pathlib import Path

import cliente_http
from escenarios import ESCENARIOS

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "docs" / "api.md"
EJEMPLOS = [e for e in ESCENARIOS if e["id"] in {"E-01", "E-02", "E-05", "E-06", "E-08", "E-10", "E-11", "E-12", "E-13"}]


def documento():
    partes = ["# API del servicio PM1 (generada)", "",
              "Generada por `python generar_api_md.py` ejecutando cada ejemplo contra la API real con el modelo simulado; no se edita a mano. "
              "Los `trace_id` se muestran como `trace-X` porque cambian en cada llamada. Todos los errores tienen la forma `{\"error\": {\"codigo\", \"mensaje\"}}`.", "",
              "| Método | Ruta | Qué hace | Errores |", "|---|---|---|---|",
              "| GET | `/salud` | Estado y proveedor del modelo | 500 |",
              "| POST | `/consultas` | Responde una pregunta con sus fuentes (`pregunta`, hasta 2.000 caracteres) | 422, 503, 500 |",
              "| GET | `/fuentes/{nombre}` | Resumen de un archivo de `corpus/semilla` | 404, 422, 500 |", ""]
    with cliente_http.abrir() as llamar:
        for n, e in enumerate(EJEMPLOS, 1):
            r = llamar(e["metodo"], e["ruta"], e["cuerpo"])
            cuerpo = re.sub(r'"trace_id": ?"trace-[0-9a-f]+"', '"trace_id": "trace-X"', json.dumps(r.json(), ensure_ascii=False, indent=2))
            curl = f"curl -X {e['metodo']} http://localhost:8000{e['ruta']}" + (f" -H 'Content-Type: application/json' -d '{json.dumps(e['cuerpo'], ensure_ascii=False)}'" if e["cuerpo"] else "")
            partes += [f"### Ejemplo {n}: {e['nombre']}", "", "```bash", curl, "```", "", f"Respuesta {r.estado}:", "", "```json", cuerpo, "```", ""]
    return "\n".join(partes)


if __name__ == "__main__":
    doc = documento()
    if "--comprobar" in sys.argv:
        if not RUTA.exists() or RUTA.read_text(encoding="utf-8") != doc:
            print("docs/api.md esta desactualizado: ejecuta python generar_api_md.py")
            sys.exit(1)
        print(f"docs/api.md esta al dia ({len(EJEMPLOS)} ejemplos)")
        sys.exit(0)
    RUTA.write_text(doc, encoding="utf-8")
    print(f"Escrito docs/api.md con {len(EJEMPLOS)} ejemplos")
