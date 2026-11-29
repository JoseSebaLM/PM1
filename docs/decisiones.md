# Decisiones de diseño

Cada decisión tiene su alternativa y su costo. Se citan por identificador en `docs/defensa.md`.

## D-01. RAG en vez de fine-tuning

- Decisión: el tutor responde con recuperación sobre material revisado, no con un modelo ajustado.
- Alternativa: fine-tuning o PEFT (matriz de puntaje en `docs/decision-personalizacion.md`: RAG 4,6, PEFT 2,3, fine-tuning 1,5).
- Costo: el estilo pedagógico depende de un prompt de sistema versionado; sin modelo real no se mide la calidad redactada.

## D-02. Proveedor simulado por omisión y modelo real sin clave falla a la vista

- Decisión: `LLM_PROVEEDOR=mock` por defecto; con `gemini` o `deepseek` sin clave la API responde 503 `modelo_no_disponible` y `/salud` informa el proveedor.
- Alternativa: caer en silencio al simulado.
- Costo: quien clona el repositorio sin clave ve el proveedor simulado, que no redacta; la calidad de un modelo real se ve configurando `LLM_PROVEEDOR=deepseek` y su clave. Las cifras reales de costo y latencia salen de `docs/medicion_rag.json` y de `logs/consumo.jsonl`.

## D-03. Un contrato en cada borde y errores con la misma forma

- Decisión: pydantic valida la entrada y toda falla sale como `{"error": {"codigo", "mensaje"}}`, sin repetir lo enviado ni detalles internos.
- Alternativa: los mensajes por omisión de FastAPI.
- Costo: hay que manejar a mano los errores 404, 405, 422 y 500.

## D-04. La indexación con aprobación humana no se expone por HTTP

- Decisión: `python servicio_rag.py --indexar` sigue siendo el único camino para material nuevo; la API solo lee.
- Alternativa: un endpoint que indexe.
- Costo: indexar exige acceso a la terminal del servidor; es lo que protege el riesgo R-01.

## D-05. Recuperación léxica por hashing, sin embeddings de un modelo

- Decisión: `EmbeddingsLocales` (hashing) sobre Chroma: sin red, sin costo y sin descargar modelos en la imagen.
- Alternativa: embeddings de un modelo real.
- Costo: no reconoce sinónimos ni variantes (LIM-01).

## D-06. La interfaz espera a que la API esté sana

- Decisión: en `compose.yaml` el servicio `interfaz` usa `depends_on` con `condition: service_healthy`, y el healthcheck de la API consulta `/salud`.
- Alternativa: arrancar ambos a la vez.
- Costo: el arranque completo tarda lo que tarda la API en indexar la semilla la primera vez.

## D-07. Chunking: recursivo, 500 caracteres, solape de 60, metadato `fuente`

- Decisión: `RecursiveCharacterTextSplitter` (corta por párrafo, luego línea, luego espacio) con fragmentos de 500 caracteres y solape de 60 (`src/indexacion.py`, `fragmentar`). Se descartan los fragmentos con menos de 5 palabras útiles. Cada fragmento lleva `fuente` y un id estable (sha1 de fuente y texto) para indexar de forma incremental.
- Evidencia: el tamaño se comparó (300, 500 y 800, k de 1 a 4) en `docs/medicion_rag.json`; la estrategia y el solape se comparan en `docs/medicion_chunking.json` (`python -m docs.medir_chunking`). El tamaño fijo corta 7 de 16 fragmentos de la semilla a mitad de idea; el recursivo, ninguno. Entre solape 0, 60 y 120 la diferencia es pequeña en este corpus (documentos de menos de 1.000 caracteres), así que 60 se mantiene por ser cercano al 12 % del tamaño y no por una ventaja medida.
- Alternativa: tamaño fijo, o fragmentar por ejercicio completo (con alternativas) en el material de pruebas.
- Costo: metadatos mínimos (sin año ni tipo de documento) y los ejercicios largos pueden partirse; son mejoras para el MVP.

## D-08. Embeddings: hashing por omisión, modelo semántico local opcional

- Decisión: por omisión `EmbeddingsLocales` (hashing, sin descargas). Con `EMBEDDINGS=fastembed` se usa `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384 dimensiones, unos 240 MB, local, sin costo por consulta). Cada modelo usa su propia colección de Chroma, porque los vectores de modelos distintos no se pueden comparar.
- Medición (2026-11-29, k=2, mismas preguntas, índice de 515 fragmentos con semilla y DEMRE, `python servicio_rag.py --evaluar`):

| Embeddings | Semilla: precisión / exhaustividad | DEMRE: precisión / exhaustividad |
|---|---|---|
| Hashing léxico (por omisión) | 0,58 / 1,00 | 0,67 / 0,83 |
| MiniLM multilingüe (fastembed) | 0,375 / 0,50 | 0,50 / 0,58 |

- Aclaración de la línea base: las cifras de la tabla son del índice completo (515 fragmentos, con DEMRE compitiendo en la búsqueda). Con un índice de solo la semilla (17 fragmentos, lo que ve quien clona el repositorio) el hashing da 0,79 / 1,00 y MiniLM 0,71 / 0,75: también peor. Las dos cifras son correctas; miden índices distintos.
- Lectura: el modelo semántico rinde peor en este corpus, en ambos conjuntos. Las preguntas y los resúmenes comparten vocabulario exacto (nombres de contenidos, cifras, siglas como "PAES M1"), que es lo que el hashing aprovecha; además este modelo trunca a unos 128 tokens y parafrasea en vez de buscar términos. Por eso se mantiene el hashing por omisión y fastembed queda como opción documentada, no recomendada hasta medir un modelo mejor.
- Alternativas: `GoogleGenerativeAIEmbeddings` del curso (exige clave y crédito, no medida); `paraphrase-multilingual-mpnet-base-v2` (768 dimensiones, 1 GB, 512 tokens, no medida); búsqueda híbrida (léxica más semántica), probable mejor camino para el MVP.
- Costo: reindexar al cambiar de modelo y descargar el modelo la primera vez.
