# Informe del Gate 3 (generado)

- Fecha: 2026-11-27 22:40
- Modo: sin Docker (fuentes con Docker omitidas: stack, ejecucion, registro)
- Huella de la evidencia: `7879f0e67a36`
- Puntaje: 96.4 de 100 (umbral 60)
- Nota: 6.7
- Resultado: PROVISIONAL

| ID | Criterio | Peso | Puntos | Evidencia |
|---|---|---|---|---|
| C1 | Problema, requerimientos y arquitectura | 10 | 10.0 | ficha 9/9, decisiones 6/6 |
| C2 | Funcionamiento end-to-end | 25 | 25.0 | frio 5/5, demo 8/8, stack omitida, ejecucion omitida |
| C3 | Integracion IA, orquestacion y RAG | 15 | 13.9 | mitigaciones 6/7, ia 65/65 |
| C4 | Backend FastAPI y Docker | 15 | 15.0 | servicio 12/12, api_md 1/1, dockerfile 7/7, compose 7/7 |
| C5 | QA, pruebas y evaluacion de calidad | 10 | 10.0 | pytest 94/94, matriz 6/6, parciales 5/5 |
| C6 | Seguridad, riesgos y trazabilidad | 10 | 10.0 | riesgos 6/6, secretos 10/10, registro omitida |
| C7 | Documentacion tecnica | 5 | 2.5 | readme 8/8, transferencia 0/1 |
| C8 | Demo y defensa tecnica | 10 | 10.0 | guion 9/9, demo 8/8, respaldo 8/8 |

| ID | No compensable | Estado |
|---|---|---|
| NC-1 | La solucion se ejecuta de punta a punta en el entorno contenerizado | SIN EVIDENCIA COMPLETA (omitidas, requieren Docker: stack, ejecucion) |
| NC-2 | El servicio expone endpoints funcionales y validados | cumplido |
| NC-3 | La demo se ejecuta en vivo sobre la solucion construida, no sobre material grabado | EVALUA (lo confirma el evaluador: Que la demostracion corra en vivo, en la defensa.) |
| NC-4 | Sin credenciales ni datos reales en el repositorio ni en el corpus | EVALUA (lo confirma el evaluador: Que los datos del corpus sean simulados.) |

## Lo que este informe no demuestra

- Que la presentacion se haya construido: solo se mide el guion.
- Que el tiempo de la demo sea el de una persona real: es una estimacion con 130 palabras por minuto.
- Que los criterios no compensables sean los definitivos: son una propuesta que el validador debe confirmar.
- Lo que solo confirma el evaluador (NC-3 y la parte de datos simulados de NC-4).
- Que el modelo sea real: es simulado.
- Lo que viva en los contenedores: este informe se genero sin Docker.
