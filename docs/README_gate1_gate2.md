# PM1 — Tutor de matemática PAES M1

Miniaplicación en Python que usa la API de Gemini para ayudar a estudiantes que preparan la PAES M1: **clasifica la duda por eje** y **da una pista sin resolver el ejercicio**.

Gate 1 (Módulo 1) y Gate 2 (Módulo 2) · Especialización en Desarrollo con IA Generativa (Skillnest · Accenture).

El bootcamp autoriza usar un editor con IA, y usé **Claude Code** como asistente.

## Gate 2: servicio RAG con cita de fuente

Además de la miniaplicación del Gate 1, el repo incluye un **servicio RAG**: indexa material de matemática PAES M1 en un índice persistente (Chroma), recupera los fragmentos pertinentes, descarta los que traen inyección de prompt, responde **citando la fuente** y registra costo y latencia sin guardar datos personales. Una acción de riesgo, indexar material nuevo, requiere aprobación humana (LangGraph `interrupt()`).

Funciona **sin llave ni costo** con el proveedor simulado `mock` (por defecto). Para usar un modelo real, pon `LLM_PROVEEDOR=deepseek` o `gemini` en `.env`.

```bash
python servicio_rag.py                              # responde una pregunta de ejemplo (indexa lo que falte)
python servicio_rag.py "¿Qué es la mediana?"        # tu pregunta
python servicio_rag.py --indexar                    # indexa material nuevo de corpus/, pide tu aprobación (s/N)
python verificar_entorno.py                         # revisa Python, paquetes y llaves
python servicio_rag.py --evaluar                    # precisión y exhaustividad de la recuperación
python -m pytest test_gate2.py -v                   # los 4 criterios no compensables
python -m pytest -q                                 # las 40 pruebas
```

Salida de `python servicio_rag.py` (el `trace_id` cambia en cada ejecución):

```text
{"evento": "consulta_recibida", "trace_id": "trace-37c7bb36", "pregunta": {"len": 52, "sha": "f373af1033"}}
{"evento": "documentos_recuperados", "trace_id": "trace-37c7bb36", "n": 2}
{"evento": "consumo_llm", "trace_id": "trace-37c7bb36", "proveedor": "mock", ..., "costo_usd": 0.0, "segundos": 0.0242}
---
respuesta final: Error típico: calcular la mediana sin ordenar antes los datos. [fuente: pye_posicion.md] La mediana es el valor central de los datos ordenados de menor a mayor. [fuente: pye_posicion.md]
fuentes: pye_posicion.md
Proceso terminado sin errores.
```

**Corpus:** `corpus/semilla/` (8 resúmenes originales, incluidos en el repo) y `corpus/demre/` (texto de los PDF oficiales del DEMRE: temario M1 admisión 2027, pruebas y clavijeros). Los PDF del DEMRE tienen derechos reservados, así que `corpus/demre/` **no se sube a Git**: se genera con tus propios PDF:

```bash
python -m src.preparar_demre "/ruta/a/ENSAYOS M1"    # crea corpus/demre/*.md
python servicio_rag.py --indexar                      # indexación incremental
python servicio_rag.py --evaluar                      # mide semilla y, si existe, DEMRE
```

Sin `corpus/demre/` el servicio funciona igual con la semilla. Para sumar otro material basta dejar `.md`, `.txt` o `.pdf` en `corpus/` y reindexar.

**Supervisión humana:** la primera corrida indexa solo `corpus/semilla` (material revisado y versionado). Todo material nuevo (por ejemplo `corpus/demre`) se indexa con `python servicio_rag.py --indexar`, que muestra qué archivos y cuántos fragmentos se agregarían y pregunta `¿Aprobar la indexación? [s/N]`. Solo la respuesta `s` aprueba; sin persona al teclado se rechaza. Lo que se aprueba es exactamente lo que se mostró (`src/supervision.py`, LangGraph `interrupt()`). La pausa vive en memoria: dura mientras el proceso corre.

**Primera corrida:** el índice (`indice_gate2/`) no se sube a Git; se crea solo en la primera corrida y tarda unos segundos.

## Verificación de los 4 criterios no compensables

| Criterio | Comando | Resultado esperado |
|---|---|---|
| 1. Sin excepciones sin capturar | `python servicio_rag.py; echo $?` | Termina con `0` y sin `Traceback`. Con una opción mala o un fallo, imprime `No se pudo completar la operación` y sale con código distinto de 0, sin traza |
| 2. Cada respuesta cita su fuente | `python servicio_rag.py \| grep -i fuente` | Imprime al menos una línea con `[fuente: ...]` |
| 3. Sin datos personales en los logs | `python servicio_rag.py "Mi correo es ana.perez@example.com, ¿qué es la mediana?"` y luego `grep -ri ana.perez logs/` | No imprime ninguna línea |
| 4. Supervisión humana real | `python -m pytest test_gate2.py -k test_4 -v` | Pasan `test_4` y `test_4b`: pausa, reanuda con `True` y rechaza todo lo demás |

Todo junto: `python -m pytest test_gate2.py -v` (los 4 criterios) y `python -m pytest -q` (las 40 pruebas).

Documentación del Gate 2: [decisión de personalización](docs/decision-personalizacion.md) · [matriz de riesgos](docs/matriz_riesgos.md) · [ensayo funcional](docs/ensayo_funcional.md) · [mediciones](docs/medicion_rag.json) · [versiones de prompt](prompts/versiones.json).

## Requisitos

- Python 3.11 o superior (probado con 3.11, 3.12 y 3.13 en Linux; Windows sin probar) y Git
- Para el Gate 1 (`main.py`): una API key gratuita de [Google AI Studio](https://aistudio.google.com/apikey). El servicio RAG del Gate 2 no la necesita en modo `mock`.

## Instalación

Windows (PowerShell):

```powershell
git clone https://github.com/JoseSebaLM/PM1.git
cd PM1
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env    # reemplaza tu_llave_aqui por tu llave y guarda
```

macOS / Linux: igual, pero con `python3 -m venv .venv`, `source .venv/bin/activate` y `cp .env.example .env`.

Si PowerShell no deja activar el entorno: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.

## Ejecutar

Desde la raíz del proyecto, con el entorno activo:

| Comando | Qué hace |
|---|---|
| `python main.py` | Clasifica una duda de ejemplo y da una pista |
| `python main.py "¿Cómo calculo el 15 % de 8.000?"` | Lo mismo con tu duda |
| `python src/consumir_gemini.py` | Prueba de conexión |
| `python -m prompts.test_consistencia` | Prueba el banco de prompts |
| `python -m docs.medir_modelos` | Compara los modelos candidatos |

Salida de `python main.py` (el texto cambia en cada ejecución):

```text
Duda del estudiante: No entiendo cómo resolver 2(x - 3) = 4x + 2. ¿Me ayudas?
Eje PAES M1: algebra_y_funciones (confianza 1.00)
Respuesta del modelo (pista): Primero, aplica la propiedad distributiva en el lado izquierdo...
Concepto clave: Ecuación lineal de primer grado | Dificultad: baja
Costo estimado: 0.000286 USD
Proceso terminado sin errores.
```

Si algo falla, el programa muestra `No se pudo completar la operación:` y el motivo. Los errores 429 y 503 son temporales: espera y vuelve a intentar.

## Estructura

```text
main.py                     programa principal del Gate 1
servicio_rag.py             servicio RAG del Gate 2 (indexar, recuperar, responder)
test_gate2.py               autochequeo de los 4 criterios no compensables
corpus/                     material indexado (md, txt, pdf)
src/consumir_gemini.py      armar_peticion, enviar_peticion, extraer_texto,
                            parsear_respuesta_json, calcular_costo
src/cliente.py              cliente modular: proveedores mock, DeepSeek y Gemini, reintentos con backoff, costo
src/indexacion.py           índice persistente e incremental (Chroma)
src/recuperacion.py         recuperación y métricas de precisión y exhaustividad
src/rag.py                  flujo completo con cita, filtro y registro de consumo
src/seguridad.py            filtro de inyección de prompt y redacción de datos personales
src/observabilidad.py       logs JSON con trace_id, sin texto crudo
src/supervision.py          punto de supervisión humana (LangGraph)
verificar_entorno.py        revisa Python, paquetes y llaves antes de correr o entregar
src/preparar_demre.py       convierte los PDF del DEMRE en texto indexable
prompts/                    banco de prompts, prueba de consistencia y su registro
docs/                       diagrama, decisión de modelo, mediciones y evidencias
tests/                      pruebas automatizadas del cliente, la seguridad y el RAG
```

## Documentación

- [Diagrama de arquitectura](docs/diagrama_arquitectura.md)
- [Decisión de modelo](docs/decision-arquitectura.md): `gemini-3.5-flash-lite`
- [Diagrama del Gate 2](docs/diagrama_gate2.md)
- Evidencias: [primera petición](docs/evidencia_peticion_autenticada.txt) · [pruebas de errores](docs/evidencia_b7_pruebas_errores.txt)

## Banco de prompts

5 repeticiones por prompt con `gemini-3.5-flash-lite` (2026-10-26). Registro: [prompts/registro_resultados.json](prompts/registro_resultados.json).

| Prompt | Para qué | Esquema JSON | Válidas |
|---|---|---|---|
| `clasificar_eje` | Ubicar la duda en un eje PAES M1 | Sí | 5/5 |
| `generar_pista` | Pista sin resolver el ejercicio | Sí | 5/5 |
| `extraer_datos_problema` | Datos e incógnita de un enunciado | No (solo instrucción) | 5/5 |

## Seguridad

- La llave va solo en `.env`, que está en `.gitignore` y nunca se subió (`git log --all -- .env` está vacío).
- La llave viaja en el header `x-goog-api-key`, no en la URL.
- No se envían datos personales de estudiantes (la capa gratuita de Gemini puede usar lo enviado).

## Registro del ensayo de instalación limpia

- **2026-10-25:** clon desde GitHub en una carpeta nueva, entorno nuevo y solo los pasos de este README. `main.py`, la prueba de conexión y el banco de prompts corrieron sin errores. Sin hallazgos.
- **2026-10-26:** repetido tras simplificar el código y publicar este repositorio (`JoseSebaLM/PM1`), en Windows 11 con Python 3.14.3, fuera de la carpeta de trabajo. Instalación sin errores; `main.py`, la prueba de conexión y el banco de prompts (5/5 en los 3) corrieron sin traceback. En la copia clonada, `git status` no muestra `.env` y `git log --all -- .env` está vacío. Sin hallazgos.
