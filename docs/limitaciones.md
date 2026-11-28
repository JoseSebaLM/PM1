# Limitaciones declaradas

## LIM-01. La búsqueda no reconoce sinónimos

- Origen: D-05 (hashing léxico).
- Riesgo: R-09. Una pregunta con otras palabras puede traer fragmentos de otro tema.
- Decisión: aceptada en esta versión; la primera mejora sería un modelo de embeddings real.

## LIM-02. La lista `fuentes` puede incluir archivos que la respuesta no cita

- Origen: la API devuelve las fuentes recuperadas y el modelo simulado cita solo las frases que extrae (observado: la pregunta sobre la moda devuelve también `geometria_transformaciones.md`).
- Riesgo: R-04. El estudiante podría creer que esa fuente respalda la respuesta.
- Decisión: pendiente; mejora sería devolver solo las fuentes citadas en el texto.

## LIM-03. El filtro de inyección es por patrones

- Origen: `src/seguridad.py`.
- Riesgo: R-09. Una orden redactada de otra forma (por ejemplo, con guiones entre letras o en otro idioma) no se detecta.
- Decisión: aceptada con la indexación supervisada como defensa de fondo.

## LIM-04. No se comprueba que la respuesta esté respaldada por el contexto

- Origen: no existe comprobación de fundamentación en la salida. Con el modelo simulado la respuesta son frases del contexto, pero DeepSeek redacta y podría agregar contenido que el material no trae.
- Riesgo: R-04.
- Decisión: aceptada con mitigación parcial (el prompt limita al contexto y exige `NO_ENCONTRADO`; se eliminan las citas a archivos no recuperados); la comprobación de fundamentación queda pendiente.

## LIM-05. El modelo real es un servicio externo y el corpus de la demo es propio

- Origen: la demo usa DeepSeek (`LLM_PROVEEDOR=deepseek`), que recibe la pregunta (con los datos personales redactados) y los fragmentos recuperados; el proveedor simulado `mock` queda como respaldo sin costo ni red. El corpus del repositorio y de la imagen es `corpus/semilla` (8 resúmenes propios); el material oficial del DEMRE solo se usa en local y queda fuera del repositorio y de la imagen.
- Riesgo: R-07 y R-08.
- Decisión: aceptada; el costo y la latencia reales salen de `logs/consumo.jsonl` y de `docs/medicion_rag.json` (campo `modo`). Las pruebas automáticas usan `mock` para no depender de la red ni de una clave.

## LIM-06. El diagrama de arquitectura está en Mermaid y no como imagen PNG

- Origen: no se generó el PNG en este entorno.
- Riesgo: ninguno de seguridad; afecta la presentación.
- Decisión: exportarlo desde `docs/diagrama_gate3.md` antes de la defensa.
