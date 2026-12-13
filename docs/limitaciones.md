# Limitaciones declaradas

## LIM-01. La búsqueda no reconoce sinónimos

- Origen: D-05 (hashing léxico).
- Riesgo: R-09. Una pregunta con otras palabras puede traer fragmentos de otro tema.
- Decisión: aceptada en esta versión; la primera mejora sería un modelo de embeddings real.

## LIM-02. La lista `fuentes` puede incluir archivos que la respuesta no cita

- Origen: la API devuelve las fuentes recuperadas y el modelo simulado cita solo las frases que extrae (observado: la pregunta sobre la moda devuelve también `geometria_transformaciones.md`).
- Riesgo: R-04. El estudiante podría creer que esa fuente respalda la respuesta.
- Decisión: resuelta el 2026-12-13. `fuentes` trae solo los archivos que la respuesta cita (`src/rag.py`, prueba `tests/test_cadena.py::test_fuentes_solo_las_citadas`). Se mantiene el identificador para no romper las referencias.

## LIM-03. El filtro de inyección es por patrones

- Origen: `src/seguridad.py`.
- Riesgo: R-09. Una orden redactada de otra forma (por ejemplo, con guiones entre letras o en otro idioma) no se detecta.
- Decisión: aceptada con la indexación supervisada como defensa de fondo.

## LIM-04. La comprobación de fundamentación de la salida es léxica

- Origen: desde el 2026-12-13, `servicio/cadena.py` compara cada oración de la respuesta con el contexto recuperado y elimina las que tienen poco respaldo (menos del 40 % de sus palabras con contenido); si no queda nada respaldado, responde "no encontré". Compara palabras, no significado: una paráfrasis que cambie el sentido usando las mismas palabras del material pasa, y una redacción muy libre de DeepSeek podría perder una oración correcta.
- Riesgo: R-04.
- Decisión: aceptada con mitigación parcial (prompt limitado al contexto, citas a archivos no recuperados eliminadas, comprobación léxica en la salida y evento `oraciones_sin_respaldo` en los logs para revisión humana). La mejora siguiente sería una comprobación semántica (embeddings reales o un segundo modelo como juez).

## LIM-05. El modelo real es un servicio externo y el corpus de la demo es propio

- Origen: la demo usa DeepSeek (`LLM_PROVEEDOR=deepseek`), que recibe la pregunta (con los datos personales redactados) y los fragmentos recuperados; el proveedor simulado `mock` queda como respaldo sin costo ni red. El corpus del repositorio y de la imagen es `corpus/semilla` (8 resúmenes propios); el material oficial del DEMRE solo se usa en local y queda fuera del repositorio y de la imagen.
- Riesgo: R-07 y R-08.
- Decisión: aceptada; el costo y la latencia reales salen de `logs/consumo.jsonl` y de `docs/medicion_rag.json` (campo `modo`). Las pruebas automáticas usan `mock` para no depender de la red ni de una clave.

## LIM-06. El diagrama de arquitectura está en Mermaid y no como imagen PNG

- Origen: no se generó el PNG en este entorno.
- Riesgo: ninguno de seguridad; afecta la presentación.
- Decisión: resuelta el 2026-12-13. `docs/diagrama_gate3.png` se exportó desde `docs/diagrama_gate3.md`; si el diagrama cambia, hay que volver a exportarlo.
