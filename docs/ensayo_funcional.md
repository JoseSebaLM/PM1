# Registro del ensayo funcional del Gate 2

- Fecha: 2026-11-27
- Entorno: venv nuevo, `pip install -r requirements.txt`, proveedor `mock`, índice vacío.
- Flujo: `python servicio_rag.py --indexar`, luego `python servicio_rag.py "<pregunta>"`, luego `python -m pytest -v`.

## Hallazgos y correcciones

1. **Citación falsa en preguntas fuera del material.** Con "¿Quién ganó el mundial de 1998?" el servicio respondía "No encontré..." pero le agregaba una cita de fuente. Corregido: si el modelo dice que no encontró, no se inventa cita y `fuentes` queda vacío (`test_pregunta_fuera_del_material_no_inventa_cita`).
2. **El modelo simulado devolvía títulos y frases poco pertinentes.** Corregido: ignora títulos y puntúa por raíces de palabras normalizadas por largo.
3. **Prueba de logs no veía nada.** El logger tenía `propagate=False` en la referencia del curso, así que `caplog` no capturaba eventos y el test pasaba sin probar nada. Se agregó la aserción `assert caplog.records` y `propagate=True` en la prueba.
4. **Interfaz de `Document`.** El filtro usa `page_content` y `metadata`, no `contenido` y `fuente` (falla documentada en el Bloque 31).
5. **Material DEMRE real (2026-11-27).** Se integraron 11 PDF oficiales (temario M1 admisión 2027, 5 pruebas y 5 clavijeros) con `python -m src.preparar_demre`. Con fragmentos de 500 caracteres el índice pasó de 17 a 515 fragmentos.
6. **Vectores vacíos ganaban la búsqueda.** Con la métrica L2 de Chroma, los fragmentos sin palabras en común (por ejemplo, opciones sueltas de un ejercicio) quedaban a distancia 1,0 y superaban a coincidencias parciales (distancia 1,4). Corregido con la métrica coseno y descartando fragmentos con menos de 5 palabras útiles.
7. **El resumen semilla contradecía el temario oficial.** Mi `geometria_cuerpos.md` explicaba conos, pirámides y esferas, pero el temario M1 2027 solo pide el paralelepípedo, el cubo y el cilindro. Se corrigió el archivo y la pregunta de evaluación correspondiente.
8. **Exhaustividad injusta.** Un dato repetido en 9 documentos (por ejemplo, la cantidad de preguntas de la prueba) no puede recuperarse completo con k=2. Ahora se divide por min(k, fuentes pertinentes).
9. **Tamaño de fragmento y k.** Se probaron fragmentos de 300, 500 y 800 caracteres con k de 1 a 4 sobre el corpus completo y 24 preguntas (12 sobre la semilla, 12 sobre DEMRE). Se eligió 500 y k=2: semilla precisión 0,58 y exhaustividad 1,0; DEMRE precisión 0,67 y exhaustividad 0,83. Detalle en `docs/medicion_rag.json`.

## Corrida con DeepSeek (2026-11-28)

- `LLM_PROVEEDOR=deepseek`, modelo `deepseek-chat`, clave en `.env` (fuera de Git).
- `python servicio_rag.py` terminó con "Proceso terminado sin errores" y un costo estimado de 0,000168 USD por la consulta de ejemplo.
- Las pruebas (`python -m pytest`) siguen usando el proveedor simulado: no dependen de red ni de clave.

## Límites de la medición

- Las preguntas de DEMRE se construyen con una frase-clave del propio documento, guardada fuera de Git en `corpus/demre/frases_clave.json` (`docs/construir_casos_demre.py`); las fuentes pertinentes son todos los documentos que contienen la frase. Es un método reproducible pero simple: mide si se encuentra el texto exacto, no si la respuesta es buena.
- La precisión de la semilla es baja porque las pruebas DEMRE también hablan de los mismos temas y compiten en la búsqueda; esos fragmentos pueden ser pertinentes aunque no figuren en la lista de fuentes esperadas.
- La búsqueda es léxica (embeddings por hashing, sin red): falla con sinónimos o variantes ("dura" frente a "duración"). Con un modelo de embeddings real debería mejorar; es la primera mejora a probar cuando haya llave.
- El modelo simulado extrae frases del contexto y no redacta: sirve para probar el flujo, no para evaluar calidad de respuestas. La calidad redactada solo se observa con DeepSeek, y la comprobación de fundamentación de la salida es léxica, no semántica (LIM-04).
- Las corridas de costo y latencia de `docs/medicion_rag.json` declaran en su campo `modo` con qué proveedor se midieron (`mock` = simulado, `deepseek` = real); la proyección a otros proveedores usa tarifas referenciales.

## Auditoría externa previa a la entrega (2026-11-27)

Un revisor independiente intentó hacer fallar los 4 criterios no compensables. Hallazgos corregidos:

1. **La supervisión humana se podía saltar.** `servicio_rag.py` indexaba todo `corpus/` en cada corrida sin pasar por el grafo. Ahora la primera corrida indexa solo `corpus/semilla` (versionado) y todo lo demás exige `--indexar` con aprobación `[s/N]`.
2. **Un rechazo podía terminar indexando.** `Command(resume="no")` valía como aprobación. Ahora solo `True` aprueba (`test_4b`).
3. **Lo aprobado no era lo mostrado.** Un archivo agregado entre la pausa y la aprobación se indexaba igual. Ahora se indexan solo los ids revisados.
4. **Tracebacks.** Corpus inexistente, proveedor desconocido, índice corrupto o PDF dañado terminaban en Traceback. Ahora `main` captura todo, los archivos ilegibles se omiten con un evento y las rutas no dependen del directorio de trabajo.
5. **Citas frágiles.** La negativa se detectaba por una frase exacta. Ahora el modelo responde `NO_ENCONTRADO` (prompt v3), las citas a archivos no recuperados se eliminan y una respuesta vacía no recibe cita.
6. **Datos personales hacia el proveedor.** La pregunta se enviaba tal cual. Ahora se redacta antes de buscar y de llamar al modelo, y una pregunta con inyección se rechaza.
7. **Índice con material corregido duplicado.** Editar un archivo dejaba el fragmento viejo. Ahora la indexación elimina los fragmentos obsoletos.
8. **`requirements.txt` no instalaba en Python 3.11** (fijaba numpy 2.5.5). Ahora lista solo dependencias directas; se probó la instalación y las 40 pruebas con Python 3.11, 3.12 y 3.13 en Linux. Windows no se probó.
9. Menores: pregunta vacía o de más de 2.000 caracteres, huella de logs con sal, telemetría de Chroma apagada, código de salida 2 en el error controlado, errores aritméticos en la decisión de personalización y matriz de riesgos reescrita con escala definida.

Pendiente declarado: la pausa de supervisión usa memoria (`InMemorySaver`) y no sobrevive a un reinicio del proceso; las respuestas sin cita aún no pasan por una cola de revisión (MVP).
