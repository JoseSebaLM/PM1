# Decisión de personalización: RAG, fine-tuning o PEFT (Bloque 30)

**Caso:** tutor de matemática PAES M1 para el preuniversitario de Jose. Debe responder con el material DEMRE (temario M1 admisión 2027, pruebas y clavijeros) y con los resúmenes de las unidades publicadas en preu.sint.cl (corpus semilla). Sin presupuesto de API por ahora. Este servicio es el Gate 2 (plazo: esta semana); el MVP definitivo se construye hasta febrero.

## Matriz de puntaje (1 = malo, 5 = muy bueno)

| Criterio | Peso | RAG | Fine-tuning completo | PEFT (LoRA) | Por qué |
|---|---|---|---|---|---|
| Citar la fuente de cada respuesta | 25 % | 5 | 1 | 1 | Es criterio no compensable del Gate y exigencia pedagógica: el estudiante debe poder ver de dónde sale. Un modelo ajustado no sabe decir en qué archivo aprendió algo. |
| Actualizar el material (DEMRE publica cada año, tus módulos tienen errores por corregir) | 20 % | 5 | 1 | 2 | En RAG se cambia un archivo y se reindexa (incremental). Ajustar un modelo implica reentrenar. |
| Costo y datos disponibles hoy | 20 % | 5 | 1 | 3 | Hay pocos documentos. RAG corre con embeddings locales (sin costo) y un modelo barato (DeepSeek: una consulta costó 0,000168 USD en la corrida del 2026-11-28; el proveedor simulado queda como respaldo); entrenar exige un conjunto de ejemplos pregunta-respuesta que aún no existe y pagar el entrenamiento. |
| Evitar inventar contenido matemático | 15 % | 4 | 2 | 2 | Con RAG la respuesta se ancla al texto recuperado y, si no hay contexto, el servicio lo dice. Un modelo ajustado puede memorizar y mezclar fórmulas sin avisar. |
| Complejidad de implementación y mantención | 10 % | 4 | 1 | 2 | Un solo desarrollador y un plazo corto para el Gate 2. |
| Estilo y formato pedagógico consistente | 10 % | 3 | 4 | 5 | Aquí PEFT ganaría (tono de tutor, pistas sin resolver). Con RAG se cubre con el prompt de sistema versionado. |
| **Total ponderado** | 100 % | **4,6** | **1,5** | **2,3** | |

Cálculo del RAG: 5×0,25 + 5×0,20 + 5×0,20 + 4×0,15 + 4×0,10 + 3×0,10 = 4,55 (4,6 redondeado). Fine-tuning: 0,25 + 0,20 + 0,20 + 0,30 + 0,10 + 0,40 = 1,45. PEFT: 0,25 + 0,40 + 0,60 + 0,30 + 0,20 + 0,50 = 2,25 (2,3 redondeado).

## Decisión

**RAG ahora, con el estilo pedagógico controlado por un prompt de sistema versionado** (`prompts/versiones.json`). Los pesos son una estimación mía para este caso; si cambian las prioridades (por ejemplo, si el tono del tutor pasa a ser lo principal), la matriz se recalcula con esos pesos.

## Cuándo reabrir la decisión

- PEFT: cuando existan cientos de ejemplos revisados de buenas pistas (el banco de prompts de PM1 y las interacciones reales del MVP) y el problema dominante sea el estilo y no el contenido.
- Fine-tuning completo: no se justifica para este producto en el horizonte previsto.
- Modelo: probar DeepSeek (`LLM_PROVEEDOR=deepseek`) frente a Gemini con las mismas 12 preguntas de `docs/casos_evaluacion.json`; las tarifas del código son referenciales y deben verificarse en la página oficial antes de presupuestar.
