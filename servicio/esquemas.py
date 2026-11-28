"""Contratos de entrada y salida de la API (pydantic). Un contrato en cada borde."""

from typing import List

from pydantic import BaseModel, ConfigDict, field_validator

LARGO_MAXIMO = 2000  # el mismo límite que src/rag.py aplica por dentro


class ConsultaEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")  # un campo desconocido es un error del cliente, no se ignora

    pregunta: str

    @field_validator("pregunta")
    @classmethod
    def validar_pregunta(cls, valor):
        if not valor.strip():
            raise ValueError("La pregunta no puede estar vacía.")
        if len(valor) > LARGO_MAXIMO:
            raise ValueError(f"La pregunta supera los {LARGO_MAXIMO} caracteres.")
        return valor


class ConsultaSalida(BaseModel):
    respuesta: str
    fuentes: List[str]
    trace_id: str
    proveedor: str


class SaludSalida(BaseModel):
    estado: str
    proveedor: str
    fragmentos_indexados: int


class FuenteSalida(BaseModel):
    nombre: str
    titulo: str
    caracteres: int
    resumen: str


class ErrorDetalle(BaseModel):
    codigo: str
    mensaje: str


class ErrorSalida(BaseModel):
    error: ErrorDetalle
