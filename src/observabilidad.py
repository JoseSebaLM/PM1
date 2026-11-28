"""Logging estructurado con trace_id y sin contenido sensible (Bloque 31).

Regla: los logs guardan conteos, longitudes y huellas, nunca el texto de la pregunta,
de la respuesta ni de los documentos. Lo que parezca dato personal se redacta.
"""

import contextvars
import hashlib
import hmac
import json
import logging
import os
import sys
import uuid

from src.seguridad import redactar_pii

trace_id_var = contextvars.ContextVar("trace_id", default=None)

# Campos que contienen texto libre: nunca se escriben tal cual.
CAMPOS_SENSIBLES = {"pregunta", "respuesta", "contenido", "texto", "documento", "contexto"}

logger = logging.getLogger("servicio_rag")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(_handler)


def nuevo_trace_id():
    return "trace-" + uuid.uuid4().hex[:8]


# Sal de la huella: con LOG_SALT (en .env) la huella es estable entre corridas; sin ella, cambia en cada proceso.
# Con sal, nadie puede confirmar por diccionario que una pregunta corta (por ejemplo un correo) estuvo en los logs.
_SAL = (os.getenv("LOG_SALT") or uuid.uuid4().hex).encode()


def huella(texto):
    """Resumen no reversible de un texto: sirve para correlacionar sin exponerlo."""
    return {"len": len(texto), "sha": hmac.new(_SAL, texto.encode(), hashlib.sha256).hexdigest()[:10]}


def _limpiar(campo, valor):
    if campo in CAMPOS_SENSIBLES and isinstance(valor, str):
        return huella(valor)
    if isinstance(valor, str):
        return redactar_pii(valor)
    return valor


def evento(nombre, **campos):
    """Escribe un evento JSON con el trace_id actual y devuelve el registro."""
    registro = {"evento": nombre, "trace_id": trace_id_var.get()}
    registro.update({k: _limpiar(k, v) for k, v in campos.items()})
    logger.info(json.dumps(registro, ensure_ascii=False))
    return registro
