"""Lógica del servicio: arma el ServicioRAG del Gate 2 y traduce sus resultados a errores HTTP."""

import os
import re
from pathlib import Path

from servicio.cadena import comprobar_fundamentacion
from src.cliente import crear_proveedor
from src.indexacion import CARPETA_CORPUS, CARPETA_CORPUS_VERSIONADO, CARPETA_INDICE, abrir_indice, contar, indexar
from src.rag import ServicioRAG

RAIZ = Path(__file__).resolve().parent.parent
PATRON_NOMBRE = re.compile(r"^[A-Za-z0-9_]{1,60}\.md$")  # solo nombres planos: sin rutas, sin ../
LLAVES = {"gemini": "GEMINI_API_KEY", "deepseek": "DEEPSEEK_API_KEY"}


class ModeloNoDisponible(RuntimeError):
    """El proveedor elegido necesita una clave que no está configurada: falla a la vista (503)."""


class ConsultaFallida(RuntimeError):
    """ServicioRAG devolvió un error controlado (el modelo falló tras los reintentos)."""


class FuenteNoEncontrada(LookupError):
    """El archivo pedido no existe en corpus/semilla."""


class NombreInvalido(ValueError):
    """El nombre no tiene la forma <nombre>.md."""


def carpeta_semilla():
    return Path(os.getenv("CORPUS_SEMILLA", CARPETA_CORPUS_VERSIONADO))


class Servicio:
    def __init__(self, indice=None, proveedor=None, ruta_consumo=None):
        self.indice = str(indice or os.getenv("INDICE_DIR") or CARPETA_INDICE)
        self.almacen = abrir_indice(self.indice)
        if contar(self.almacen) == 0:  # primera corrida: solo el corpus versionado, nunca corpus/demre
            indexar(str(carpeta_semilla()), self.indice, raiz=CARPETA_CORPUS)
            self.almacen = abrir_indice(self.indice)
        self.proveedor = proveedor or crear_proveedor()
        ruta = ruta_consumo or os.getenv("LOG_DIR")
        ruta = Path(ruta) / "consumo.jsonl" if ruta and not str(ruta).endswith(".jsonl") else ruta
        kwargs = {"ruta_consumo": ruta} if ruta else {}
        self.rag = ServicioRAG(self.almacen, self.proveedor, verificador=comprobar_fundamentacion, **kwargs)

    def salud(self):
        return {"estado": "ok", "proveedor": self.proveedor.nombre, "fragmentos_indexados": contar(self.almacen)}

    def _verificar_modelo(self):
        llave = LLAVES.get(self.proveedor.nombre)
        if llave and not os.getenv(llave):
            raise ModeloNoDisponible(f"El proveedor {self.proveedor.nombre} no tiene su clave configurada.")

    def consultar(self, pregunta):
        self._verificar_modelo()
        r = self.rag.responder(pregunta)
        if r["error"]:
            raise ConsultaFallida("La consulta no se pudo completar.")
        return {"respuesta": r["respuesta"], "fuentes": r["fuentes"], "trace_id": r["trace_id"], "proveedor": self.proveedor.nombre}

    def fuente(self, nombre):
        if not PATRON_NOMBRE.match(nombre):
            raise NombreInvalido(nombre)
        ruta = carpeta_semilla() / nombre
        if not ruta.is_file():
            raise FuenteNoEncontrada(nombre)
        texto = ruta.read_text(encoding="utf-8").strip()
        lineas = [l for l in texto.splitlines() if l.strip()]
        titulo = lineas[0].lstrip("# ").strip() if lineas else nombre
        cuerpo = " ".join(lineas[1:])
        return {"nombre": nombre, "titulo": titulo, "caracteres": len(texto), "resumen": cuerpo[:200]}
