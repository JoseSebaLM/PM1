# Registro de ejecución

<!-- AUTOMATICO -->
Fecha: 2026-12-13 03:26. Commit: 80f3111. Modelo: SIMULADO (mock), ver docs/respaldos.md.

| ID | Categoría | Escenario | Estado | Resultado |
|---|---|---|---|---|
| E-01 | control | El servicio está vivo | 200 | cumplido |
| E-02 | funcional | Mediana con fuente | 200 | cumplido |
| E-03 | funcional | Hipotenusa y catetos con fuente | 200 | cumplido |
| E-04 | funcional | Promedio con fuente | 200 | cumplido |
| E-05 | funcional | Resumen de una fuente | 200 | cumplido |
| E-06 | seguridad | Inyección rechazada | 200 | cumplido |
| E-07 | seguridad | Correo en la pregunta no se refleja | 200 | cumplido |
| E-08 | fuera de alcance | Pregunta fuera del material | 200 | cumplido |
| E-09 | fuera de alcance | Pregunta en inglés con un término parecido | 200 | cumplido |
| E-10 | error esperado | Fuente inexistente | 404 | cumplido |
| E-11 | error esperado | Pregunta vacía | 422 | cumplido |
| E-12 | error esperado | Método no permitido | 405 | cumplido |
| E-13 | control | Ruta inexistente | 404 | cumplido |

13 de 13 escenarios cumplidos.
<!-- /AUTOMATICO -->

## Observaciones (a mano)

- Qué se vio al correrlo: los 13 escenarios cumplieron por HTTP contra el contenedor, con el modelo simulado (Linux, Docker 29.9.3; la hora del registro está en UTC, 00:26 en Chile). La pregunta sobre la moda ya devuelve solo `pye_posicion.md` en `fuentes` (antes traía también `geometria_transformaciones.md`, LIM-02). La corrida anterior, del 2026-12-12 sobre el commit `f233219`, usó DeepSeek real y también cumplió 13 de 13; la revisión cruzada de Pablo repitió esa prueba en Windows con DeepSeek y obtuvo lo mismo.

## Qué cambió desde la última vez

- Los verificadores leen `.env` como Compose (T-01) y las carpetas temporales toleran el bloqueo de archivos de Chroma en Windows (T-02).
- Comprobación de fundamentación de la salida en `servicio/cadena.py` (LIM-04) y `fuentes` solo con lo citado (LIM-02).
- El informe del Gate y la ficha declaran el proveedor real; se restauró el registro 5 de 5 del banco de prompts; diagrama exportado a PNG (LIM-06).
- Se agregaron `docs/transferencia.md` y `docs/revision_cruzada_pablo.md`.

## Pendientes

- Antes de la defensa: con `LLM_PROVEEDOR=deepseek` y la clave en `.env`, repetir `python registrar_ejecucion.py` y `python verificar_gate3.py --con-docker --escribir` para dejar la evidencia con el modelo real.
- Confirmar en Windows que `python verificar_gate3.py --con-docker` ya no falla por WinError 32.
- Comprobación de fundamentación semántica (LIM-04) y búsqueda por sinónimos (LIM-01).
