"""Cliente modular de modelos (Bloques 12 a 14).

Una sola interfaz (`generar`) para tres proveedores: `mock` (sin red ni costo),
`deepseek` y `gemini`. Distingue errores que se reintentan (límite de uso, fallo
del proveedor) de los que no (credencial inválida, petición mal formada).
"""

import os
import re
import time

import requests

from src import consumir_gemini


class ErrorAutenticacion(RuntimeError):
    """Credencial inválida o sin permiso (HTTP 401/403): reintentar no sirve."""


class ErrorLimiteDeUso(RuntimeError):
    """El proveedor frena por exceso de peticiones (HTTP 429): se reintenta con espera."""


class ErrorProveedor(RuntimeError):
    """Falla temporal del proveedor o de la red (HTTP 5xx, timeout): se reintenta."""


# Tarifas en USD por token. Los de DeepSeek son referenciales: verifícalos en su página
# oficial antes de usarlos para presupuestar (se pueden sobrescribir con variables de entorno).
TARIFAS = {
    "mock": (0.0, 0.0),
    "gemini": (consumir_gemini.PRECIO_ENTRADA, consumir_gemini.PRECIO_SALIDA),
    "deepseek": (
        float(os.getenv("DEEPSEEK_USD_IN_MTOK", "0.28")) / 1_000_000,
        float(os.getenv("DEEPSEEK_USD_OUT_MTOK", "0.42")) / 1_000_000,
    ),
}


def con_reintento(funcion, intentos=4, espera_base=2, dormir=time.sleep):
    """Ejecuta `funcion()` y reintenta con espera creciente (2, 4, 8 s...).

    Solo reintenta ErrorLimiteDeUso y ErrorProveedor. ErrorAutenticacion y ValueError
    suben de inmediato: son errores de configuración, no momentáneos.
    """
    for intento in range(1, intentos + 1):
        try:
            return funcion()
        except (ErrorLimiteDeUso, ErrorProveedor):
            if intento == intentos:
                raise
            dormir(espera_base * 2 ** (intento - 1))


def clasificar_http(codigo, detalle=""):
    """Convierte un código HTTP en la excepción que corresponde (o None si es 200)."""
    if codigo == 200:
        return None
    if codigo in (401, 403):
        return ErrorAutenticacion(f"Credencial inválida o sin permiso (HTTP {codigo}).")
    if codigo == 429:
        return ErrorLimiteDeUso("Límite de uso del proveedor (HTTP 429).")
    if codigo >= 500:
        return ErrorProveedor(f"El proveedor falló (HTTP {codigo}).")
    return ValueError(f"Petición rechazada (HTTP {codigo}): {detalle[:200]}")


class ProveedorMock:
    """Modelo simulado y determinista: responde con las frases del contexto más parecidas a la pregunta."""

    nombre = "mock"
    modelo = "mock-extractivo"

    def generar(self, sistema, usuario):
        contexto = re.search(r"<contexto>(.*?)</contexto>", usuario, re.S)
        pregunta = re.search(r"Pregunta:\s*(.*)$", usuario, re.S)
        texto_pregunta = (pregunta.group(1) if pregunta else usuario).lower()
        raiz = lambda texto: {p[:5] for p in re.findall(r"\w{4,}", texto.lower())}
        palabras = raiz(texto_pregunta)
        mejores = []
        for fuente, cuerpo in re.findall(r"\[fuente: ([^\]]+)\]\s*(.*?)(?=\n\[fuente: |\Z)", contexto.group(1) if contexto else "", re.S):
            cuerpo = re.sub(r"^#.*$", "", cuerpo, flags=re.M)  # sin títulos
            for frase in re.split(r"(?<=[.!?])\s+", cuerpo.strip()):
                frase = re.sub(r"\s+", " ", frase).strip()
                if len(frase) < 40:  # ignora títulos y restos de tablas
                    continue
                aciertos = len(palabras & raiz(frase))
                mejores.append((aciertos / (len(frase) ** 0.5), fuente, frase.strip()))
        mejores.sort(key=lambda x: -x[0])
        elegidas = [m for m in mejores[:2] if m[0] > 0]
        if elegidas:
            texto = " ".join(f"{frase} [fuente: {fuente}]" for _, fuente, frase in elegidas)
        else:
            texto = "NO_ENCONTRADO"
        return {
            "texto": texto,
            "tokens_entrada": max(1, len(sistema + usuario) // 4),
            "tokens_salida": max(1, len(texto) // 4),
        }


class ProveedorDeepSeek:
    """DeepSeek vía API compatible con OpenAI (requiere DEEPSEEK_API_KEY)."""

    nombre = "deepseek"
    modelo = os.getenv("DEEPSEEK_MODELO", "deepseek-chat")
    url = "https://api.deepseek.com/chat/completions"

    def generar(self, sistema, usuario):
        llave = os.getenv("DEEPSEEK_API_KEY")
        if not llave:
            raise ErrorAutenticacion("Falta DEEPSEEK_API_KEY en el archivo .env.")
        cuerpo = {
            "model": self.modelo,
            "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}],
            "temperature": 0.2,
        }
        try:
            r = requests.post(self.url, headers={"Authorization": f"Bearer {llave}"}, json=cuerpo, timeout=30)
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as error:
            raise ErrorProveedor("Sin conexión o tiempo agotado con DeepSeek.") from error
        error = clasificar_http(r.status_code, r.text)
        if error:
            raise error
        datos = r.json()
        return {
            "texto": datos["choices"][0]["message"]["content"],
            "tokens_entrada": datos["usage"]["prompt_tokens"],
            "tokens_salida": datos["usage"]["completion_tokens"],
        }


class ProveedorGemini:
    """Gemini reutilizando las funciones del Gate 1 (requiere GEMINI_API_KEY)."""

    nombre = "gemini"
    modelo = consumir_gemini.MODELO

    def generar(self, sistema, usuario):
        try:
            url, encabezados, cuerpo = consumir_gemini.armar_peticion(usuario, sistema)
            datos = consumir_gemini.enviar_peticion(url, encabezados, cuerpo)
        except RuntimeError as error:
            codigo = re.search(r"HTTP (\d{3})", str(error))
            traducido = clasificar_http(int(codigo.group(1)), str(error)) if codigo else ErrorProveedor(str(error))
            raise traducido from error
        uso = datos["usageMetadata"]
        return {
            "texto": consumir_gemini.extraer_texto(datos),
            "tokens_entrada": uso["promptTokenCount"],
            "tokens_salida": uso.get("candidatesTokenCount", 0) + uso.get("thoughtsTokenCount", 0),
        }


PROVEEDORES = {"mock": ProveedorMock, "deepseek": ProveedorDeepSeek, "gemini": ProveedorGemini}


def crear_proveedor(nombre=None):
    """Crea el proveedor indicado, o el de LLM_PROVEEDOR (por defecto `mock`)."""
    nombre = nombre or os.getenv("LLM_PROVEEDOR", "mock")
    if nombre not in PROVEEDORES:
        raise ValueError(f"Proveedor desconocido: {nombre}. Opciones: {sorted(PROVEEDORES)}")
    return PROVEEDORES[nombre]()


def calcular_costo(proveedor, tokens_entrada, tokens_salida):
    """Costo en USD de una operación según la tarifa del proveedor."""
    precio_in, precio_out = TARIFAS[proveedor.nombre]
    return tokens_entrada * precio_in + tokens_salida * precio_out
