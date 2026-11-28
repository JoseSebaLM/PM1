"""Interfaz mínima (segundo servicio de compose): sirve una página y reenvía /api/* a la API.

Solo usa la biblioteca estándar. No guarda nada ni conoce claves.
"""

import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
PUERTO = int(os.getenv("PUERTO", "8001"))
PAGINA = (Path(__file__).parent / "index.html").read_bytes()


class Manejador(BaseHTTPRequestHandler):
    def _enviar(self, estado, cuerpo, tipo):
        self.send_response(estado)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _reenviar(self, metodo, datos=None):
        peticion = urllib.request.Request(API_URL + self.path[4:], data=datos, method=metodo, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(peticion, timeout=15) as r:
                self._enviar(r.status, r.read(), "application/json")
        except urllib.error.HTTPError as e:
            self._enviar(e.code, e.read(), "application/json")
        except OSError:
            self._enviar(502, b'{"error":{"codigo":"api_no_disponible","mensaje":"La API no responde."}}', "application/json")

    def do_GET(self):
        if self.path.startswith("/api/"):
            return self._reenviar("GET")
        self._enviar(200, PAGINA, "text/html; charset=utf-8")

    def do_POST(self):
        if not self.path.startswith("/api/"):
            return self._enviar(404, b"{}", "application/json")
        largo = min(int(self.headers.get("Content-Length", 0)), 10_000)
        self._reenviar("POST", self.rfile.read(largo))

    def log_message(self, *args):  # sin ruido en consola
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PUERTO), Manejador).serve_forever()
