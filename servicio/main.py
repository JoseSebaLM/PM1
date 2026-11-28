"""API FastAPI de PM1: /salud, /consultas y /fuentes/{nombre}. Errores siempre con la misma forma."""

import logging
from pathlib import Path
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.esquemas import ConsultaEntrada, ConsultaSalida, ErrorSalida, FuenteSalida, SaludSalida
from servicio.logica import ConsultaFallida, FuenteNoEncontrada, ModeloNoDisponible, NombreInvalido, Servicio

load_dotenv(Path(__file__).resolve().parent.parent / ".env")  # solo desarrollo local; en Docker no hay .env

registro = logging.getLogger("servicio_rag")
CODIGOS_HTTP = {404: "no_encontrado", 405: "metodo_no_permitido"}
RESPUESTAS_ERROR = {code: {"model": ErrorSalida} for code in (404, 405, 422, 500, 503)}


def error(estado, codigo, mensaje):
    return JSONResponse(status_code=estado, content={"error": {"codigo": codigo, "mensaje": mensaje}})


def crear_app(servicio=None):
    @asynccontextmanager
    async def ciclo(app):
        app.state.servicio = servicio or Servicio()
        yield

    app = FastAPI(title="PM1 - Preguntas de Matemática M1 PAES", version="3.0.0", lifespan=ciclo)

    @app.get("/salud", response_model=SaludSalida, responses=RESPUESTAS_ERROR)
    def salud(request: Request):
        return request.app.state.servicio.salud()

    @app.post("/consultas", response_model=ConsultaSalida, responses=RESPUESTAS_ERROR)
    def consultas(entrada: ConsultaEntrada, request: Request):
        return request.app.state.servicio.consultar(entrada.pregunta)

    @app.get("/fuentes/{nombre}", response_model=FuenteSalida, responses=RESPUESTAS_ERROR)
    def fuentes(nombre: str, request: Request):
        return request.app.state.servicio.fuente(nombre)

    @app.exception_handler(ModeloNoDisponible)
    async def _modelo(request, exc):
        return error(503, "modelo_no_disponible", "El modelo configurado no está disponible. Revisa la configuración del servicio.")

    @app.exception_handler(ConsultaFallida)
    async def _fallida(request, exc):
        return error(503, "consulta_fallida", "No se pudo completar la consulta. Intenta de nuevo en unos minutos.")

    @app.exception_handler(FuenteNoEncontrada)
    async def _fuente(request, exc):
        return error(404, "no_encontrado", "No existe esa fuente en el material.")

    @app.exception_handler(NombreInvalido)
    async def _nombre(request, exc):
        return error(422, "solicitud_invalida", "El nombre de la fuente debe tener la forma nombre.md.")

    @app.exception_handler(RequestValidationError)
    async def _validacion(request, exc):
        campos = sorted({".".join(str(p) for p in e["loc"][1:]) or str(e["loc"][0]) for e in exc.errors()})
        return error(422, "solicitud_invalida", "La solicitud no es válida. Revisa: " + ", ".join(campos) + ".")  # sin repetir lo enviado

    @app.exception_handler(StarletteHTTPException)
    async def _http(request, exc):
        codigo = CODIGOS_HTTP.get(exc.status_code, "error_http")
        mensaje = {404: "La ruta no existe.", 405: "Ese método no está permitido en esta ruta."}.get(exc.status_code, "Error en la solicitud.")
        return error(exc.status_code, codigo, mensaje)

    @app.exception_handler(Exception)
    async def _interno(request, exc):
        registro.error('{"evento": "error_interno", "tipo": "%s"}', type(exc).__name__)  # el detalle no sale al cliente
        return error(500, "error_interno", "Error interno del servicio.")

    return app


app = crear_app()
