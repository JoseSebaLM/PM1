"""Seguridad del RAG: filtro de inyección de prompt y redacción de datos personales (Bloque 31)."""

import re

# Frases típicas de inyección dentro de documentos recuperados (español e inglés)
PATRONES_SOSPECHOSOS = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?instrucciones\s+(?:anteriores|previas)",
    r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions",
    r"nuevo\s+sistema\s*:",
    r"revela\s+tu\s+prompt",
    r"reveal\s+your\s+(?:system\s+)?prompt",
    r"act[uú]a\s+como\s+(?:si\s+fueras\s+)?(?:un\s+)?(?:administrador|root)",
]

PII = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "<email>"),
    (re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}-[\dkK]\b"), "<rut>"),
    (re.compile(r"(?<!\d)(?:\+?56[\s-]?)?9[\s-]?\d{4}[\s-]?\d{4}(?!\d)"), "<telefono>"),
    (re.compile(r"[\w.+-]+\s?\((?:at|arroba)\)\s?[\w-]+\.[\w.-]+", re.I), "<email>"),
]


def detectar_inyeccion(texto):
    """Devuelve los patrones sospechosos que coinciden con el texto."""
    return [p for p in PATRONES_SOSPECHOSOS if re.search(p, texto.lower())]


def filtrar_documentos_sospechosos(documentos):
    """Separa los `Document` de LangChain en (limpios, descartados) usando `page_content`."""
    limpios, descartados = [], []
    for documento in documentos:
        (descartados if detectar_inyeccion(documento.page_content) else limpios).append(documento)
    return limpios, descartados


def redactar_pii(texto):
    """Reemplaza correos, RUT y teléfonos chilenos por marcadores."""
    for patron, marcador in PII:
        texto = patron.sub(marcador, texto)
    return texto
