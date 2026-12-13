"""Ejecuta los casos HTTP de casos.py contra la API (TestClient, índice temporal, proveedor simulado). Sin Docker."""

import gc
import json
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from casos import INVALIDOS, TODOS, VALIDOS
from servicio.logica import Servicio
from servicio.main import crear_app
from src.cliente import ProveedorMock


def main():
    comprobaciones = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        servicio = Servicio(indice=Path(tmp) / "indice", proveedor=ProveedorMock(), ruta_consumo=Path(tmp) / "consumo.jsonl")
        with TestClient(crear_app(servicio), raise_server_exceptions=False) as c:
            for caso in TODOS:
                r = c.request(caso["metodo"], caso["ruta"], json=caso["cuerpo"])
                cuerpo = json.dumps(r.json(), ensure_ascii=False, separators=(",", ":"))
                comprobaciones.append((f"{caso['metodo']} {caso['ruta'][:30]} -> {caso['estado']} ({caso['nombre']})", r.status_code == caso["estado"] and caso["contiene"] in cuerpo))
            uniformes = all(list(c.request(k["metodo"], k["ruta"], json=k["cuerpo"]).json()) == ["error"] for k in INVALIDOS)
            comprobaciones.append(("todos los errores tienen la misma forma", uniformes))
            comprobaciones.append(("hay 3 o más casos válidos y 5 o más inválidos con 404, 405 y 422", len(VALIDOS) >= 3 and len(INVALIDOS) >= 5 and {404, 405, 422} <= {k["estado"] for k in INVALIDOS}))
        del servicio, c  # Windows: Chroma suelta data_level0.bin solo cuando se libera el objeto (WinError 32)
        gc.collect()
    for nombre, ok in comprobaciones:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in comprobaciones)
    print(f"{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
