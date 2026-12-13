"""Cliente HTTP común para los scripts de pruebas: contra una URL real (httpx) o contra la app en memoria (TestClient)."""

import contextlib
import gc
import json
import tempfile
from pathlib import Path

import httpx


class Respuesta:
    def __init__(self, estado, texto):
        self.estado = estado
        self.texto = texto

    def json(self):
        return json.loads(self.texto)

    def compacto(self):
        try:
            return json.dumps(self.json(), ensure_ascii=False, separators=(",", ":"))
        except ValueError:
            return self.texto


@contextlib.contextmanager
def abrir(url=None):
    """Devuelve una función llamar(metodo, ruta, cuerpo=None) -> Respuesta."""
    if url:
        with httpx.Client(base_url=url, timeout=10) as c:
            yield lambda metodo, ruta, cuerpo=None: _a_respuesta(c.request(metodo, ruta, json=cuerpo))
        return
    from fastapi.testclient import TestClient

    from servicio.logica import Servicio
    from servicio.main import crear_app
    from src.cliente import ProveedorMock

    # En Windows, Chroma deja abierto data_level0.bin hasta que se libera el objeto (WinError 32 al borrar la carpeta):
    # se sueltan las referencias, se fuerza el recolector y, si aun asi queda algo tomado, no se interrumpe la verificacion.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        servicio = Servicio(indice=Path(tmp) / "indice", proveedor=ProveedorMock(), ruta_consumo=Path(tmp) / "consumo.jsonl")
        try:
            with TestClient(crear_app(servicio), raise_server_exceptions=False) as c:
                yield lambda metodo, ruta, cuerpo=None: _a_respuesta(c.request(metodo, ruta, json=cuerpo))
        finally:
            del servicio
            gc.collect()


def _a_respuesta(r):
    return Respuesta(r.status_code, r.text)
