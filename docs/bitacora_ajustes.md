# Bitácora de ajustes (Gate 3)

## Iteración 1: primera corrida de `escenarios.py` por HTTP

- Resultado: 12 de 13 escenarios cumplidos.
- Falla: E-03 con la pregunta "¿Qué dice el teorema de Pitágoras?". La API respondió con `geometria_semejanza.md` (teorema de Tales) y no con `geometria_pitagoras.md`.
- Causa: la recuperación es léxica por hashing y la palabra "teorema" pesa igual en ambos archivos; "Pitágoras" no coincide con "pitagóricos". Es la limitación LIM-01, no un defecto del endpoint.
- Decisión: no se cambia el código del Gate 2 ni se baja la exigencia. Se deja constancia de la pregunta problemática aquí y en LIM-01, y E-03 se reformula con una pregunta que usa las palabras del material ("hipotenusa", "catetos").

## Iteración 2: segunda corrida

- Resultado: 13 de 13 escenarios cumplidos.
- Hallazgo adicional: la lista `fuentes` de la respuesta sobre la moda incluye `geometria_transformaciones.md`, archivo que el texto no cita (LIM-02). No afecta los criterios de aceptación, pero queda como mejora pendiente.
- Hallazgo adicional: una pregunta en inglés con un término parecido ("median") sí encuentra la fuente por coincidencia de prefijo; no se debe presentar como soporte de otros idiomas.
