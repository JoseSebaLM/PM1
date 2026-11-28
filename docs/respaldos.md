# Respaldos y piezas simuladas

- **Modelo de lenguaje real:** DeepSeek (`LLM_PROVEEDOR=deepseek`, modelo `deepseek-chat`), con la clave en `.env`. Es el que usa la demo del Gate 2.
- **Respaldo del modelo: simulado.** `ProveedorMock` (en `src/cliente.py`) extrae frases del contexto recuperado y no redacta. Es determinista y no tiene costo ni red. Lo usan las pruebas automáticas y la imagen Docker por omisión. Sus cifras de costo y latencia no son de un modelo real.
- **Si el modelo real falla:** con `LLM_PROVEEDOR=gemini` o `deepseek` sin clave la API falla a la vista con 503 `modelo_no_disponible` (D-02); no cambia sola al simulado. Para continuar sin red basta poner `LLM_PROVEEDOR=mock`.
- **Respaldo de la demostración:** `docs/demo_respaldo.md` (se regenera con `python ensayo_demo.py --respaldo` y se valida con `--comprobar`); se ensaya con el proveedor simulado.
- **Corpus:** `corpus/semilla` (8 resúmenes propios) en el repositorio y la imagen. El material del DEMRE solo se usa en local y no va en el repositorio ni en la imagen.
