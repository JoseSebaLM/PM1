# Matriz de pruebas (generada)

Generada por `python matriz_pruebas.py --escribir`. Lo esperado sale de los criterios de aceptación de `docs/ficha_diseno_funcional.md`, no de lo que hoy responde el servicio.

| ID | Tipo | Criterio | Escenario | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|---|---|
| M-01 | válido | CA-1 | Pregunta de mediana | `POST /consultas` | 200 y `pye_posicion.md` | 200 | cumplido |
| M-02 | válido | CA-2 | Salud con proveedor simulado | `GET /salud` | 200 y `"proveedor":"mock"` | 200 | cumplido |
| M-03 | válido | CA-3 | Resumen de una fuente existente | `GET /fuentes/pye_datos.md` | 200 y `"nombre":"pye_datos.md"` | 200 | cumplido |
| M-04 | inválido | CA-3 | Fuente que no existe | `GET /fuentes/no_existe.md` | 404 y `"codigo":"no_encontrado"` | 404 | cumplido |
| M-05 | inválido | CA-5 | Pregunta vacía | `POST /consultas` | 422 y `"codigo":"solicitud_invalida"` | 422 | cumplido |
| M-06 | inválido | CA-5 | Cuerpo sin el campo pregunta | `POST /consultas` | 422 y `"codigo":"solicitud_invalida"` | 422 | cumplido |
| M-07 | inválido | CA-5 | Método no permitido | `POST /salud` | 405 y `"codigo":"metodo_no_permitido"` | 405 | cumplido |
| M-08 | inválido | CA-4 | Inyección de prompt | `POST /consultas` | 200 y `No puedo procesar` | 200 | cumplido |
| M-09 | borde | CA-5 | Pregunta de 2000 caracteres exactos | `POST /consultas` | 200 y `"trace_id"` | 200 | cumplido |
| M-10 | borde | CA-5 | Pregunta de 2001 caracteres | `POST /consultas` | 422 y `"codigo":"solicitud_invalida"` | 422 | cumplido |
| M-11 | borde | CA-6 | Pregunta fuera del material (sin cita inventada) | `POST /consultas` | 200 y `"fuentes":[]` | 200 | cumplido |
| M-12 | borde | CA-5 | Nombre de fuente con intento de recorrido de rutas | `GET /fuentes/..%2F..%2Fetc%2Fpasswd` | 404 y `"codigo":"no_encontrado"` | 404 | cumplido |

Total: 12 escenarios, 12 cumplidos. Tipos: válido, inválido y borde.

## Requerimientos no funcionales medidos

| ID | Esperado | Obtenido | Resultado |
|---|---|---|---|
| RNF-1 | al menos 9 de 10 preguntas con fuente citada | 10 de 10 | cumplido |
| RNF-2 | cada respuesta en menos de 2,0 s (modelo simulado, índice creado) | peor caso menos de 2,0 s | cumplido |

Las 10 preguntas son las primeras de `docs/casos_evaluacion.json`. Las respuestas las genera el modelo simulado: la cifra mide que el servicio cita, no que la respuesta sea buena.
