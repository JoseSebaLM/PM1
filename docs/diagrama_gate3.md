# Diagrama de arquitectura del Gate 3

```mermaid
flowchart LR
    U[Estudiante] -->|HTTP| I[interfaz :8001]
    I -->|/api/*| A[api FastAPI :8000]
    A --> V[1. Validación pydantic]
    V --> F[2. Filtro de entrada]
    F --> R[3. Recuperación Chroma por hashing]
    R --> M[4. Modelo DeepSeek o mock]
    M --> G[5. Fundamentación de la salida]
    G --> A
    R --- C[(corpus/semilla)]
```

Una banda recorre las cuatro capas y la comprobación de salida (LIM-04): un contrato en cada borde y errores con la misma forma (D-03). Imagen para la presentación: [diagrama_gate3.png](diagrama_gate3.png), exportada desde este Mermaid (LIM-06, resuelta).
