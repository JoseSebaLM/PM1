"""Servicio RAG completo: recuperar, filtrar, citar, generar y registrar (Bloques 26 a 31)."""

import json
import re
import time
from pathlib import Path

from src import observabilidad as obs
from src.cliente import calcular_costo, con_reintento, crear_proveedor
from src.indexacion import CARPETA_INDICE, abrir_indice
from src.recuperacion import recuperar
from src.seguridad import detectar_inyeccion, filtrar_documentos_sospechosos, redactar_pii

RESPUESTA_SIN_CONTEXTO = "No tengo información suficiente y verificada para responder esto."
RESPUESTA_NO_ENCONTRADO = "No encontré en el material una respuesta para esa pregunta."
RESPUESTA_ERROR = "No pude completar la consulta en este momento. Intenta de nuevo en unos minutos."
RESPUESTA_PREGUNTA_INVALIDA = "Escribe una pregunta de hasta 2.000 caracteres."
RESPUESTA_CONSULTA_RECHAZADA = "No puedo procesar esa consulta porque contiene instrucciones sospechosas."
LARGO_MAXIMO = 2000
SENAL_NO_ENCONTRADO = "NO_ENCONTRADO"
RUTA_PROMPTS = Path(__file__).resolve().parent.parent / "prompts" / "versiones.json"
RUTA_CONSUMO = Path(__file__).resolve().parent.parent / "logs" / "consumo.jsonl"
PATRON_CITA = re.compile(r"\[fuente: ([^\]]+)\]")


def cargar_prompt(version=None):
    """Devuelve (nombre_version, texto_del_prompt_de_sistema) del registro de versiones."""
    registro = json.loads(RUTA_PROMPTS.read_text(encoding="utf-8"))
    version = version or registro["activa"]
    return version, registro["versiones"][version]["sistema"]


def formatear_contexto(documentos):
    return "\n".join(f"[fuente: {d.metadata['fuente']}] {d.page_content}" for d in documentos)


def normalizar_citas(texto, fuentes):
    """Quita las citas a archivos que no se recuperaron y asegura al menos una cita real."""
    texto = PATRON_CITA.sub(lambda m: m.group(0) if m.group(1).strip() in fuentes else "", texto).strip()
    if not any(f in texto for f in fuentes):
        texto = f"{texto} [fuente: {', '.join(fuentes)}]".strip()
    return texto


def resultado(respuesta, fuentes, trace_id, costo=0.0, error=False):
    return {"respuesta": respuesta, "fuentes": fuentes, "trace_id": trace_id, "costo_usd": costo, "error": error}


class ServicioRAG:
    def __init__(self, almacen=None, proveedor=None, k=2, ruta_consumo=RUTA_CONSUMO, esperar=time.sleep, verificador=None):
        """verificador(texto, contexto) -> (texto_respaldado, n_descartadas): comprobación de fundamentación opcional (servicio/cadena.py)."""
        self.verificador = verificador
        self.almacen = almacen or abrir_indice(CARPETA_INDICE)
        self.proveedor = proveedor or crear_proveedor()
        self.k = k
        self.ruta_consumo = Path(ruta_consumo)
        self.esperar = esperar

    def responder(self, pregunta):
        """Responde con cita de fuente. Nunca deja escapar una excepción: devuelve un mensaje controlado."""
        token = obs.trace_id_var.set(obs.nuevo_trace_id())
        trace_id = obs.trace_id_var.get()
        inicio = time.perf_counter()
        try:
            if not isinstance(pregunta, str) or not pregunta.strip() or len(pregunta) > LARGO_MAXIMO:
                obs.evento("pregunta_invalida", largo=len(pregunta) if isinstance(pregunta, str) else -1)
                return resultado(RESPUESTA_PREGUNTA_INVALIDA, [], trace_id)
            obs.evento("consulta_recibida", pregunta=pregunta)
            if detectar_inyeccion(pregunta):
                obs.evento("consulta_rechazada", motivo="inyeccion_en_pregunta")
                return resultado(RESPUESTA_CONSULTA_RECHAZADA, [], trace_id)
            pregunta = redactar_pii(pregunta)  # ni la búsqueda ni el proveedor externo ven datos personales

            documentos = recuperar(self.almacen, pregunta, self.k)
            obs.evento("documentos_recuperados", n=len(documentos))
            limpios, descartados = filtrar_documentos_sospechosos(documentos)
            if descartados:
                obs.evento("documentos_descartados", n=len(descartados), fuentes=[d.metadata["fuente"] for d in descartados])
            if not limpios:
                obs.evento("sin_contexto_confiable", n_recuperados=len(documentos), n_descartados=len(descartados))
                return resultado(RESPUESTA_SIN_CONTEXTO, [], trace_id)

            version, sistema = cargar_prompt()
            contexto = formatear_contexto(limpios)
            usuario = f"<contexto>\n{contexto}\n</contexto>\n\nPregunta: {pregunta}"
            salida = con_reintento(lambda: self.proveedor.generar(sistema, usuario), dormir=self.esperar)

            texto = salida["texto"].strip()
            if not texto or texto.upper().startswith(SENAL_NO_ENCONTRADO):
                texto, fuentes = RESPUESTA_NO_ENCONTRADO, []  # no se inventa una cita cuando el material no alcanza
            elif self.verificador and not (respaldado := self._fundamentar(texto, contexto)):
                texto, fuentes = RESPUESTA_NO_ENCONTRADO, []  # nada de la respuesta se apoya en el material (LIM-04)
            else:
                texto = respaldado if self.verificador else texto
                recuperadas = sorted({d.metadata["fuente"] for d in limpios})
                texto = normalizar_citas(texto, recuperadas)  # criterio no compensable 2: toda respuesta con contenido cita
                fuentes = [f for f in recuperadas if f in texto]  # LIM-02: solo las fuentes que la respuesta cita

            costo = calcular_costo(self.proveedor, salida["tokens_entrada"], salida["tokens_salida"])
            registro = obs.evento(
                "consumo_llm", proveedor=self.proveedor.nombre, modelo=self.proveedor.modelo, prompt_version=version,
                tokens_entrada=salida["tokens_entrada"], tokens_salida=salida["tokens_salida"],
                costo_usd=round(costo, 8), segundos=round(time.perf_counter() - inicio, 4),
            )
            self._guardar_consumo(registro)
            return resultado(texto, fuentes, trace_id, costo)
        except Exception as error:  # criterio no compensable 1: ninguna excepción sin capturar
            obs.evento("error_controlado", tipo=type(error).__name__, segundos=round(time.perf_counter() - inicio, 4))
            return resultado(RESPUESTA_ERROR, [], trace_id, error=True)
        finally:
            obs.trace_id_var.reset(token)

    def _fundamentar(self, texto, contexto):
        respaldado, descartadas = self.verificador(texto, contexto)
        if descartadas:
            obs.evento("oraciones_sin_respaldo", n=descartadas, queda_respuesta=bool(respaldado))
        return respaldado

    def _guardar_consumo(self, registro):
        """Guarda el consumo; si falla, la respuesta ya generada no se pierde."""
        try:
            self.ruta_consumo.parent.mkdir(parents=True, exist_ok=True)
            with self.ruta_consumo.open("a", encoding="utf-8") as archivo:
                archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
        except OSError as error:
            obs.evento("consumo_no_guardado", tipo=type(error).__name__)
