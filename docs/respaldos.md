# Respaldos y piezas simuladas

- **Modelo de lenguaje: simulado.** `ProveedorMock` (en `src/cliente.py`) extrae frases del contexto recuperado y no redacta. Es determinista y no tiene costo. Toda cifra de costo y latencia es simulada.
- **Respaldo del modelo real:** no existe. Con `LLM_PROVEEDOR=gemini` o `deepseek` sin clave la API falla a la vista con 503 `modelo_no_disponible` (D-02); no cambia sola al simulado.
- **Respaldo de la demostración:** `docs/demo_respaldo.md` (se regenera con `python ensayo_demo.py --respaldo` y se valida con `--comprobar`).
- **Corpus:** `corpus/semilla` (8 resúmenes propios). El material del DEMRE no va en el repositorio ni en la imagen.
