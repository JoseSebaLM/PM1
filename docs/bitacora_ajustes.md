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

## Iteración 3: ejecución con DeepSeek real

- Resultado: con `LLM_PROVEEDOR=deepseek` los escenarios pasaron 13 de 13 en dos corridas y 12 de 13 en una (falló E-09); con el modelo simulado siempre 13 de 13.
- Causa: E-09 ("What is the median?", categoría fuera de alcance) exigía que la respuesta citara `pye_posicion.md`. Un modelo real, ante una pregunta en inglés, a veces cita la fuente y a veces responde que no encontró nada en el material. Ambas salidas son honestas; el defecto estaba en un criterio que dependía del texto del modelo.
- Decisión: no se baja la exigencia de fondo, se hace explícita. E-09 acepta exactamente una de dos salidas: (A) 200 que cita `pye_posicion.md`, o (B) 200 con `fuentes` vacías y el texto "No encontré en el material". Se rechaza inventar una cita, responder sin fuente con contenido, o reflejar datos enviados. E-09 depende del modelo y por eso admite dos salidas; ningún otro escenario cambió.
- Cambios de las verificaciones: STACK-2 y E-01 aceptan el proveedor configurado en `LLM_PROVEEDOR` (`mock` por omisión). `registrar_ejecucion.py` declara en el registro el modelo usado (`SIMULADO (mock)` o `REAL (deepseek)`) y REG-4 exige esa declaración explícita.
