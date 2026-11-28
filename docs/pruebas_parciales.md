# Plan de pruebas parciales

Cada componente tiene su archivo en `tests/parciales/` con al menos 3 pruebas y una prueba de contrato (`test_contrato*`). Las pruebas del Gate 2 (`tests/*.py` y `test_gate2.py`) siguen en su sitio y cubren cliente, indexación, recuperación, seguridad y supervisión.

| Componente | Archivo | Qué fija |
|---|---|---|
| API (esquemas) | `tests/parciales/test_contrato_api.py` | Contrato de entrada, salida y error |
| RAG (ServicioRAG) | `tests/parciales/test_contrato_rag.py` | Las cinco claves del resultado y la cita |
| Matriz de pruebas | `tests/parciales/test_matriz.py` | Tipos de escenario y bordes exactos |
| Matriz de riesgos | `tests/parciales/test_riesgos.py` | Cifras, residual y batería de ataques |
| Guion | `tests/parciales/test_guion.py` | Qué mide cada regla del medidor |
| Demo | `tests/parciales/test_ensayo_demo.py` | Siete pasos, tiempo y puertos |
| Rúbrica y verificador | `tests/parciales/test_gate3.py` | Pesos, fuentes y nota |

Defectos provocados: se debe romper una pieza en una copia y comprobar que la prueba correspondiente falla (por ejemplo, cambiar `LARGO_MAXIMO` en `servicio/esquemas.py` y ver caer `test_contrato_entrada_rechaza_invalidas`). No se hizo en esta entrega: ver `Gate3/ESTADO-GATE3.md`.
