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

- Origen: no existe comprobación de fundamentación en la salida; con el modelo simulado la respuesta son frases del contexto, pero con un modelo real podría agregar contenido.
- Riesgo: R-04.
- Decisión: pendiente antes de usar un modelo real.

## LIM-05. El modelo es simulado y el corpus es propio

- Origen: sin crédito de API; el corpus de la demo es `corpus/semilla` (8 resúmenes propios). El material oficial del DEMRE queda fuera del repositorio y de la imagen.
- Riesgo: R-08.
- Decisión: las cifras de latencia y costo no son de un modelo real.

## LIM-06. El diagrama de arquitectura está en Mermaid y no como imagen PNG

- Origen: no se generó el PNG en este entorno.
- Riesgo: ninguno de seguridad; afecta la presentación.
- Decisión: exportarlo desde `docs/diagrama_gate3.md` antes de la defensa.
