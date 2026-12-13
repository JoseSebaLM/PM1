# Guion de la defensa técnica (8 minutos)

Cada afirmación tiene respaldo: `python medir_guion.py` comprueba las cifras, los identificadores y las tecnologías contra el repositorio. Leer en voz alta con reloj.

## 1. Problema (1 min)

Cada estudiante de preuniversitario que prepara la PAES M1 estudiando solo acumula unas diez dudas por semana, y cada una le cuesta cerca de quince minutos de búsqueda, sin saber si la respuesta corresponde al temario. Ese número es un supuesto de trabajo que debo confirmar con el preuniversitario.

Lo que prometo es una respuesta breve con la fuente del material revisado, en menos de dos segundos, y que diga que no lo encontró en vez de inventar. La vara de medir no es la velocidad: es que no invente.

Hasta dónde llega esta versión: ocho resúmenes propios en vez del material oficial, y un modelo real externo, DeepSeek.

## 2. Arquitectura (2 min)

Son dos contenedores: la API, hecha con FastAPI, y una interfaz mínima que espera a que la API esté sana (D-06). Todo se levanta con Docker Compose.

Una pregunta cruza cuatro capas. Primero, pydantic valida el contrato, y todo error sale con la misma forma, sin repetir lo que envió la persona (D-03). Segundo, el filtro de entrada rechaza órdenes hostiles. Tercero, la recuperación busca en Chroma con embeddings por hashing, es decir, léxica y sin red (D-05). Cuarto, el modelo responde solo con ese material y cita la fuente, y una comprobación elimina las oraciones que el material no respalda; en las pruebas y en la demo de respaldo es simulado.

Por omisión el proveedor es simulado. Si se elige Gemini sin su clave, la API responde 503 y no cambia de modelo en silencio (D-02). Elegimos recuperar sobre material revisado y no ajustar un modelo (D-01). Indexar material nuevo no está en la API: se hace por terminal con aprobación de una persona (D-04).

## 3. Riesgos y límites (2 min)

La matriz tiene 9 riesgos, y dos siguen en nivel alto aunque tienen mitigación.

R-04: una respuesta con un dato que el material no respalda. Ya hay comprobación de fundamentación en la salida, pero es léxica: una paráfrasis que cambie el sentido con las mismas palabras pasa (LIM-04). La lista de fuentes ahora trae solo lo citado (LIM-02).

R-09: la inyección disfrazada. El filtro rechaza los ataques que probé, pero una orden escrita con guiones entre letras lo evade (LIM-03), y la búsqueda léxica no reconoce sinónimos (LIM-01): la pregunta literal sobre el teorema de Pitágoras trae el teorema de Tales.

Para ambos, la defensa de fondo es una persona que revisa lo que se indexa y los avisos de oraciones sin respaldo. El modelo es un servicio externo y el corpus de la demo es propio (LIM-05), y el diagrama ya está exportado como imagen (LIM-06). En total son 6 limitaciones declaradas, dos de ellas ya resueltas.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su fuente
- PASO-3 El resumen de una fuente
- PASO-4 Un error uniforme
- PASO-5 Un ataque rechazado
- PASO-6 Una limitación a la vista
- PASO-7 Una falla honesta sin modelo

## 5. Cierre (1 min)

Lo que entrego funciona de punta a punta, tiene 103 pruebas automáticas y dice con claridad lo que no hace. Con una semana más haría dos cosas: una comprobación de fundamentación semántica y la búsqueda por sinónimos. Lo que no cambiaría es que el servicio falle a la vista en vez de responder con algo inventado. Todas las decisiones, con sus alternativas y su costo, están en el documento de decisiones. Quedo abierto a preguntas.

## Diapositivas

| N | Sección | Qué muestra |
|---|---|---|
| 1 | Problema | La duda sin fuente y lo que promete la solución |
| 2 | Arquitectura | Dos contenedores y las cuatro capas |
| 3 | Arquitectura | Las seis decisiones y lo que cuesta cada una |
| 4 | Riesgos | Los dos riesgos altos y las seis limitaciones |
| 5 | Demo | Siete pasos en la terminal |
| 6 | Cierre | Qué sigue y preguntas |
