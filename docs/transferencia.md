# Prueba de transferencia

Una persona que no construyó PM1 lo clonó, lo instaló y lo ejecutó siguiendo el README, con una sola ronda de preguntas al autor. Su informe completo, publicado sin editar y con su autorización, está en [revision_cruzada_pablo.md](revision_cruzada_pablo.md).

- Persona: Pablo, compañero del programa (revisión cruzada de pares).
- Fecha: 2026-12-12.
- Entorno: Windows 11, Python 3.13.15 en `.venv`, Docker 29.8.1 con Compose, `LLM_PROVEEDOR=deepseek` (`deepseek-chat`) con una clave temporal propia, eliminada al cierre.
- Código probado: rama `gate3-deepseek`, commit `45d005a`.
- Ayuda del autor durante la prueba: una ronda de preguntas (20:15) que el autor respondió a las 20:18.
- Minutos hasta la primera respuesta: 76 como cota superior; no se midió directo. Cronología: el autor entregó el repositorio a las 19:53, la primera pregunta llegó a las 20:15 (22 minutos) y el informe completo, que ya incluye respuestas reales de la API con DeepSeek, a las 21:09 (76 minutos, con toda la revisión).
- Resultado: la solución funcionó de punta a punta. Docker Compose levantó API e interfaz, la API respondió con DeepSeek real y cita de fuente, los 13 escenarios cumplieron por HTTP y la CLI del Gate 2 respondió. El verificador automático dio 83,1 de 100 en Windows por dos fallas reproducibles de los scripts de verificación (T-01 y T-02), no del servicio.

## Hallazgos y arreglos

| ID | Qué pasó | Causa | Arreglo | Commit |
|---|---|---|---|---|
| T-01 | `verificar_stack.py` (STACK-2) y `escenarios.py` (E-01) esperaban `mock` aunque el stack corría con DeepSeek | Compose lee `.env`, pero esos scripts no lo cargaban | Cargan `.env` con `load_dotenv`; el entorno manda si ya está definido, igual que en Compose | `c5ade22` |
| T-02 | `verificar_servicio.py`, `verificar_matriz.py` y `generar_api_md.py` terminaban con `PermissionError [WinError 32]` | En Windows, Chroma mantiene abierto `data_level0.bin` y borrar la carpeta temporal fallaba | Carpetas temporales con `ignore_cleanup_errors=True`, referencias liberadas y `gc.collect()`; una prueba impide que vuelva a aparecer un `TemporaryDirectory()` sin tolerancia | `fd36c06` |
| T-03 | `docs/gate3.md` y la ficha decían que el modelo era simulado | Texto fijo en `verificar_gate3.py` y ficha sin actualizar tras pasar a DeepSeek | El informe declara el proveedor configurado y la ficha describe DeepSeek en la demo y el simulado como respaldo | `c86b69c` |
| T-04 | `prompts/registro_resultados.json` mostraba 0 de 5, contra el 5 de 5 del README del Gate 1 | Se volvió a correr la prueba de consistencia sin `GEMINI_API_KEY` y sobrescribió la medición válida | Se restauró la medición del 2026-10-26 y la prueba ya no escribe el registro sin clave ni cuando todos los intentos fallan | `06c737b` |
| T-05 | Faltaban este registro y las notas manuales de `docs/registro_ejecucion.md` | Pendiente de la entrega | Este documento y las notas | (este cambio) |
| T-06 | `fuentes` incluía archivos no citados y no había comprobación de fundamentación (LIM-02, LIM-04) | Pendientes declarados | `fuentes` trae solo lo citado y `servicio/cadena.py` elimina las oraciones sin respaldo en el contexto; el diagrama se exportó a PNG (LIM-06) | `169d689` |

## Lo que esta prueba no demuestra

- Que los arreglos de T-02 se hayan ejecutado en Windows: se verificaron en Linux, y la prueba `tests/test_cadena.py::test_carpetas_temporales_toleran_windows` revisa que todas las carpetas temporales toleren la limpieza fallida. Lo confirma una nueva corrida de `python verificar_gate3.py --con-docker` en Windows.
- La comprobación de fundamentación con respuestas reales de DeepSeek: sus pruebas usan textos redactados a mano al estilo del modelo.
