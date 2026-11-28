# Arquitectura del servicio RAG (Gate 2)

```mermaid
flowchart LR
    C[corpus/ md txt pdf] -->|aprobación humana| S{{supervision.py<br/>interrupt}}
    S --> I[indexacion.py<br/>fragmentos + embeddings]
    I --> V[(Chroma<br/>indice_gate2/)]
    Q[Pregunta] --> R[recuperacion.py k=2]
    V --> R
    R --> F[seguridad.py<br/>filtro de inyección]
    F -->|sin contexto| X[Respuesta de corte]
    F -->|contexto limpio| P[rag.py<br/>prompt v2 con delimitadores]
    P --> M[cliente.py<br/>mock / DeepSeek / Gemini<br/>reintentos con backoff]
    M --> A[Respuesta + fuente]
    P -.-> O[observabilidad.py<br/>trace_id, sin texto crudo]
    M -.-> L[logs/consumo.jsonl]
```
