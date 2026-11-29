"""Indexación incremental y persistente del corpus (Bloques 24 y 25).

El índice vive en disco (Chroma). Cada fragmento tiene un id estable (hash de su fuente y
texto), así que reindexar la misma carpeta no duplica nada y agregar material nuevo
(por ejemplo los documentos DEMRE) solo suma lo que falta.
"""

import hashlib
import math
import os
import re
import unicodedata
from pathlib import Path

import chromadb
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.observabilidad import evento

RAIZ = Path(__file__).resolve().parent.parent  # rutas independientes de la carpeta desde donde se ejecute
CARPETA_CORPUS = str(RAIZ / "corpus")
CARPETA_CORPUS_VERSIONADO = str(RAIZ / "corpus" / "semilla")  # material revisado y versionado en el repo
CARPETA_INDICE = str(RAIZ / "indice_gate2")
COLECCION = "pm1_paes_m1"
EXTENSIONES = {".md", ".txt", ".pdf"}
STOPWORDS = set("de la el en y a los las del se que por un una con para es al lo como su o sus más mas este esta son".split())


def _tokens(texto):
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    sin_tildes = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return [t for t in re.findall(r"[a-z0-9]+", sin_tildes) if t not in STOPWORDS and len(t) > 1]


class EmbeddingsLocales(Embeddings):
    """Embeddings léxicos por hashing: sin red, sin costo y deterministas.

    Sirven para probar todo el flujo sin API. Para producción se reemplazan por un modelo
    de embeddings real sin tocar el resto (misma interfaz `Embeddings`).
    """

    def __init__(self, dimension=1024):
        self.dimension = dimension

    def _vector(self, texto):
        vector = [0.0] * self.dimension
        for token in _tokens(texto):
            posicion = int(hashlib.md5(token.encode()).hexdigest(), 16) % self.dimension
            vector[posicion] += 1.0
        vector = [1 + math.log(v) if v else 0.0 for v in vector]
        norma = math.sqrt(sum(v * v for v in vector)) or 1.0
        return [v / norma for v in vector]

    def embed_documents(self, textos):
        return [self._vector(t) for t in textos]

    def embed_query(self, texto):
        return self._vector(texto)


class EmbeddingsFastEmbed(Embeddings):
    """Embeddings semánticos reales y locales (sin API ni costo por consulta) con fastembed (ONNX).

    Modelo por omisión: intfloat/multilingual-e5-small (multilingüe, 384 dimensiones, unos 120 MB que se
    descargan una vez). Reconoce sinónimos y variantes ("dura" frente a "duración"), cosa que el hashing no.
    Requiere `pip install -r requirements-embeddings.txt`. E5 pide prefijos distintos para preguntas y textos.
    """

    def __init__(self, modelo="intfloat/multilingual-e5-small"):
        from fastembed import TextEmbedding  # import tardío: es una dependencia opcional

        self.nombre = modelo
        self._modelo = TextEmbedding(model_name=modelo)

    def embed_documents(self, textos):
        return [list(map(float, v)) for v in self._modelo.passage_embed(list(textos))]

    def embed_query(self, texto):
        return [float(x) for x in next(iter(self._modelo.query_embed(texto)))]


def crear_embeddings(tipo=None):
    """Elige los embeddings con EMBEDDINGS=local (hashing, por omisión) | fastembed."""
    tipo = (tipo or os.environ.get("EMBEDDINGS", "local")).lower()
    if tipo == "local":
        return EmbeddingsLocales()
    if tipo == "fastembed":
        return EmbeddingsFastEmbed()
    raise ValueError(f"EMBEDDINGS desconocido: {tipo!r}. Usa 'local' o 'fastembed'.")


def leer_archivo(ruta):
    """Lee un archivo del corpus como texto (los PDF requieren `pypdf`)."""
    if ruta.suffix == ".pdf":
        from pypdf import PdfReader  # import tardío: solo hace falta si hay PDF

        return "\n".join(pagina.extract_text() or "" for pagina in PdfReader(str(ruta)).pages)
    return ruta.read_text(encoding="utf-8")


def cargar_corpus(carpeta=CARPETA_CORPUS, raiz=None):
    """Devuelve un `Document` por archivo, con la ruta relativa a `raiz` (por defecto, a `carpeta`) como `fuente`."""
    base = Path(carpeta)
    raiz = Path(raiz) if raiz else base
    if not base.is_dir():
        raise FileNotFoundError(f"No existe la carpeta del corpus: {carpeta}")
    documentos = []
    for ruta in sorted(base.rglob("*")):
        if ruta.suffix.lower() in EXTENSIONES and ruta.is_file():
            fuente = ruta.relative_to(raiz).as_posix()
            try:
                texto = leer_archivo(ruta).strip()
            except Exception as error:  # un archivo dañado no debe tumbar toda la indexación
                evento("archivo_omitido", fuente=fuente, tipo=type(error).__name__)
                continue
            if texto:
                documentos.append(Document(page_content=texto, metadata={"fuente": fuente}))
    return documentos


def fragmentar(documentos, tamano=500, solape=60):
    """Parte los documentos en fragmentos con id estable."""
    divisor = RecursiveCharacterTextSplitter(chunk_size=tamano, chunk_overlap=solape)
    fragmentos = [f for f in divisor.split_documents(documentos) if len(_tokens(f.page_content)) >= 5]  # sin ruido (solo símbolos u opciones sueltas)
    for f in fragmentos:
        f.id = hashlib.sha1((f.metadata["fuente"] + f.page_content).encode()).hexdigest()
    return fragmentos


def abrir_indice(directorio=CARPETA_INDICE, embeddings=None):
    """Abre (o crea) el vector store persistido en `directorio`."""
    embeddings = embeddings or crear_embeddings()
    # Los vectores de dos modelos no son comparables (Bloque 25): cada modelo usa su propia colección.
    coleccion = COLECCION if isinstance(embeddings, EmbeddingsLocales) else f"{COLECCION}_{getattr(embeddings, 'nombre', 'otro')}".replace("/", "_").replace("-", "_")[:60]
    ajustes = chromadb.config.Settings(anonymized_telemetry=False, is_persistent=True, persist_directory=str(directorio))
    return Chroma(
        collection_name=coleccion,
        embedding_function=embeddings,
        persist_directory=str(directorio),
        client_settings=ajustes,
        collection_metadata={"hnsw:space": "cosine"},  # con L2 los vectores vacíos ganaban a las coincidencias parciales
    )


def contar(almacen):
    return len(almacen.get(include=[])["ids"])


def fragmentos_nuevos(carpeta, almacen, raiz=None):
    """Fragmentos del corpus que aún no están en el índice (lo que una persona debe revisar)."""
    existentes = set(almacen.get(include=[])["ids"])
    return [f for f in fragmentar(cargar_corpus(carpeta, raiz)) if f.id not in existentes]


def indexar(carpeta=CARPETA_CORPUS, directorio=CARPETA_INDICE, embeddings=None, ids_aprobados=None, raiz=None):
    """Indexa de forma incremental y devuelve (vector_store, fragmentos_nuevos, total).

    - Agrega los fragmentos que faltan; si `ids_aprobados` viene dado, solo esos (lo que la persona revisó).
    - Elimina del índice los fragmentos obsoletos (archivos editados o borrados), para no servir material corregido.
    """
    almacen = abrir_indice(directorio, embeddings)
    fragmentos = fragmentar(cargar_corpus(carpeta, raiz))
    vigentes = {f.id for f in fragmentos}
    existentes = set(almacen.get(include=[])["ids"])
    obsoletos = existentes - vigentes
    if obsoletos:
        almacen.delete(ids=list(obsoletos))
    nuevos = [f for f in fragmentos if f.id not in existentes and (ids_aprobados is None or f.id in ids_aprobados)]
    if nuevos:
        almacen.add_documents(nuevos, ids=[f.id for f in nuevos])
    return almacen, len(nuevos), contar(almacen)
