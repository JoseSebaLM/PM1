# Diagrama de arquitectura del Gate 3

```mermaid
flowchart LR
    U[Estudiante] -->|HTTP| I[interfaz :8001]
    I -->|/api/*| A[api FastAPI :8000]
    A --> V[1. Validación pydantic]
    V --> F[2. Filtro de entrada]
    F --> R[3. Recuperación Chroma por hashing]
    R --> M[4. Modelo DeepSeek o mock]
    M --> A
    R --- C[(corpus/semilla)]
```

Una banda recorre las cuatro capas: un contrato en cada borde y errores con la misma forma (D-03). El PNG no se generó: ver LIM-06.
